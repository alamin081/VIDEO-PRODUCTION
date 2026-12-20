"""Platform-specific final export engine with strict no-auto-upscaling, FPS preservation, and NVENC/CPU fallback."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import (
    PROFILES_JSON,
    assert_not_immutable_media,
    bt709_args,
    ffmpeg_escape_filter_path,
    load_json,
    require_ffmpeg,
    run_cmd,
    save_json,
    select_video_encoder,
    sha256_file,
)
from media_probe import probe_file


def export_video(
    video_input: Path,
    output_path: Path,
    profile_name: str,
    audio_input: Path | None = None,
    burn_subtitle: Path | None = None,
    force_cpu: bool = False,
    manifest_out: Path | None = None,
) -> dict[str, Any]:
    profiles_doc = load_json(PROFILES_JSON)
    profiles = profiles_doc["profiles"]
    if profile_name not in profiles:
        raise ValueError(f"Unknown export profile '{profile_name}'. Available: {list(profiles)}")
    prof = profiles[profile_name]

    src_info = probe_file(video_input)
    if not src_info["video"]:
        raise ValueError(f"No video stream found in {video_input}")

    src_w = src_info["video"]["width"]
    src_h = src_info["video"]["height"]
    src_fps = src_info["video"]["avg_frame_rate"] or src_info["video"]["r_frame_rate"] or 30.0
    target_w = int(prof["width"])
    target_h = int(prof["height"])

    # HARD NO-AUTO-UPSCALE GATE
    # Never allow a 1080p (or smaller) source to be exported to a larger resolution tier like 4K.
    max_tol = float(profiles_doc["policies"].get("max_crop_upscale_tolerance", 1.05))
    if prof.get("requires_genuine_4k") and not src_info["eligible_for_4k"]:
        raise ValueError(
            f"NO-AUTO-UPSCALE BLOCK: Profile '{profile_name}' requires genuine 4K (>=3840x2160), "
            f"but source is {src_w}x{src_h}. Export at 1080p instead."
        )
    if max(src_w, src_h) * max_tol < max(target_w, target_h) or min(src_w, src_h) * max_tol < min(target_w, target_h):
        # Allow clean blurred-canvas framing ONLY when aspect differs AND source fits inside canvas without scaling > 1.0x
        src_ar = src_w / src_h
        tgt_ar = target_w / target_h
        same_orientation = abs(src_ar - tgt_ar) < 0.08
        if same_orientation:
            raise ValueError(
                f"NO-AUTO-UPSCALE BLOCK: Source {src_w}x{src_h} cannot be exported to {target_w}x{target_h} without upscaling."
            )

    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    enc_name, enc_args = select_video_encoder(
        prefer_nvenc=not force_cpu,
        crf=int(prof["crf"]),
        nvenc_cq=int(prof["nvenc_cq"]),
    )

    # Determine scaling/framing filtergraph strictly without upscaling foreground
    src_ar = src_w / src_h
    tgt_ar = target_w / target_h
    gop = max(24, int(round(src_fps * 2.0)))

    if abs(src_ar - tgt_ar) < 0.02:
        vf_chain = [f"scale={target_w}:{target_h}:flags=lanczos", f"fps={src_fps:.3f}"]
        use_complex = False
    else:
        # Check if native crop fits without upscaling; else use zero-upscale blurred canvas
        if src_ar > tgt_ar:
            crop_h, crop_w = src_h, int(round(src_h * tgt_ar)) // 2 * 2
        else:
            crop_w, crop_h = src_w, int(round(src_w / tgt_ar)) // 2 * 2
        if crop_w >= target_w * 0.95 and crop_h >= target_h * 0.95:
            cx, cy = (src_w - crop_w) // 2, (src_h - crop_h) // 2
            vf_chain = [f"crop={crop_w}:{crop_h}:{cx}:{cy}", f"scale={target_w}:{target_h}:flags=lanczos", f"fps={src_fps:.3f}"]
            use_complex = False
        else:
            fg_scale = min(1.0, target_w / src_w, target_h / src_h)
            fg_w = max(2, int(round(src_w * fg_scale)) // 2 * 2)
            fg_h = max(2, int(round(src_h * fg_scale)) // 2 * 2)
            use_complex = True
            fc_base = (
                f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
                f"crop={target_w}:{target_h},boxblur=25:5,eq=brightness=-0.12[bg];"
                f"[0:v]scale={fg_w}:{fg_h}:flags=lanczos[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={src_fps:.3f}"
            )

    sub_filter = None
    if burn_subtitle:
        sub_esc = ffmpeg_escape_filter_path(burn_subtitle)
        sub_filter = f"ass='{sub_esc}'" if burn_subtitle.suffix.lower() == ".ass" else f"subtitles='{sub_esc}'"

    cmd = [str(ffmpeg), "-hide_banner", "-y", "-i", str(video_input)]
    if audio_input:
        cmd += ["-i", str(audio_input)]

    if use_complex:
        if sub_filter:
            fc = f"{fc_base},{sub_filter},format=yuv420p[vout]"
        else:
            fc = f"{fc_base},format=yuv420p[vout]"
        cmd += ["-filter_complex", fc, "-map", "[vout]"]
    else:
        if sub_filter:
            vf_chain.append(sub_filter)
        vf_chain.append("format=yuv420p")
        cmd += ["-vf", ",".join(vf_chain), "-map", "0:v:0"]

    if audio_input:
        cmd += ["-map", "1:a:0", "-c:a", "aac", "-b:a", prof["audio_bitrate"], "-ar", str(prof["audio_sample_rate"]), "-ac", "2", "-shortest"]
    elif src_info["audio"]:
        cmd += ["-map", "0:a:0", "-c:a", "aac", "-b:a", prof["audio_bitrate"], "-ar", str(prof["audio_sample_rate"]), "-ac", "2"]
    else:
        cmd += ["-an"]

    cmd += [
        *enc_args,
        "-maxrate", prof["maxrate"],
        "-bufsize", prof["bufsize"],
        "-g", str(gop),
        *bt709_args(),
        "-movflags", "+faststart",
        str(safe_out),
    ]

    try:
        run_cmd(cmd)
    except Exception:
        # Automatic CPU libx264 fallback if NVENC ever fails on an edge resolution/driver condition
        if enc_name == "h264_nvenc" and not force_cpu:
            return export_video(video_input, output_path, profile_name, audio_input, burn_subtitle, force_cpu=True, manifest_out=manifest_out)
        raise

    out_probe = probe_file(safe_out)
    record = {
        "exported_at_utc": datetime.now(timezone.utc).isoformat(),
        "profile": profile_name,
        "platform": prof["platform"],
        "source_video": str(video_input.resolve()),
        "source_resolution": f"{src_w}x{src_h}",
        "output_file": str(safe_out),
        "output_sha256": sha256_file(safe_out),
        "encoder_used": enc_name,
        "preserved_fps": src_fps,
        "no_auto_upscale_enforced": True,
        "probe": out_probe,
    }
    if manifest_out:
        save_json(manifest_out, record)
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description="Platform-specific final export engine.")
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--profile", required=True, help="Profile key from platform_profiles.json")
    parser.add_argument("--audio", type=Path, default=None)
    parser.add_argument("--burn-sub", type=Path, default=None)
    parser.add_argument("--cpu", action="store_true", help="Force CPU libx264 instead of NVENC")
    parser.add_argument("--manifest", type=Path, default=None)
    args = parser.parse_args()

    res = export_video(args.video, args.output, args.profile, args.audio, args.burn_sub, args.cpu, args.manifest)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
