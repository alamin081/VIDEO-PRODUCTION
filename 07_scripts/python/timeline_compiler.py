"""Unified non-destructive timeline builder, validator, and FFmpeg compiler for Mode A, Mode B, and Mode C."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import graphics_ops
import image_video_ops
import subtitle_ops
from common import (
    WORKSPACE_ROOT,
    assert_not_immutable_media,
    bt709_args,
    load_json,
    require_ffmpeg,
    run_cmd,
    save_json,
    select_video_encoder,
)
from media_probe import probe_file

COLOR_PRESETS_JSON = WORKSPACE_ROOT / "03_templates" / "color_presets" / "color_presets.json"
ASPECT_RES = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}


def build_timeline_from_storyboard(
    project_id: str,
    mode: str,
    platform_blueprint: str,
    storyboard: dict[str, Any],
    aspect: str = "16:9",
    fps: float = 30.0,
    color_preset: str = "neutral_clean",
    audio_refs: dict[str, Any] | None = None,
    eligible_4k: bool = False,
    out_timeline_json: Path | None = None,
) -> dict[str, Any]:
    """Build a canonical unified timeline schema compatible with Mode A, Mode B, and Mode C."""
    if eligible_4k and aspect == "16:9":
        w, h = 3840, 2160
    else:
        w, h = ASPECT_RES[aspect]

    scenes_out: list[dict[str, Any]] = []
    cursor = 0.0
    for shot in storyboard.get("shots", []):
        dur = round(max(0.5, float(shot["duration_sec"])), 3)
        start = round(cursor, 3)
        end = round(cursor + dur, 3)
        # Snap end cleanly to frame grid
        snapped_frames = max(1, int(round(dur * fps)))
        dur_snapped = round(snapped_frames / fps, 4)
        end_snapped = round(start + dur_snapped, 4)

        graphics_list: list[dict[str, Any]] = []
        txt = (shot.get("on_screen_text") or "").strip()
        if txt:
            g_type = "center_card" if shot["source_type"] == "graphic_card" else ("title_top" if shot.get("beat_role") == "hook" else "lower_third")
            graphics_list.append({
                "type": g_type,
                "text": txt,
                "start_sec": start,
                "end_sec": round(min(end_snapped, start + max(1.5, min(3.2, dur_snapped))), 3),
            })

        scenes_out.append({
            "scene_id": shot["shot_id"],
            "script_segment": shot.get("script_segment", ""),
            "source_media": shot.get("asset_path"),
            "source_type": shot.get("source_type", "graphic_card"),
            "source_in_sec": round(float(shot.get("source_in_sec", 0.0)), 3),
            "source_out_sec": round(float(shot.get("source_out_sec", dur_snapped)), 3),
            "timeline_start_sec": start,
            "timeline_end_sec": end_snapped,
            "duration_sec": dur_snapped,
            "aspect_ratio": aspect,
            "crop_and_framing": {
                "strategy": "auto_no_upscale",
                "focal_point_norm": shot.get("focal_point_norm", {"x": 0.5, "y": 0.5}),
            },
            "camera_movement": shot.get("motion", {"type": "native_video"}),
            "transition_out": shot.get("transition_out", {"type": "cut", "duration_sec": 0.0}),
            "graphics": graphics_list,
            "audio_refs": audio_refs or {},
            "subtitle_refs": {
                "text": shot.get("script_segment", ""),
                "start_sec": start,
                "end_sec": end_snapped,
            },
        })
        cursor = end_snapped

    timeline = {
        "schema_version": "1.0",
        "project_id": project_id,
        "mode": mode,
        "platform_blueprint": platform_blueprint,
        "canvas": {
            "width": w,
            "height": h,
            "fps": fps,
            "aspect": aspect,
            "upscaling_allowed": False,
        },
        "color_preset": color_preset,
        "total_duration_sec": round(cursor, 3),
        "audio": audio_refs or {},
        "subtitles": {"enabled": True, "cues_count": len(scenes_out)},
        "scenes": scenes_out,
    }
    validate_timeline(timeline)
    if out_timeline_json:
        save_json(out_timeline_json, timeline)
    return timeline


def validate_timeline(timeline: dict[str, Any]) -> None:
    """Validate unified timeline structure and enforce no-auto-upscaling policy."""
    for req in ("schema_version", "project_id", "mode", "platform_blueprint", "canvas", "scenes"):
        if req not in timeline:
            raise ValueError(f"Timeline missing required field: {req}")
    if timeline["mode"] not in ("MODE_A", "MODE_B", "MODE_C"):
        raise ValueError(f"Invalid mode: {timeline['mode']}")
    canvas = timeline["canvas"]
    if canvas.get("upscaling_allowed") is not False:
        raise ValueError("Policy violation: canvas.upscaling_allowed must be false.")
    if not timeline["scenes"]:
        raise ValueError("Timeline must contain at least one scene.")
    for idx, sc in enumerate(timeline["scenes"], start=1):
        if float(sc["duration_sec"]) <= 0:
            raise ValueError(f"Scene #{idx} ({sc.get('scene_id')}) has non-positive duration.")
        stype = sc.get("source_type")
        if stype in ("video", "image", "flow_clip"):
            src = sc.get("source_media")
            if not src or not Path(src).is_file():
                raise FileNotFoundError(f"Scene {sc.get('scene_id')} references missing source media: {src}")


def _render_video_segment_normalized(
    src_path: Path,
    in_sec: float,
    dur_sec: float,
    out_path: Path,
    target_w: int,
    target_h: int,
    fps: float,
    focal_x: float,
    focal_y: float,
    color_filter: str,
    prefer_nvenc: bool,
) -> None:
    """Trim and normalize a video segment strictly without upscaling foreground pixels."""
    ffmpeg, _ = require_ffmpeg()
    info = probe_file(src_path)
    src_w = info["video"]["width"]
    src_h = info["video"]["height"]
    src_ar = src_w / src_h
    tgt_ar = target_w / target_h
    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=16, nvenc_cq=18)

    if src_ar >= tgt_ar:
        crop_h, crop_w = src_h, int(round(src_h * tgt_ar)) // 2 * 2
    else:
        crop_w, crop_h = src_w, int(round(src_w / tgt_ar)) // 2 * 2

    can_crop = crop_w >= target_w * 0.95 and crop_h >= target_h * 0.95
    if can_crop:
        cx = max(0, min(src_w - crop_w, int(round(focal_x * src_w - crop_w / 2))))
        cy = max(0, min(src_h - crop_h, int(round(focal_y * src_h - crop_h / 2))))
        vf = f"crop={crop_w}:{crop_h}:{cx}:{cy},scale={target_w}:{target_h}:flags=lanczos,fps={fps:.3f},{color_filter},setsar=1,format=yuv420p"
        f_args = ["-vf", vf]
    else:
        fg_scale = min(1.0, target_w / src_w, target_h / src_h)
        fg_w = max(2, int(round(src_w * fg_scale)) // 2 * 2)
        fg_h = max(2, int(round(src_h * fg_scale)) // 2 * 2)
        fc = (
            f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
            f"crop={target_w}:{target_h},boxblur=25:5,eq=brightness=-0.12[bg];"
            f"[0:v]scale={fg_w}:{fg_h}:flags=lanczos,{color_filter}[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={fps:.3f},setsar=1,format=yuv420p[vout]"
        )
        f_args = ["-filter_complex", fc, "-map", "[vout]"]

    cmd = [
        str(ffmpeg), "-hide_banner", "-y",
        "-ss", f"{in_sec:.3f}", "-t", f"{dur_sec:.3f}",
        "-i", str(src_path),
        *f_args,
        "-an",
        *enc_args, *bt709_args(),
        "-movflags", "+faststart",
        str(out_path),
    ]
    run_cmd(cmd)


def compile_timeline(
    timeline: dict[str, Any],
    work_dir: Path,
    output_video: Path,
    burn_subtitles: bool = False,
    subtitle_out_dir: Path | None = None,
    logo_path: Path | None = None,
    audio_mix_wav: Path | None = None,
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    """Compile a validated unified timeline into a real rendered MP4 (preview or export master)."""
    validate_timeline(timeline)
    ffmpeg, _ = require_ffmpeg()
    safe_work = assert_not_immutable_media(work_dir)
    safe_out = assert_not_immutable_media(output_video)
    seg_dir = safe_work / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    safe_out.parent.mkdir(parents=True, exist_ok=True)

    canvas = timeline["canvas"]
    w, h, fps, aspect = int(canvas["width"]), int(canvas["height"]), float(canvas["fps"]), canvas["aspect"]

    # Resolve Rec.709 color preset filter
    color_filter = "eq=contrast=1.03:saturation=1.02"
    if COLOR_PRESETS_JSON.is_file():
        presets = load_json(COLOR_PRESETS_JSON).get("presets", {})
        preset_name = timeline.get("color_preset", "neutral_clean")
        if preset_name in presets:
            color_filter = presets[preset_name]["ffmpeg_filter"]

    segment_files: list[Path] = []
    graphics_cues: list[dict[str, Any]] = []
    subtitle_cues: list[dict[str, Any]] = []

    for idx, sc in enumerate(timeline["scenes"], start=1):
        sid = sc["scene_id"]
        stype = sc["source_type"]
        dur = float(sc["duration_sec"])
        seg_out = seg_dir / f"{idx:03d}_{sid}.mp4"
        focal = sc["crop_and_framing"]["focal_point_norm"]
        cam = sc["camera_movement"]

        if stype in ("video", "flow_clip"):
            _render_video_segment_normalized(
                Path(sc["source_media"]), float(sc["source_in_sec"]), dur,
                seg_out, w, h, fps, float(focal["x"]), float(focal["y"]), color_filter, prefer_nvenc,
            )
        elif stype == "image":
            img_path = Path(sc["source_media"])
            motion_type = cam.get("type", "ken_burns")
            raw_motion_out = seg_dir / f"{idx:03d}_{sid}_raw.mp4"
            if motion_type == "parallax_25d":
                try:
                    image_video_ops.render_basic_25d_parallax(
                        img_path, raw_motion_out, duration_sec=dur, fps=fps, width=w, height=h, prefer_nvenc=prefer_nvenc,
                    )
                except ValueError:
                    # Image smaller than target canvas (e.g. landscape photo on 9:16) -> zero-upscale blurred canvas
                    _render_image_pad_blur(img_path, raw_motion_out, dur, w, h, fps, color_filter, prefer_nvenc)
            else:
                # Handles ken_burns and ai_i2v local fallback cleanly without upscaling
                try:
                    image_video_ops.render_ken_burns(
                        img_path, raw_motion_out, duration_sec=dur, fps=fps, width=w, height=h,
                        zoom_start=float(cam.get("zoom_start", 1.0)),
                        zoom_end=float(cam.get("zoom_end", 1.10)),
                        pan=cam.get("pan", "push_in"),
                        focal_x=float(focal["x"]), focal_y=float(focal["y"]),
                        prefer_nvenc=prefer_nvenc,
                    )
                except ValueError:
                    # Image smaller than target canvas -> fallback to zero-upscale blurred canvas video
                    _render_image_pad_blur(img_path, raw_motion_out, dur, w, h, fps, color_filter, prefer_nvenc)
            # Apply unified color preset on top of motion clip
            enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=16, nvenc_cq=18)
            run_cmd([
                str(ffmpeg), "-hide_banner", "-y",
                "-i", str(raw_motion_out),
                "-vf", f"{color_filter},setsar=1,format=yuv420p",
                *enc_args, *bt709_args(),
                "-movflags", "+faststart", str(seg_out),
            ])
            raw_motion_out.unlink(missing_ok=True)
        else:
            # Graphic card fallback for missing coverage
            card_png = seg_dir / f"{idx:03d}_{sid}_card.png"
            graphics_ops.build_graphic_card_png(card_png, width=w, height=h)
            enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=16, nvenc_cq=18)
            run_cmd([
                str(ffmpeg), "-hide_banner", "-y",
                "-loop", "1", "-t", f"{dur:.3f}", "-i", str(card_png),
                "-vf", f"fps={fps:.3f},setsar=1,format=yuv420p",
                *enc_args, *bt709_args(),
                "-movflags", "+faststart", str(seg_out),
            ])

        segment_files.append(seg_out)
        graphics_cues.extend(sc.get("graphics", []))
        sub = sc.get("subtitle_refs", {})
        if sub.get("text"):
            subtitle_cues.append({
                "start": float(sub["start_sec"]),
                "end": float(sub["end_sec"]),
                "text": str(sub["text"]),
            })

    # Concatenate normalized CFR segments cleanly (video-only spine)
    concat_txt = safe_work / "concat_list.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in segment_files), encoding="utf-8")
    joined_mp4 = safe_work / "timeline_joined.mp4"
    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(joined_mp4),
    ])

    # Apply safe-zone graphics overlays & optional logo
    cur_video = joined_mp4
    if graphics_cues or (logo_path and logo_path.is_file()):
        gfx_ass = graphics_ops.build_overlays_ass(graphics_cues, safe_work / "overlays.ass", aspect=aspect) if graphics_cues else None
        gfx_out = safe_work / "timeline_with_gfx.mp4"
        graphics_ops.apply_graphics_and_logo(cur_video, gfx_out, gfx_ass, logo_path, aspect=aspect, prefer_nvenc=prefer_nvenc)
        cur_video = gfx_out

    # Build subtitles (.srt, .vtt, .ass)
    sub_res = None
    if subtitle_cues and subtitle_out_dir:
        sub_res = subtitle_ops.generate_subtitles(subtitle_cues, subtitle_out_dir, timeline["project_id"], aspect=aspect)
        if burn_subtitles:
            sub_out = safe_work / "timeline_with_subs.mp4"
            subtitle_ops.burn_subtitles(cur_video, Path(sub_res["ass"]), sub_out, prefer_nvenc=prefer_nvenc)
            cur_video = sub_out

    # Mux audio (master mix WAV if provided, else silent stereo 48kHz AAC so timeline always has compliant stream)
    total_dur = float(probe_file(cur_video)["duration_sec"])
    if audio_mix_wav and audio_mix_wav.is_file():
        audio_args = ["-i", str(audio_mix_wav), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-shortest"]
    else:
        audio_args = ["-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]

    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-i", str(cur_video),
        *audio_args,
        "-c:v", "copy",
        "-movflags", "+faststart",
        str(safe_out),
    ])

    return {
        "operation": "compile_timeline",
        "mode": timeline["mode"],
        "scene_count": len(segment_files),
        "output": str(safe_out),
        "duration_sec": probe_file(safe_out)["duration_sec"],
        "subtitles": sub_res,
    }


def _render_image_pad_blur(
    img_path: Path,
    out_path: Path,
    dur: float,
    w: int,
    h: int,
    fps: float,
    color_filter: str,
    prefer_nvenc: bool,
) -> None:
    """Zero-upscale fallback for images smaller than or mismatched to target canvas."""
    ffmpeg, _ = require_ffmpeg()
    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=16, nvenc_cq=18)
    fc = (
        f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},boxblur=25:5,eq=brightness=-0.12[bg];"
        f"[0:v]scale='min(iw,{w})':'min(ih,{h})':force_original_aspect_ratio=decrease:flags=lanczos,{color_filter}[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={fps:.3f},setsar=1,format=yuv420p[vout]"
    )
    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img_path),
        "-filter_complex", fc,
        "-map", "[vout]",
        *enc_args, *bt709_args(),
        "-movflags", "+faststart", str(out_path),
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate or compile a unified timeline.json.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate")
    p_val.add_argument("timeline_json", type=Path)

    p_comp = sub.add_parser("compile")
    p_comp.add_argument("timeline_json", type=Path)
    p_comp.add_argument("work_dir", type=Path)
    p_comp.add_argument("output_mp4", type=Path)
    p_comp.add_argument("--burn-subs", action="store_true")
    p_comp.add_argument("--sub-dir", type=Path, default=None)
    p_comp.add_argument("--logo", type=Path, default=None)
    p_comp.add_argument("--audio", type=Path, default=None)
    p_comp.add_argument("--cpu", action="store_true")

    args = parser.parse_args()
    tl = load_json(args.timeline_json)
    if args.cmd == "validate":
        validate_timeline(tl)
        print(json.dumps({"status": "VALID", "project_id": tl["project_id"], "mode": tl["mode"], "scenes": len(tl["scenes"])}, indent=2))
    else:
        res = compile_timeline(tl, args.work_dir, args.output_mp4, args.burn_subs, args.sub_dir, args.logo, args.audio, not args.cpu)
        print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
