"""Mode B image-to-video utilities: jitter-free Ken Burns, basic 2.5D parallax, image sequences, and Google Flow prompt sheets."""
from __future__ import annotations

import argparse
import json
import math
import subprocess
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageOps

from common import (
    assert_not_immutable_media,
    bt709_args,
    load_json,
    require_ffmpeg,
    run_cmd,
    save_json,
    select_video_encoder,
)

ASPECT_RES = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}


def _load_bgr_normalized(image_path: Path) -> np.ndarray:
    with Image.open(image_path) as im:
        rgb = ImageOps.exif_transpose(im).convert("RGB")
        return cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR)


def _pipe_frames_to_ffmpeg(
    frames_iter,
    width: int,
    height: int,
    fps: float,
    output_path: Path,
    prefer_nvenc: bool = True,
) -> str:
    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=15, nvenc_cq=18)

    cmd = [
        str(ffmpeg), "-hide_banner", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "bgr24", "-s", f"{width}x{height}",
        "-r", f"{fps:.3f}", "-i", "-",
        *enc_args, *bt709_args(),
        "-movflags", "+faststart",
        str(safe_out),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for frame in frames_iter:
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
    _, err = proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg frame pipe failed ({proc.returncode}): {err.decode('utf-8', errors='replace')[-600:]}")
    return enc_name


def render_ken_burns(
    image_path: Path,
    output_path: Path,
    duration_sec: float = 4.0,
    fps: float = 30.0,
    width: int = 1920,
    height: int = 1080,
    zoom_start: float = 1.0,
    zoom_end: float = 1.12,
    pan: str = "push_in",
    focal_x: float = 0.5,
    focal_y: float = 0.5,
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    """Sub-pixel smooth cosine-eased Ken Burns motion strictly obeying no-auto-upscaling headroom."""
    img = _load_bgr_normalized(image_path)
    src_h, src_w = img.shape[:2]

    # Compute largest base aspect-matched crop inside source
    target_ar = width / height
    src_ar = src_w / src_h
    if src_ar >= target_ar:
        base_h = float(src_h)
        base_w = base_h * target_ar
    else:
        base_w = float(src_w)
        base_h = base_w / target_ar

    # Enforce strict no-auto-upscaling ceiling (<= 1.05x tolerance)
    max_legal_zoom = min(base_w / width, base_h / height) * 1.05
    if max_legal_zoom < 1.0:
        raise ValueError(
            f"NO-AUTO-UPSCALE BLOCK: Image {src_w}x{src_h} (aspect crop {int(base_w)}x{int(base_h)}) "
            f"cannot fill {width}x{height} without upscaling."
        )
    capped_z_start = min(zoom_start, max_legal_zoom)
    capped_z_end = min(zoom_end, max_legal_zoom)

    total_frames = max(2, int(round(duration_sec * fps)))

    # Configure pan trajectory offsets in normalized base-crop coordinates
    pan_dx = {"pan_right": (-0.04, 0.04), "pan_left": (0.04, -0.04)}.get(pan, (0.0, 0.0))
    pan_dy = {"pan_down": (-0.03, 0.03), "pan_up": (0.03, -0.03)}.get(pan, (0.0, 0.0))
    if pan == "pull_out" and capped_z_start < capped_z_end:
        capped_z_start, capped_z_end = capped_z_end, capped_z_start

    def gen_frames():
        for i in range(total_frames):
            t = i / (total_frames - 1)
            ease = 0.5 - 0.5 * math.cos(math.pi * t)
            z = capped_z_start + (capped_z_end - capped_z_start) * ease
            crop_w = base_w / z
            crop_h = base_h / z

            cx = (focal_x + pan_dx[0] + (pan_dx[1] - pan_dx[0]) * ease) * src_w
            cy = (focal_y + pan_dy[0] + (pan_dy[1] - pan_dy[0]) * ease) * src_h

            x0 = max(0.0, min(src_w - crop_w, cx - crop_w / 2.0))
            y0 = max(0.0, min(src_h - crop_h, cy - crop_h / 2.0))

            sx = width / crop_w
            sy = height / crop_h
            M = np.array([[sx, 0.0, -x0 * sx], [0.0, sy, -y0 * sy]], dtype=np.float32)
            frame = cv2.warpAffine(img, M, (width, height), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
            yield frame

    enc_name = _pipe_frames_to_ffmpeg(gen_frames(), width, height, fps, output_path, prefer_nvenc=prefer_nvenc)
    return {
        "operation": "ken_burns",
        "source": str(image_path.resolve()),
        "source_resolution": f"{src_w}x{src_h}",
        "output": str(output_path.resolve()),
        "output_resolution": f"{width}x{height}",
        "fps": fps,
        "duration_sec": round(total_frames / fps, 3),
        "zoom_applied": [round(capped_z_start, 3), round(capped_z_end, 3)],
        "max_legal_zoom": round(max_legal_zoom, 3),
        "encoder": enc_name,
        "note": "Local 2D sub-pixel Ken Burns motion (not equivalent to genuine AI-generated video).",
    }


def render_basic_25d_parallax(
    bg_image_path: Path,
    output_path: Path,
    fg_rgba_path: Path | None = None,
    duration_sec: float = 4.0,
    fps: float = 30.0,
    width: int = 1920,
    height: int = 1080,
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    """
    Basic local 2.5D parallax motion:
    - If fg_rgba_path is supplied: differential foreground/background layer motion with alpha compositing.
    - Otherwise: gentle radial foreground/background depth-zone displacement (conservative <= 1.8% shift).
    """
    bg_raw = _load_bgr_normalized(bg_image_path)
    src_h, src_w = bg_raw.shape[:2]
    if src_w < width * 0.95 or src_h < height * 0.95:
        raise ValueError(f"NO-AUTO-UPSCALE BLOCK: Background {src_w}x{src_h} too small for {width}x{height}.")

    # Prepare slight 6% overscan canvas from native pixels (capped cleanly)
    overscan = min(1.06, min(src_w / width, src_h / height))
    ov_w = int(round(width * overscan))
    ov_h = int(round(height * overscan))

    # Center-crop native background to exact aspect before resizing down to overscan
    target_ar = width / height
    src_ar = src_w / src_h
    if src_ar >= target_ar:
        ch = src_h
        cw = int(round(src_h * target_ar))
    else:
        cw = src_w
        ch = int(round(src_w / target_ar))
    x_off = (src_w - cw) // 2
    y_off = (src_h - ch) // 2
    bg_crop = bg_raw[y_off:y_off + ch, x_off:x_off + cw]
    bg_ov = cv2.resize(bg_crop, (ov_w, ov_h), interpolation=cv2.INTER_LANCZOS4)

    fg_bgr = None
    fg_alpha = None
    mode_used = "single_image_focal_depth_warp"
    if fg_rgba_path and fg_rgba_path.is_file():
        with Image.open(fg_rgba_path) as im:
            rgba = ImageOps.exif_transpose(im).convert("RGBA")
            fg_arr = np.array(rgba)
        fg_resized = cv2.resize(fg_arr, (ov_w, ov_h), interpolation=cv2.INTER_LANCZOS4)
        fg_bgr = cv2.cvtColor(fg_resized[:, :, :3], cv2.COLOR_RGB2BGR).astype(np.float32)
        fg_alpha = (fg_resized[:, :, 3:4].astype(np.float32)) / 255.0
        mode_used = "multi_layer_rgba_parallax"

    total_frames = max(2, int(round(duration_sec * fps)))
    margin_x = max(0, (ov_w - width) // 2)
    margin_y = max(0, (ov_h - height) // 2)

    # Precompute smooth radial depth map for single-image mode (center foreground moves slightly faster)
    if fg_bgr is None:
        yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
        nx = (xx - width / 2.0) / (width / 2.0)
        ny = (yy - height / 2.0) / (height / 2.0)
        depth_weight = np.exp(-1.2 * (nx * nx + ny * ny)).astype(np.float32)

    def gen_frames():
        for i in range(total_frames):
            t = i / (total_frames - 1)
            ease = 0.5 - 0.5 * math.cos(math.pi * t)
            if fg_bgr is not None and fg_alpha is not None:
                # Background drifts slowly left->right; foreground scales & drifts opposite for crisp 2.5D separation
                bg_dx = int(round((ease - 0.5) * margin_x * 0.7))
                fg_dx = int(round((0.5 - ease) * margin_x * 1.4))
                bx0 = max(0, min(ov_w - width, margin_x + bg_dx))
                fx0 = max(0, min(ov_w - width, margin_x + fg_dx))
                bg_slice = bg_ov[margin_y:margin_y + height, bx0:bx0 + width].astype(np.float32)
                fg_slice = fg_bgr[margin_y:margin_y + height, fx0:fx0 + width]
                a_slice = fg_alpha[margin_y:margin_y + height, fx0:fx0 + width]
                comp = fg_slice * a_slice + bg_slice * (1.0 - a_slice)
                yield np.clip(comp, 0, 255).astype(np.uint8)
            else:
                # Gentle focal depth parallax + subtle push-in
                shift_max = min(margin_x * 0.85, width * 0.015)
                shift_x = (ease - 0.5) * 2.0 * shift_max
                map_x = (xx + margin_x + shift_x * (0.35 + 0.65 * depth_weight)).astype(np.float32)
                map_y = (yy + margin_y + (ease - 0.5) * min(margin_y * 0.4, height * 0.006) * depth_weight).astype(np.float32)
                warped = cv2.remap(bg_ov, map_x, map_y, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                yield warped

    enc_name = _pipe_frames_to_ffmpeg(gen_frames(), width, height, fps, output_path, prefer_nvenc=prefer_nvenc)
    return {
        "operation": "parallax_25d",
        "mode": mode_used,
        "output": str(output_path.resolve()),
        "output_resolution": f"{width}x{height}",
        "fps": fps,
        "duration_sec": round(total_frames / fps, 3),
        "encoder": enc_name,
        "honesty_note": "Basic local 2.5D parallax effect; does NOT equal genuine AI-generated video motion.",
    }


def build_image_sequence(
    image_paths: list[Path],
    output_path: Path,
    duration_each: float = 3.5,
    crossfade_sec: float = 0.4,
    aspect: str = "16:9",
    fps: float = 30.0,
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    """Render an alternating Ken Burns sequence from multiple images and assemble with smooth xfade transitions."""
    if not image_paths:
        raise ValueError("No input images supplied.")
    width, height = ASPECT_RES[aspect]
    safe_out = assert_not_immutable_media(output_path)
    tmp_dir = safe_out.parent / f"_seq_tmp_{safe_out.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    motion_cycle = ["push_in", "pan_right", "pull_out", "pan_left"]
    rendered_clips: list[Path] = []
    for idx, img_p in enumerate(image_paths):
        clip_p = tmp_dir / f"shot_{idx + 1:03d}.mp4"
        motion = motion_cycle[idx % len(motion_cycle)]
        render_ken_burns(
            img_p, clip_p,
            duration_sec=duration_each,
            fps=fps,
            width=width,
            height=height,
            zoom_start=1.0,
            zoom_end=1.10,
            pan=motion,
            prefer_nvenc=prefer_nvenc,
        )
        rendered_clips.append(clip_p)

    ffmpeg, _ = require_ffmpeg()
    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=16, nvenc_cq=18)

    if len(rendered_clips) == 1 or crossfade_sec <= 0:
        # Single clip or hard cut concat
        concat_txt = tmp_dir / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in rendered_clips), encoding="utf-8")
        run_cmd([
            str(ffmpeg), "-hide_banner", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", "-movflags", "+faststart", str(safe_out),
        ])
    else:
        inputs: list[str] = []
        filters: list[str] = []
        for idx, cp in enumerate(rendered_clips):
            inputs += ["-i", str(cp)]
            filters.append(f"[{idx}:v]fps={fps:.3f},format=yuv420p,settb=AVTB[v{idx}]")

        prev = "[v0]"
        running_dur = duration_each
        for idx in range(1, len(rendered_clips)):
            offset = max(0.0, running_dur - crossfade_sec)
            out_lbl = f"[xf{idx}]" if idx < len(rendered_clips) - 1 else "[vout]"
            filters.append(f"{prev}[v{idx}]xfade=transition=fade:duration={crossfade_sec:.3f}:offset={offset:.3f}{out_lbl}")
            prev = out_lbl
            running_dur = offset + duration_each

        run_cmd([
            str(ffmpeg), "-hide_banner", "-y",
            *inputs,
            "-filter_complex", ";".join(filters),
            "-map", "[vout]",
            *enc_args, *bt709_args(),
            "-movflags", "+faststart",
            str(safe_out),
        ])

    return {
        "operation": "image_sequence",
        "image_count": len(image_paths),
        "aspect": aspect,
        "resolution": f"{width}x{height}",
        "fps": fps,
        "crossfade_sec": crossfade_sec,
        "encoder": enc_name,
        "output": str(safe_out),
    }


def generate_google_flow_prompt_sheet(storyboard_json: Path, output_md: Path) -> dict[str, Any]:
    """Generate a copy-paste prompt sheet for manual Google AI Pro / Google Flow generation (zero API calls)."""
    data = load_json(storyboard_json)
    shots = data.get("shots", data if isinstance(data, list) else [])
    ai_shots = [s for s in shots if isinstance(s, dict) and s.get("motion", {}).get("type") == "ai_i2v"]

    lines = [
        "# Google Flow Manual Generation Prompt Sheet",
        "",
        "> **Cost & Isolation Policy:** Generate these hero clips manually in your official **Google AI Pro / Google Flow** web interface within your included credit allowance. Never use unofficial APIs or paid billing keys.",
        "> After downloading, place exported `.mp4` files into `03_working/ai_i2v_and_depth/flow_clips/<shot_id>.mp4`.",
        "",
    ]
    if not ai_shots:
        lines.append("No shots marked `motion.type == 'ai_i2v'` in the storyboard. All shots will run locally via Ken Burns or basic 2.5D parallax.")
    else:
        for s in ai_shots:
            sid = s.get("shot_id", "SH_UNKNOWN")
            lines += [
                f"## {sid} ({s.get('duration_sec', 4.0)}s)",
                f"- **Reference Still:** `{s.get('asset_path', 'TBD')}`",
                f"- **Target Output Filename:** `03_working/ai_i2v_and_depth/flow_clips/{sid}.mp4`",
                f"- **Prompt:**",
                f"  > {s.get('motion', {}).get('prompt', 'Subtle smooth cinematic camera push-in, natural ambient motion, preserve exact subject geometry and lighting, no morphing.')}",
                "",
            ]

    safe_out = assert_not_immutable_media(output_md)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    safe_out.write_text("\n".join(lines), encoding="utf-8")
    return {"operation": "google_flow_prompt_sheet", "ai_shot_count": len(ai_shots), "output": str(safe_out)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Mode B image animation & sequence tools.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_kb = sub.add_parser("ken-burns")
    p_kb.add_argument("image", type=Path)
    p_kb.add_argument("output", type=Path)
    p_kb.add_argument("--duration", type=float, default=4.0)
    p_kb.add_argument("--fps", type=float, default=30.0)
    p_kb.add_argument("--aspect", choices=list(ASPECT_RES), default="16:9")
    p_kb.add_argument("--zoom-start", type=float, default=1.0)
    p_kb.add_argument("--zoom-end", type=float, default=1.12)
    p_kb.add_argument("--pan", choices=["push_in", "pull_out", "pan_right", "pan_left", "pan_up", "pan_down"], default="push_in")
    p_kb.add_argument("--focal-x", type=float, default=0.5)
    p_kb.add_argument("--focal-y", type=float, default=0.5)
    p_kb.add_argument("--cpu", action="store_true")

    p_p25 = sub.add_parser("parallax-25d")
    p_p25.add_argument("bg_image", type=Path)
    p_p25.add_argument("output", type=Path)
    p_p25.add_argument("--fg-rgba", type=Path, default=None)
    p_p25.add_argument("--duration", type=float, default=4.0)
    p_p25.add_argument("--fps", type=float, default=30.0)
    p_p25.add_argument("--aspect", choices=list(ASPECT_RES), default="16:9")
    p_p25.add_argument("--cpu", action="store_true")

    p_seq = sub.add_parser("sequence")
    p_seq.add_argument("output", type=Path)
    p_seq.add_argument("images", nargs="+", type=Path)
    p_seq.add_argument("--duration", type=float, default=3.5)
    p_seq.add_argument("--crossfade", type=float, default=0.4)
    p_seq.add_argument("--aspect", choices=list(ASPECT_RES), default="16:9")
    p_seq.add_argument("--fps", type=float, default=30.0)
    p_seq.add_argument("--cpu", action="store_true")

    p_flow = sub.add_parser("flow-prompts")
    p_flow.add_argument("storyboard_json", type=Path)
    p_flow.add_argument("output_md", type=Path)

    args = parser.parse_args()
    if args.cmd == "ken-burns":
        w, h = ASPECT_RES[args.aspect]
        res = render_ken_burns(
            args.image, args.output, args.duration, args.fps, w, h,
            args.zoom_start, args.zoom_end, args.pan, args.focal_x, args.focal_y, not args.cpu,
        )
    elif args.cmd == "parallax-25d":
        w, h = ASPECT_RES[args.aspect]
        res = render_basic_25d_parallax(
            args.bg_image, args.output, args.fg_rgba, args.duration, args.fps, w, h, not args.cpu,
        )
    elif args.cmd == "sequence":
        res = build_image_sequence(
            args.images, args.output, args.duration, args.crossfade, args.aspect, args.fps, not args.cpu,
        )
    else:
        res = generate_google_flow_prompt_sheet(args.storyboard_json, args.output_md)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
