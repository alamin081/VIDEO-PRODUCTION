"""Media metadata inspection via workspace FFprobe (resolution, CFR/VFR, color, audio, 4K eligibility)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from common import parse_fraction, require_ffmpeg, run_cmd, save_json

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".mxf", ".webm", ".avi", ".mts", ".m4v"}
AUDIO_EXTS = {".wav", ".flac", ".mp3", ".m4a", ".aac", ".ogg", ".opus"}


def probe_file(media_path: Path) -> dict[str, Any]:
    _, ffprobe = require_ffmpeg()
    res = run_cmd([
        str(ffprobe), "-v", "quiet",
        "-print_format", "json",
        "-show_format", "-show_streams",
        str(media_path),
    ])
    raw = json.loads(res.stdout)
    fmt = raw.get("format", {})
    streams = raw.get("streams", [])

    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    info: dict[str, Any] = {
        "file": str(media_path.resolve()),
        "name": media_path.name,
        "size_bytes": int(fmt.get("size", media_path.stat().st_size)),
        "duration_sec": round(float(fmt.get("duration", 0.0) or 0.0), 4),
        "bit_rate_bps": int(fmt.get("bit_rate", 0) or 0),
        "format_name": fmt.get("format_name", ""),
        "video": None,
        "audio": None,
        "eligible_for_4k": False,
        "warnings": [],
    }

    if v_stream:
        w = int(v_stream.get("width", 0) or 0)
        h = int(v_stream.get("height", 0) or 0)
        r_fps = round(parse_fraction(v_stream.get("r_frame_rate")), 3)
        avg_fps = round(parse_fraction(v_stream.get("avg_frame_rate")), 3)
        is_vfr = abs(r_fps - avg_fps) > 0.15 if (r_fps > 0 and avg_fps > 0) else False
        long_edge = max(w, h)
        short_edge = min(w, h)
        eligible_4k = long_edge >= 3840 and short_edge >= 2160

        info["eligible_for_4k"] = eligible_4k
        info["video"] = {
            "codec": v_stream.get("codec_name"),
            "profile": v_stream.get("profile"),
            "width": w,
            "height": h,
            "display_aspect_ratio": v_stream.get("display_aspect_ratio"),
            "r_frame_rate": r_fps,
            "avg_frame_rate": avg_fps,
            "is_vfr": is_vfr,
            "pix_fmt": v_stream.get("pix_fmt"),
            "color_space": v_stream.get("color_space"),
            "color_transfer": v_stream.get("color_transfer"),
            "color_primaries": v_stream.get("color_primaries"),
            "color_range": v_stream.get("color_range"),
            "duration_sec": round(float(v_stream.get("duration", info["duration_sec"]) or info["duration_sec"]), 4),
        }
        if is_vfr:
            info["warnings"].append(f"VFR detected (r_fps={r_fps}, avg_fps={avg_fps}); conform to CFR before editing.")
        if v_stream.get("color_transfer") in ("arib-std-b67", "smpte2084"):
            info["warnings"].append(f"HDR transfer detected ({v_stream.get('color_transfer')}); tone-map to Rec.709 SDR.")

    if a_stream:
        sr = int(a_stream.get("sample_rate", 0) or 0)
        info["audio"] = {
            "codec": a_stream.get("codec_name"),
            "sample_rate_hz": sr,
            "channels": int(a_stream.get("channels", 0) or 0),
            "channel_layout": a_stream.get("channel_layout"),
            "bit_rate_bps": int(a_stream.get("bit_rate", 0) or 0),
            "duration_sec": round(float(a_stream.get("duration", info["duration_sec"]) or info["duration_sec"]), 4),
        }
        if sr and sr != 48000:
            info["warnings"].append(f"Audio sample rate is {sr} Hz; resample cleanly to 48000 Hz for video timelines.")

    if info["video"] and info["audio"]:
        delta = abs(info["video"]["duration_sec"] - info["audio"]["duration_sec"])
        if delta > 0.1:
            info["warnings"].append(f"A/V stream duration mismatch: {delta:.3f}s")

    return info


def probe_directory(folder: Path) -> dict[str, Any]:
    files = sorted(
        p for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in (VIDEO_EXTS | AUDIO_EXTS)
    )
    items = [probe_file(p) for p in files]
    video_items = [i for i in items if i["video"]]
    all_4k = bool(video_items) and all(i["eligible_for_4k"] for i in video_items)
    fps_counts: dict[float, int] = {}
    for v in video_items:
        fps = v["video"]["avg_frame_rate"] or v["video"]["r_frame_rate"]
        fps_counts[fps] = fps_counts.get(fps, 0) + 1
    dominant_fps = max(fps_counts, key=fps_counts.get) if fps_counts else 30.0

    return {
        "scanned_folder": str(folder.resolve()),
        "total_files": len(items),
        "video_files": len(video_items),
        "eligible_for_4k_master": all_4k,
        "recommended_master_tier": "4K" if all_4k else "1080p",
        "dominant_fps": dominant_fps,
        "items": items,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect video/audio metadata using workspace FFprobe.")
    parser.add_argument("target", type=Path, help="Video/audio file or folder to probe")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON report path")
    args = parser.parse_args()

    result = probe_directory(args.target) if args.target.is_dir() else probe_file(args.target)
    if args.out:
        save_json(args.out, result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
