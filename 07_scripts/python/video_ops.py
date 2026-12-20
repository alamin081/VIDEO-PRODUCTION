"""Video trimming, joining, and zero-upscale aspect ratio conversion (16:9, 9:16, 1:1, 4:5)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from common import (
    assert_not_immutable_media,
    bt709_args,
    require_ffmpeg,
    run_cmd,
    select_video_encoder,
)
from media_probe import probe_file

ASPECT_TARGETS = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}


def trim_clip(
    input_path: Path,
    output_path: Path,
    start_sec: float,
    end_sec: float,
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    if end_sec <= start_sec:
        raise ValueError(f"end_sec ({end_sec}) must exceed start_sec ({start_sec})")
    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=16, nvenc_cq=18)

    cmd = [
        str(ffmpeg), "-hide_banner", "-y",
        "-ss", f"{start_sec:.3f}", "-to", f"{end_sec:.3f}",
        "-i", str(input_path),
        *enc_args, *bt709_args(),
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart",
        str(safe_out),
    ]
    run_cmd(cmd)
    return {"operation": "trim", "encoder": enc_name, "output": str(safe_out), "duration_sec": round(end_sec - start_sec, 3)}


def join_clips(
    input_paths: list[Path],
    output_path: Path,
    target_fps: float | None = None,
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    if len(input_paths) < 2:
        raise ValueError("join_clips requires at least 2 input clips")
    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)

    first_probe = probe_file(input_paths[0])
    if not first_probe["video"]:
        raise ValueError(f"First clip has no video stream: {input_paths[0]}")
    w = first_probe["video"]["width"]
    h = first_probe["video"]["height"]
    fps = target_fps or first_probe["video"]["avg_frame_rate"] or 30.0
    has_audio = all(probe_file(p)["audio"] is not None for p in input_paths)

    inputs: list[str] = []
    f_parts: list[str] = []
    concat_inputs: list[str] = []
    for idx, p in enumerate(input_paths):
        inputs += ["-i", str(p)]
        f_parts.append(
            f"[{idx}:v]fps={fps:.3f},scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[v{idx}]"
        )
        if has_audio:
            f_parts.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo[a{idx}]")
            concat_inputs.append(f"[v{idx}][a{idx}]")
        else:
            concat_inputs.append(f"[v{idx}]")

    n = len(input_paths)
    if has_audio:
        f_parts.append(f"{''.join(concat_inputs)}concat=n={n}:v=1:a=1[vout][aout]")
        maps = ["-map", "[vout]", "-map", "[aout]", "-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
    else:
        f_parts.append(f"{''.join(concat_inputs)}concat=n={n}:v=1:a=0[vout]")
        maps = ["-map", "[vout]", "-an"]

    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=16, nvenc_cq=18)
    cmd = [
        str(ffmpeg), "-hide_banner", "-y",
        *inputs,
        "-filter_complex", ";".join(f_parts),
        *maps,
        *enc_args, *bt709_args(),
        "-movflags", "+faststart",
        str(safe_out),
    ]
    run_cmd(cmd)
    return {"operation": "join", "clip_count": n, "encoder": enc_name, "fps": fps, "output": str(safe_out)}


def convert_aspect(
    input_path: Path,
    output_path: Path,
    aspect: str,
    focal_x: float = 0.5,
    focal_y: float = 0.5,
    mode: str = "auto",
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    """
    Convert aspect ratio without automatic upscaling.
    - 'crop': focal-point crop ONLY if cropped pixels >= 95% of target dimensions; otherwise refuses upscaling.
    - 'pad_blur': clean blurred-backdrop letterbox/pillarbox preserving 100% native pixels (zero upscaling).
    - 'auto': uses focal 'crop' when native pixels allow zero-upscale fill, else falls back to 'pad_blur'.
    """
    if aspect not in ASPECT_TARGETS:
        raise ValueError(f"Unsupported aspect '{aspect}'. Supported: {list(ASPECT_TARGETS)}")
    target_w, target_h = ASPECT_TARGETS[aspect]
    info = probe_file(input_path)
    if not info["video"]:
        raise ValueError(f"No video stream in {input_path}")

    src_w = info["video"]["width"]
    src_h = info["video"]["height"]
    src_fps = info["video"]["avg_frame_rate"] or info["video"]["r_frame_rate"] or 30.0

    # Compute largest crop inside source with target aspect ratio
    target_ar = target_w / target_h
    src_ar = src_w / src_h
    if src_ar >= target_ar:
        crop_h = src_h
        crop_w = int(round(src_h * target_ar))
    else:
        crop_w = src_w
        crop_h = int(round(src_w / target_ar))
    crop_w -= crop_w % 2
    crop_h -= crop_h % 2

    can_crop_without_upscale = (crop_w >= target_w * 0.95) and (crop_h >= target_h * 0.95)
    chosen_mode = mode
    if mode == "crop" and not can_crop_without_upscale:
        raise ValueError(
            f"NO-AUTO-UPSCALE BLOCK: Cropping {src_w}x{src_h} to {aspect} yields only {crop_w}x{crop_h}, "
            f"below {target_w}x{target_h}. Use --mode pad_blur or a higher-res source."
        )
    if mode == "auto":
        chosen_mode = "crop" if can_crop_without_upscale else "pad_blur"

    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=18, nvenc_cq=20)

    if chosen_mode == "crop":
        cx = int(round(focal_x * src_w - crop_w / 2))
        cy = int(round(focal_y * src_h - crop_h / 2))
        cx = max(0, min(src_w - crop_w, cx))
        cy = max(0, min(src_h - crop_h, cy))
        vf = f"crop={crop_w}:{crop_h}:{cx}:{cy},scale={target_w}:{target_h}:flags=lanczos,fps={src_fps:.3f},format=yuv420p"
        filter_args = ["-vf", vf]
    else:
        # Preserve native source scale (never upscale foreground above 1.0x) over a blurred brand canvas
        fg_scale = min(1.0, target_w / src_w, target_h / src_h)
        fg_w = max(2, int(round(src_w * fg_scale)) // 2 * 2)
        fg_h = max(2, int(round(src_h * fg_scale)) // 2 * 2)
        fc = (
            f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
            f"crop={target_w}:{target_h},boxblur=25:5,eq=brightness=-0.12[bg];"
            f"[0:v]scale={fg_w}:{fg_h}:flags=lanczos[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={src_fps:.3f},format=yuv420p[vout]"
        )
        filter_args = ["-filter_complex", fc, "-map", "[vout]", "-map", "0:a?"]

    cmd = [
        str(ffmpeg), "-hide_banner", "-y",
        "-i", str(input_path),
        *filter_args,
        *enc_args, *bt709_args(),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(safe_out),
    ]
    run_cmd(cmd)
    return {
        "operation": "convert_aspect",
        "source_resolution": f"{src_w}x{src_h}",
        "target_aspect": aspect,
        "target_resolution": f"{target_w}x{target_h}",
        "strategy_used": chosen_mode,
        "upscaling_avoided": True,
        "encoder": enc_name,
        "output": str(safe_out),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Video trimming, joining, and zero-upscale aspect conversion.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_trim = sub.add_parser("trim")
    p_trim.add_argument("input", type=Path)
    p_trim.add_argument("output", type=Path)
    p_trim.add_argument("--start", type=float, required=True)
    p_trim.add_argument("--end", type=float, required=True)
    p_trim.add_argument("--cpu", action="store_true")

    p_join = sub.add_parser("join")
    p_join.add_argument("output", type=Path)
    p_join.add_argument("inputs", nargs="+", type=Path)
    p_join.add_argument("--fps", type=float, default=None)
    p_join.add_argument("--cpu", action="store_true")

    p_asp = sub.add_parser("aspect")
    p_asp.add_argument("input", type=Path)
    p_asp.add_argument("output", type=Path)
    p_asp.add_argument("--aspect", choices=list(ASPECT_TARGETS), required=True)
    p_asp.add_argument("--focal-x", type=float, default=0.5)
    p_asp.add_argument("--focal-y", type=float, default=0.5)
    p_asp.add_argument("--mode", choices=["auto", "crop", "pad_blur"], default="auto")
    p_asp.add_argument("--cpu", action="store_true")

    args = parser.parse_args()
    if args.cmd == "trim":
        res = trim_clip(args.input, args.output, args.start, args.end, prefer_nvenc=not args.cpu)
    elif args.cmd == "join":
        res = join_clips(args.inputs, args.output, target_fps=args.fps, prefer_nvenc=not args.cpu)
    else:
        res = convert_aspect(args.input, args.output, args.aspect, args.focal_x, args.focal_y, args.mode, prefer_nvenc=not args.cpu)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
