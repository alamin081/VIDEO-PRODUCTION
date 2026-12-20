"""Local audio cleanup, sidechain ducking, two-pass EBU R128 loudness normalization, and SciPy A/V sync."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

from common import assert_not_immutable_media, require_ffmpeg, run_cmd, save_json


def measure_loudness(media_path: Path) -> dict[str, Any]:
    """Measure Integrated LUFS, LRA, and True Peak using FFmpeg ebur128."""
    ffmpeg, _ = require_ffmpeg()
    res = run_cmd([
        str(ffmpeg), "-hide_banner",
        "-i", str(media_path),
        "-af", "ebur128=peak=true",
        "-f", "null", "-",
    ])
    stderr = res.stderr
    m_i = re.findall(r"I:\s+(-?\d+(?:\.\d+)?)\s+LUFS", stderr)
    m_lra = re.findall(r"LRA:\s+(-?\d+(?:\.\d+)?)\s+LU", stderr)
    m_tp = re.findall(r"Peak:\s+(-?\d+(?:\.\d+)?)\s+dBFS", stderr)
    return {
        "file": str(media_path.resolve()),
        "integrated_lufs": float(m_i[-1]) if m_i else None,
        "lra_lu": float(m_lra[-1]) if m_lra else None,
        "true_peak_dbtp": float(m_tp[-1]) if m_tp else None,
    }


def normalize_loudness(
    input_path: Path,
    output_wav: Path,
    target_lufs: float = -14.0,
    true_peak: float = -1.0,
    lra: float = 11.0,
) -> dict[str, Any]:
    """Two-pass EBU R128 loudness normalization to 48 kHz / 24-bit stereo WAV."""
    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_wav)
    safe_out.parent.mkdir(parents=True, exist_ok=True)

    # Pass 1: measure
    p1 = run_cmd([
        str(ffmpeg), "-hide_banner",
        "-i", str(input_path),
        "-af", f"loudnorm=I={target_lufs}:TP={true_peak}:LRA={lra}:print_format=json",
        "-f", "null", "-",
    ])
    json_match = re.search(r"\{\s*\"input_i\".*?\}", p1.stderr, re.S)
    if not json_match:
        raise RuntimeError("Could not parse FFmpeg loudnorm pass-1 JSON telemetry.")
    stats = json.loads(json_match.group(0))

    # Pass 2: linear accurate apply
    ln_filter = (
        f"loudnorm=I={target_lufs}:TP={true_peak}:LRA={lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-i", str(input_path),
        "-af", ln_filter,
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(safe_out),
    ])
    post = measure_loudness(safe_out)
    return {
        "operation": "normalize_loudness",
        "target_lufs": target_lufs,
        "target_true_peak_dbtp": true_peak,
        "output": str(safe_out),
        "measured_post": post,
    }


def mix_voice_and_music(
    voice_path: Path,
    music_path: Path,
    output_wav: Path,
    music_gain_db: float = -14.0,
    target_lufs: float = -14.0,
    true_peak: float = -1.0,
    report_json: Path | None = None,
) -> dict[str, Any]:
    """Clean voiceover, dynamically sidechain-duck music under speech, and master to target LUFS."""
    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_wav)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    pre_norm = safe_out.parent / f"_{safe_out.stem}_prenorm.wav"

    # Voice cleanup -> split to sidechain trigger & mix -> duck music -> mix -> normalize
    fc = (
        "[0:a]aresample=48000,highpass=f=80,"
        "equalizer=f=280:t=q:w=1.2:g=-2,equalizer=f=4000:t=q:w=1.5:g=2,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=100:makeup=3,"
        "aformat=channel_layouts=stereo,asplit=2[vo_mix][vo_sc];"
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={music_gain_db}dB[mus];"
        "[mus][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=350[mus_ducked];"
        "[vo_mix][mus_ducked]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[mixed]"
    )
    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-i", str(voice_path),
        "-stream_loop", "-1", "-i", str(music_path),
        "-filter_complex", fc,
        "-map", "[mixed]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(pre_norm),
    ])
    norm_res = normalize_loudness(pre_norm, safe_out, target_lufs=target_lufs, true_peak=true_peak)
    pre_norm.unlink(missing_ok=True)

    result = {
        "operation": "mix_voice_and_music",
        "voice_source": str(voice_path.resolve()),
        "music_source": str(music_path.resolve()),
        "output": str(safe_out),
        "loudness": norm_res["measured_post"],
    }
    if report_json:
        save_json(report_json, result)
    return result


def sync_external_audio(
    video_path: Path,
    external_audio_path: Path,
    output_video_path: Path,
    max_search_sec: float = 30.0,
) -> dict[str, Any]:
    """Estimate lag between camera scratch audio and external WAV via FFT cross-correlation and mux cleanly."""
    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_video_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = safe_out.parent / f"_sync_tmp_{safe_out.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    cam_wav = tmp_dir / "cam_16k.wav"
    ext_wav = tmp_dir / "ext_16k.wav"
    sr = 16000
    run_cmd([str(ffmpeg), "-hide_banner", "-y", "-t", str(max_search_sec), "-i", str(video_path), "-vn", "-ac", "1", "-ar", str(sr), str(cam_wav)])
    run_cmd([str(ffmpeg), "-hide_banner", "-y", "-t", str(max_search_sec), "-i", str(external_audio_path), "-vn", "-ac", "1", "-ar", str(sr), str(ext_wav)])

    _, s_cam = wavfile.read(cam_wav)
    _, s_ext = wavfile.read(ext_wav)
    a = s_cam.astype(np.float64)
    b = s_ext.astype(np.float64)
    a = (a - a.mean()) / (a.std() + 1e-9)
    b = (b - b.mean()) / (b.std() + 1e-9)

    corr = correlate(a, b, mode="full", method="fft")
    lag_samples = int(np.argmax(corr) - (len(b) - 1))
    offset_sec = lag_samples / sr
    offset_ms = round(offset_sec * 1000.0, 2)

    # Positive offset_sec means external audio should be delayed by offset_sec to align with camera audio;
    # Negative offset_sec means external audio started earlier, so trim |offset_sec| from its start.
    if offset_ms >= 0:
        af = f"adelay={int(round(offset_ms))}|{int(round(offset_ms))},aresample=48000"
        ext_in_args = ["-i", str(external_audio_path)]
    else:
        af = "aresample=48000"
        ext_in_args = ["-ss", f"{abs(offset_sec):.4f}", "-i", str(external_audio_path)]

    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-i", str(video_path),
        *ext_in_args,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-af", af,
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart",
        str(safe_out),
    ])

    cam_wav.unlink(missing_ok=True)
    ext_wav.unlink(missing_ok=True)
    try:
        tmp_dir.rmdir()
    except OSError:
        pass

    return {
        "operation": "sync_external_audio",
        "video_source": str(video_path.resolve()),
        "external_audio": str(external_audio_path.resolve()),
        "detected_offset_ms": offset_ms,
        "output": str(safe_out),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Local audio loudness, mixing/ducking, and A/V synchronization.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_m = sub.add_parser("measure")
    p_m.add_argument("media", type=Path)

    p_n = sub.add_parser("normalize")
    p_n.add_argument("input", type=Path)
    p_n.add_argument("output", type=Path)
    p_n.add_argument("--lufs", type=float, default=-14.0)
    p_n.add_argument("--tp", type=float, default=-1.0)

    p_mix = sub.add_parser("mix")
    p_mix.add_argument("voice", type=Path)
    p_mix.add_argument("music", type=Path)
    p_mix.add_argument("output", type=Path)
    p_mix.add_argument("--music-db", type=float, default=-14.0)
    p_mix.add_argument("--lufs", type=float, default=-14.0)
    p_mix.add_argument("--report", type=Path, default=None)

    p_sync = sub.add_parser("sync")
    p_sync.add_argument("video", type=Path)
    p_sync.add_argument("external_audio", type=Path)
    p_sync.add_argument("output", type=Path)

    args = parser.parse_args()
    if args.cmd == "measure":
        res = measure_loudness(args.media)
    elif args.cmd == "normalize":
        res = normalize_loudness(args.input, args.output, args.lufs, args.tp)
    elif args.cmd == "mix":
        res = mix_voice_and_music(args.voice, args.music, args.output, args.music_db, args.lufs, report_json=args.report)
    else:
        res = sync_external_audio(args.video, args.external_audio, args.output)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
