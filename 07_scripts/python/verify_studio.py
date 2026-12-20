"""Offline end-to-end verification suite for Mode B, Mode A, export standards, Bangla/English subtitles, and QC."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_ops
import export_engine
import image_analyzer
import image_video_ops
import media_probe
import qc_validator
import scene_detector
import studio
import subtitle_ops
import video_ops
from common import WORKSPACE_ROOT, assert_not_immutable_media, require_ffmpeg, run_cmd, save_json


def make_photo(path: Path, base_rgb: tuple[int, int, int], accent_rgb: tuple[int, int, int]) -> None:
    im = Image.new("RGB", (2400, 1600), base_rgb)
    dr = ImageDraw.Draw(im)
    for x in range(0, 2400, 120):
        dr.line([(x, 0), (x, 1600)], fill=accent_rgb, width=4)
    for y in range(0, 1600, 120):
        dr.line([(0, y), (2400, y)], fill=accent_rgb, width=4)
    dr.ellipse([850, 450, 1550, 1150], fill=accent_rgb, outline=(255, 255, 255), width=14)
    dr.rectangle([200, 200, 620, 620], outline=(240, 220, 140), width=10)
    im.save(path, quality=92)


def main() -> None:
    root = WORKSPACE_ROOT / "04_working" / "cache" / "verification_tests"
    root.mkdir(parents=True, exist_ok=True)
    results: dict = {}

    # 1. Studio Doctor
    results["doctor"] = studio.doctor()

    # 2. Immutability guard negative test
    try:
        assert_not_immutable_media(root / "mode_b" / "01_input_immutable" / "should_fail.mp4")
        results["immutability_guard"] = "FAIL_DID_NOT_BLOCK"
    except PermissionError:
        results["immutability_guard"] = "PASS_BLOCKED_WRITE"

    # --- MODE B TEST ---
    mb = root / "mode_b"
    mb_in = mb / "01_input_immutable"
    mb_in.mkdir(parents=True, exist_ok=True)

    img1 = mb_in / "photo_01.jpg"
    img2 = mb_in / "photo_02.jpg"
    make_photo(img1, (26, 42, 68), (220, 120, 45))
    make_photo(img2, (48, 28, 54), (65, 190, 165))

    fg_rgba = mb_in / "product_fg.png"
    fg = Image.new("RGBA", (2400, 1600), (0, 0, 0, 0))
    fg_d = ImageDraw.Draw(fg)
    fg_d.rounded_rectangle([960, 480, 1440, 1120], radius=40, fill=(245, 245, 248, 255), outline=(220, 120, 45, 255), width=12)
    fg.save(fg_rgba)

    sr = 48000
    t = np.linspace(0, 5.0, int(sr * 5.0), endpoint=False)
    env = (np.sin(2 * np.pi * 1.2 * t) > -0.2).astype(np.float32) * 0.35
    vo_sig = env * (0.6 * np.sin(2 * np.pi * 220 * t) + 0.3 * np.sin(2 * np.pi * 440 * t) + 0.1 * np.sin(2 * np.pi * 880 * t))
    mus_sig = 0.25 * (np.sin(2 * np.pi * 130.81 * t) + 0.7 * np.sin(2 * np.pi * 196.0 * t) + 0.5 * np.sin(2 * np.pi * 261.63 * t))
    vo_wav = mb_in / "vo_test.wav"
    mus_wav = mb_in / "music_test.wav"
    wavfile.write(vo_wav, sr, (np.clip(vo_sig, -0.95, 0.95) * 32767).astype(np.int16))
    wavfile.write(mus_wav, sr, (np.clip(mus_sig, -0.95, 0.95) * 32767).astype(np.int16))

    qc_validator.create_source_manifest(mb_in)
    mb_img_audit = image_analyzer.analyze_directory(mb_in)
    mb_kb = image_video_ops.render_ken_burns(img1, mb / "kb_test.mp4", duration_sec=2.0, fps=30.0)
    mb_p25_layers = image_video_ops.render_basic_25d_parallax(img1, mb / "p25_layers.mp4", fg_rgba_path=fg_rgba, duration_sec=2.0, fps=30.0)
    mb_p25_single = image_video_ops.render_basic_25d_parallax(img2, mb / "p25_single.mp4", duration_sec=2.0, fps=30.0)
    mb_seq = image_video_ops.build_image_sequence([img1, img2], mb / "seq_16x9.mp4", duration_each=2.5, crossfade_sec=0.4, aspect="16:9", fps=30.0)

    sb_stub = mb / "storyboard_stub.json"
    save_json(sb_stub, {
        "shots": [{
            "shot_id": "SH001",
            "duration_sec": 4.0,
            "asset_path": "01_input_immutable/images_and_photos/photo_01.jpg",
            "motion": {"type": "ai_i2v", "prompt": "Slow smooth cinematic dolly-in with natural light shift"},
        }]
    })
    mb_flow = image_video_ops.generate_google_flow_prompt_sheet(sb_stub, mb / "google_flow_prompts.md")
    mb_audio = audio_ops.mix_voice_and_music(vo_wav, mus_wav, mb / "master_mix.wav", target_lufs=-14.0)

    cues = [
        {"start": 0.2, "end": 2.2, "text": "Welcome to Video Production Studio\nস্বাগতম ভিডিও প্রোডাকশন স্টুডিওতে"},
        {"start": 2.3, "end": 4.4, "text": "Local Free Pipeline — বাংলা সাবটাইটেল টেস্ট"},
    ]
    mb_subs_16 = subtitle_ops.generate_subtitles(cues, mb / "subs", "mode_b_16x9", aspect="16:9")
    mb_subs_9 = subtitle_ops.generate_subtitles(cues, mb / "subs", "mode_b_9x16", aspect="9:16")

    mb_exp_16 = export_engine.export_video(
        mb / "seq_16x9.mp4", mb / "export_16x9_1080p.mp4", "youtube_long_16x9_1080p",
        audio_input=mb / "master_mix.wav", burn_subtitle=Path(mb_subs_16["ass"]), manifest_out=mb / "manifest_16x9.json",
    )
    mb_exp_9 = export_engine.export_video(
        mb / "seq_16x9.mp4", mb / "export_9x16_1080p.mp4", "reels_shorts_9x16_1080p",
        audio_input=mb / "master_mix.wav", burn_subtitle=Path(mb_subs_9["ass"]), manifest_out=mb / "manifest_9x16.json",
    )

    mb_qc_16 = qc_validator.audit_export(
        mb / "export_16x9_1080p.mp4", expected_width=1920, expected_height=1080, expected_fps=30.0,
        max_source_width=2400, max_source_height=1600, immutable_dir=mb_in,
        report_json=mb / "qc_16x9.json", report_md=mb / "qc_16x9.md",
    )
    mb_qc_9 = qc_validator.audit_export(
        mb / "export_9x16_1080p.mp4", expected_width=1080, expected_height=1920, expected_fps=30.0, immutable_dir=mb_in,
    )

    results["mode_b"] = {
        "image_count": mb_img_audit["total_images"],
        "recommended_tier": mb_img_audit["recommended_master_tier"],
        "ken_burns_encoder": mb_kb["encoder"],
        "parallax_layers_mode": mb_p25_layers["mode"],
        "parallax_single_mode": mb_p25_single["mode"],
        "sequence_duration_sec": media_probe.probe_file(mb / "seq_16x9.mp4")["duration_sec"],
        "flow_prompts_count": mb_flow["ai_shot_count"],
        "audio_lufs": mb_audio["loudness"],
        "bangla_detected": mb_subs_16["bangla_unicode_detected"],
        "font_used": mb_subs_16["font_used"],
        "export_16x9_encoder": mb_exp_16["encoder_used"],
        "export_9x16_encoder": mb_exp_9["encoder_used"],
        "qc_16x9_verdict": mb_qc_16["verdict"],
        "qc_16x9_issues": mb_qc_16["blocking_issues"],
        "qc_16x9_notes": mb_qc_16["notes"],
        "qc_9x16_verdict": mb_qc_9["verdict"],
        "immutability": mb_qc_16["source_immutability"]["status"],
    }

    # --- MODE A TEST ---
    ma = root / "mode_a"
    ma_in = ma / "01_input_immutable"
    ma_in.mkdir(parents=True, exist_ok=True)
    ffmpeg, _ = require_ffmpeg()

    raw_vid = ma_in / "raw_multiscene_1080p30.mp4"
    t6 = np.linspace(0, 6.0, int(sr * 6.0), endpoint=False)
    rng = np.random.default_rng(42)
    burst = np.exp(-((t6 - 1.0) / 0.015) ** 2) * np.sin(2 * np.pi * 1200 * t6)
    cam_audio = 0.12 * np.sin(2 * np.pi * 240 * t6) + 0.75 * burst + 0.01 * rng.standard_normal(len(t6))
    burst_ext = np.exp(-((t6 - 0.82) / 0.015) ** 2) * np.sin(2 * np.pi * 1200 * t6)
    ext_audio = 0.12 * np.sin(2 * np.pi * 240 * (t6 + 0.18)) + 0.80 * burst_ext
    cam_wav = ma / "_tmp_cam.wav"
    ext_wav = ma_in / "external_mic.wav"
    wavfile.write(cam_wav, sr, (np.clip(cam_audio, -0.95, 0.95) * 32767).astype(np.int16))
    wavfile.write(ext_wav, sr, (np.clip(ext_audio, -0.95, 0.95) * 32767).astype(np.int16))

    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=2",
        "-f", "lavfi", "-i", "smptebars=s=1920x1080:r=30:d=2",
        "-f", "lavfi", "-i", "mandelbrot=s=1920x1080:r=30,trim=duration=2",
        "-i", str(cam_wav),
        "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0,format=yuv420p[v]",
        "-map", "[v]", "-map", "3:a:0",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
        "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(raw_vid),
    ])
    cam_wav.unlink(missing_ok=True)
    qc_validator.create_source_manifest(ma_in)

    ma_probe = media_probe.probe_file(raw_vid)
    ma_scenes = scene_detector.detect_scenes(raw_vid, threshold=0.35, min_scene_len_sec=0.8)
    ma_sync = audio_ops.sync_external_audio(raw_vid, ext_wav, ma / "synced_cam.mp4")
    video_ops.trim_clip(ma / "synced_cam.mp4", ma / "trim1.mp4", 0.2, 2.2)
    video_ops.trim_clip(ma / "synced_cam.mp4", ma / "trim2.mp4", 3.5, 5.5)
    video_ops.join_clips([ma / "trim1.mp4", ma / "trim2.mp4"], ma / "joined.mp4")
    ma_1x1 = video_ops.convert_aspect(ma / "joined.mp4", ma / "aspect_1x1.mp4", "1:1", mode="auto")
    ma_4x5 = video_ops.convert_aspect(ma / "joined.mp4", ma / "aspect_4x5.mp4", "4:5", mode="auto")

    audio_ops.normalize_loudness(ma / "joined.mp4", ma / "joined_norm.wav", target_lufs=-14.0)
    ma_exp_nv = export_engine.export_video(
        ma / "joined.mp4", ma / "export_nvenc_1080p.mp4", "youtube_long_16x9_1080p",
        audio_input=ma / "joined_norm.wav", force_cpu=False,
    )
    ma_exp_cpu = export_engine.export_video(
        ma / "joined.mp4", ma / "export_cpu_1080p.mp4", "youtube_long_16x9_1080p",
        audio_input=ma / "joined_norm.wav", force_cpu=True,
    )

    try:
        export_engine.export_video(ma / "joined.mp4", ma / "export_illegal_4k.mp4", "youtube_long_16x9_4k")
        upscale_block_result = "FAIL_ALLOWED_4K_UPSCALE"
    except ValueError as exc:
        upscale_block_result = f"PASS_BLOCKED: {exc}"

    ma_qc = qc_validator.audit_export(
        ma / "export_nvenc_1080p.mp4", expected_width=1920, expected_height=1080, expected_fps=30.0,
        max_source_width=1920, max_source_height=1080, immutable_dir=ma_in,
        report_json=ma / "qc_mode_a.json", report_md=ma / "qc_mode_a.md",
    )

    # Negative QC check: intentional 0.6s black segment must be caught
    black_vid = ma / "intentional_black_defect.mp4"
    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=1",
        "-f", "lavfi", "-i", "color=c=black:s=640x360:r=30:d=0.6",
        "-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=1",
        "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0,format=yuv420p[v]",
        "-map", "[v]", "-c:v", "libx264", "-preset", "ultrafast", str(black_vid),
    ])
    black_qc = qc_validator.audit_export(black_vid)

    results["mode_a"] = {
        "probe_resolution": f"{ma_probe['video']['width']}x{ma_probe['video']['height']}",
        "probe_fps": ma_probe["video"]["avg_frame_rate"],
        "probe_eligible_4k": ma_probe["eligible_for_4k"],
        "detected_cuts_sec": [c["time_sec"] for c in ma_scenes["cuts"]],
        "sync_detected_offset_ms": ma_sync["detected_offset_ms"],
        "aspect_1x1_strategy": ma_1x1["strategy_used"],
        "aspect_4x5_strategy": ma_4x5["strategy_used"],
        "export_nvenc_used": ma_exp_nv["encoder_used"],
        "export_cpu_used": ma_exp_cpu["encoder_used"],
        "no_auto_upscale_4k_gate": upscale_block_result,
        "qc_verdict": ma_qc["verdict"],
        "qc_issues": ma_qc["blocking_issues"],
        "qc_notes": ma_qc["notes"],
        "qc_immutability": ma_qc["source_immutability"]["status"],
        "qc_black_defect_caught": (black_qc["verdict"] == "FAIL" and len(black_qc["defects"]["black_segments"]) >= 1),
    }

    save_json(root / "verification_summary.json", results)
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
