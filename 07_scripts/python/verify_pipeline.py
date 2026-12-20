"""End-to-end integration test suite for the unified AI Video Production Pipeline (Modes A, B, C)."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import media_probe
import pipeline_orchestrator as po
import qc_validator
import timeline_compiler
from common import PROFILES_JSON, WORKSPACE_ROOT, load_json, require_ffmpeg, run_cmd, save_json

COLOR_PRESETS = WORKSPACE_ROOT / "03_templates" / "color_presets" / "color_presets.json"
SUB_STYLES = WORKSPACE_ROOT / "03_templates" / "subtitle_styles" / "subtitle_styles.json"
BLUEPRINTS = WORKSPACE_ROOT / "03_templates" / "content_blueprints" / "platform_blueprints.json"


def _make_fixtures(fx: Path) -> dict[str, Path]:
    fx.mkdir(parents=True, exist_ok=True)
    ffmpeg, _ = require_ffmpeg()

    # Synthetic 1080p30 4-second video with 2 distinct scenes (action footage)
    vid = fx / "studio_walk_action.mp4"
    run_cmd([
        str(ffmpeg), "-hide_banner", "-y",
        "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=2",
        "-f", "lavfi", "-i", "smptebars=s=1920x1080:r=30:d=2",
        "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0,format=yuv420p[v]",
        "-map", "[v]",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
        "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-color_range", "tv",
        str(vid),
    ])

    # Synthetic 2400x1600 textured images
    img1 = fx / "product_hero.jpg"
    img2 = fx / "detail_macro.jpg"
    for p, bg, fg in [(img1, (24, 42, 68), (220, 120, 45)), (img2, (46, 30, 56), (60, 190, 165))]:
        im = Image.new("RGB", (2400, 1600), bg)
        dr = ImageDraw.Draw(im)
        for x in range(0, 2400, 160):
            dr.line([(x, 0), (x, 1600)], fill=fg, width=4)
        for y in range(0, 1600, 160):
            dr.line([(0, y), (2400, y)], fill=fg, width=4)
        dr.ellipse([850, 450, 1550, 1150], fill=fg, outline=(255, 255, 255), width=12)
        im.save(p, quality=92)

    # Synthetic brand logo PNG
    logo = fx / "brand_logo.png"
    lg = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    ImageDraw.Draw(lg).rounded_rectangle([20, 20, 220, 220], radius=36, fill=(230, 126, 34, 235), outline=(255, 255, 255, 255), width=8)
    lg.save(logo)

    # Synthetic 48kHz VO & music WAV (6s)
    sr = 48000
    t = np.linspace(0, 6.0, int(sr * 6.0), endpoint=False)
    env = (np.sin(2 * np.pi * 1.1 * t) > -0.25).astype(np.float32) * 0.35
    vo = env * (0.6 * np.sin(2 * np.pi * 220 * t) + 0.3 * np.sin(2 * np.pi * 440 * t))
    mus = 0.22 * (np.sin(2 * np.pi * 130.81 * t) + 0.6 * np.sin(2 * np.pi * 196.0 * t))
    vo_wav = fx / "vo.wav"
    mus_wav = fx / "music.wav"
    wavfile.write(vo_wav, sr, (np.clip(vo, -0.95, 0.95) * 32767).astype(np.int16))
    wavfile.write(mus_wav, sr, (np.clip(mus, -0.95, 0.95) * 32767).astype(np.int16))

    # Scripts (English + Bangla)
    s_a = fx / "script_mode_a.md"
    s_a.write_text(
        "## Scene 1: Hook\n"
        "[VISUAL: studio walk action]\n[TEXT: MODE A FOOTAGE PIPELINE]\n[DUR: 2.0]\n"
        "Welcome to the automated footage editing workflow.\n\n"
        "## Scene 2: Result\n"
        "[TEXT: CLEAN 1080P EXPORT]\n[DUR: 2.0]\n"
        "Every scene is matched, graded, and verified automatically.\n",
        encoding="utf-8",
    )

    s_b = fx / "script_mode_b.md"
    s_b.write_text(
        "## দৃশ্য ১: হুক\n"
        "[VISUAL: product hero image]\n[TEXT: বাংলা ও ইংরেজি স্টুডিও]\n[MOTION: ken_burns]\n[DUR: 2.5]\n"
        "স্বাগতম আমাদের অটোমেটেড ভিডিও প্রোডাকশন স্টুডিওতে।\n\n"
        "## দৃশ্য ২: বিস্তারিত\n"
        "[VISUAL: detail macro]\n[TEXT: প্যারালাক্স ও সাবটাইটেল টেস্ট]\n[MOTION: parallax_25d]\n[DUR: 2.5]\n"
        "Local free pipeline with বাংলা সাবটাইটেল টেস্ট in vertical safe zone.\n",
        encoding="utf-8",
    )

    s_c = fx / "script_mode_c.md"
    s_c.write_text(
        "## Scene 1: Action Hook\n"
        "[VISUAL: walk action]\n[ASSET: studio_walk_action.mp4]\n[TEXT: HYBRID MODE C]\n[DUR: 2.0]\n"
        "Start with real studio footage to grab attention.\n\n"
        "## Scene 2: Product Detail\n"
        "[VISUAL: product hero]\n[ASSET: product_hero.jpg]\n[TEXT: UNIFIED TIMELINE]\n[DUR: 2.5]\n"
        "Then blend crisp product photography smoothly on the same timeline.\n",
        encoding="utf-8",
    )

    return {"vid": vid, "img1": img1, "img2": img2, "logo": logo, "vo": vo_wav, "mus": mus_wav, "s_a": s_a, "s_b": s_b, "s_c": s_c}


def _run_full_mode(proj_dir: Path, project_id: str, platform: str, script: Path, videos: list[Path], images: list[Path], vo: Path, mus: Path, logo: Path | None = None) -> dict:
    if proj_dir.exists():
        shutil.rmtree(proj_dir)
    po.init_project(proj_dir, project_id, platform, script, videos, images, vo, mus)
    if logo:
        shutil.copy2(logo, proj_dir / "01_input_immutable" / "brand_overrides" / logo.name)
        qc_validator.create_source_manifest(proj_dir / "01_input_immutable", proj_dir / "01_input_immutable" / "ingest_manifest.json")
        qc_validator.create_source_manifest(proj_dir / "01_input_immutable", proj_dir / "12_manifests" / "ingest_manifest.json")

    st_plan = po.run_analysis_and_planning(proj_dir)
    assert st_plan["current_state"] == "APPROVAL_PENDING"

    # Negative gate check: build must be BLOCKED before plan approval
    try:
        po.build_preview_and_qc(proj_dir)
        raise AssertionError("Plan approval gate failed to block build!")
    except PermissionError:
        plan_gate_blocked = True

    # Resume check: grant approval and continue from saved state
    po.grant_approval(proj_dir, "plan", "Synthetic test approval")
    st_build = po.build_preview_and_qc(proj_dir)
    assert st_build["current_state"] == "FINAL_APPROVAL_PENDING", f"Unexpected state: {st_build['current_state']}"

    # Negative gate check: export must be BLOCKED before final approval
    try:
        po.run_final_export(proj_dir)
        raise AssertionError("Final approval gate failed to block export!")
    except PermissionError:
        final_gate_blocked = True

    po.grant_approval(proj_dir, "final", "Synthetic final approval")
    st_exp = po.run_final_export(proj_dir)
    assert st_exp["current_state"] == "EXPORTED"

    exp_file = Path(st_exp["artifacts"]["final_export"])
    probe = media_probe.probe_file(exp_file)
    qc = load_json(Path(st_exp["artifacts"]["qc_report_json"]))
    imm = qc_validator.verify_source_manifest(proj_dir / "01_input_immutable")
    assert exp_file.is_file() and exp_file.stat().st_size > 1024
    assert imm["status"] == "PASS"

    return {
        "mode_detected": st_exp["mode"],
        "platform": platform,
        "final_state": st_exp["current_state"],
        "plan_gate_blocked": plan_gate_blocked,
        "final_gate_blocked": final_gate_blocked,
        "export_file": str(exp_file),
        "export_resolution": f"{probe['video']['width']}x{probe['video']['height']}",
        "export_fps": probe["video"]["avg_frame_rate"],
        "color_tags": f"{probe['video']['color_primaries']}/{probe['video']['color_transfer']}/{probe['video']['pix_fmt']}",
        "duration_sec": probe["duration_sec"],
        "qc_verdict": qc["verdict"],
        "qc_issues": qc["blocking_issues"],
        "immutability": imm["status"],
        "subtitles_generated": bool(st_exp["artifacts"].get("subtitles")),
    }


def main() -> None:
    root = WORKSPACE_ROOT / "04_working" / "cache" / "pipeline_tests"
    fx = root / "fixtures"
    assets = _make_fixtures(fx)

    # 1. Blueprint reference integrity check (all 6 platforms)
    profs = load_json(PROFILES_JSON)["profiles"]
    colors = load_json(COLOR_PRESETS)["presets"]
    subs = load_json(SUB_STYLES)["styles"]
    bps = load_json(BLUEPRINTS)["blueprints"]
    for name, bp in bps.items():
        assert bp["export_profile_ref"] in profs, f"{name}: bad export_profile_ref"
        assert bp["color_preset_ref"] in colors, f"{name}: bad color_preset_ref"
        assert bp["subtitle_style_ref"] in subs, f"{name}: bad subtitle_style_ref"

    # 2. Incomplete input detection negative test
    empty_in = root / "neg_incomplete" / "01_input_immutable"
    (empty_in / "scripts").mkdir(parents=True, exist_ok=True)
    (empty_in / "scripts" / "only_script.md").write_text("Hello world", encoding="utf-8")
    det_neg = po.detect_mode(empty_in)
    assert det_neg["mode"] is None and "INCOMPLETE_INPUT" in det_neg["error"]

    # 3. Timeline validator negative tests (missing source + illegal upscaling flag)
    bad_tl_ok = False
    try:
        timeline_compiler.validate_timeline({
            "schema_version": "1.0", "project_id": "bad", "mode": "MODE_A", "platform_blueprint": "youtube_long_form",
            "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect": "16:9", "upscaling_allowed": True},
            "scenes": [{"scene_id": "SH001", "duration_sec": 2.0, "source_type": "video", "source_media": "nonexistent.mp4"}],
        })
    except ValueError:
        bad_tl_ok = True
    assert bad_tl_ok

    missing_src_ok = False
    try:
        timeline_compiler.validate_timeline({
            "schema_version": "1.0", "project_id": "bad", "mode": "MODE_A", "platform_blueprint": "youtube_long_form",
            "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect": "16:9", "upscaling_allowed": False},
            "scenes": [{"scene_id": "SH001", "duration_sec": 2.0, "source_type": "video", "source_media": "nonexistent.mp4"}],
        })
    except FileNotFoundError:
        missing_src_ok = True
    assert missing_src_ok

    # 4. Run full end-to-end pipelines for Mode A, Mode B (9:16 Bangla!), and Mode C (4:5 Hybrid!)
    res_a = _run_full_mode(root / "proj_mode_a", "test_mode_a", "youtube_long_form", assets["s_a"], [assets["vid"]], [], assets["vo"], assets["mus"])
    res_b = _run_full_mode(root / "proj_mode_b", "test_mode_b", "youtube_shorts", assets["s_b"], [], [assets["img1"], assets["img2"]], assets["vo"], assets["mus"])
    res_c = _run_full_mode(root / "proj_mode_c", "test_mode_c", "facebook_video", assets["s_c"], [assets["vid"]], [assets["img1"], assets["img2"]], assets["vo"], assets["mus"], assets["logo"])

    summary = {
        "blueprint_integrity_6_of_6": "PASS",
        "incomplete_input_rejected": "PASS",
        "timeline_validator_upscale_blocked": "PASS",
        "timeline_validator_missing_media_blocked": "PASS",
        "mode_a": res_a,
        "mode_b": res_b,
        "mode_c": res_c,
    }
    save_json(root / "pipeline_verification_summary.json", summary)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
