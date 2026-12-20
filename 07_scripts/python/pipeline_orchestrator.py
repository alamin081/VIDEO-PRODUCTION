"""Central AI Video Production Pipeline Orchestrator (Mode A, Mode B, Mode C Hybrid)."""
from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import audio_ops
import export_engine
import image_analyzer
import image_video_ops
import media_probe
import qc_validator
import scene_detector
import scene_matcher
import script_analyzer
import timeline_compiler
from common import (
    PROFILES_JSON,
    WORKSPACE_ROOT,
    assert_not_immutable_media,
    load_json,
    save_json,
)

BLUEPRINTS_JSON = WORKSPACE_ROOT / "03_templates" / "content_blueprints" / "platform_blueprints.json"
PROJECT_FOLDERS = [
    "01_input_immutable/raw_videos",
    "01_input_immutable/images_and_photos",
    "01_input_immutable/scripts",
    "01_input_immutable/voiceovers",
    "01_input_immutable/music",
    "01_input_immutable/reference_media",
    "01_input_immutable/brand_overrides",
    "02_analysis",
    "03_storyboard",
    "04_editing_plan",
    "05_timeline",
    "06_working/motion_clips",
    "06_working/proxies",
    "06_working/graphics",
    "06_working/ai_i2v_and_depth/flow_clips",
    "07_audio",
    "08_subtitles",
    "09_previews",
    "10_exports",
    "11_qc",
    "12_manifests",
    "logs",
]

VIDEO_EXTS = media_probe.VIDEO_EXTS
IMAGE_EXTS = image_analyzer.IMAGE_EXTS
SCRIPT_EXTS = {".md", ".txt"}
AUDIO_EXTS = media_probe.AUDIO_EXTS


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _log(project_root: Path, message: str) -> None:
    log_file = project_root / "logs" / "pipeline.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with log_file.open("a", encoding="utf-8") as fh:
        fh.write(f"[{_now_iso()}] {message}\n")


def detect_mode(immutable_dir: Path) -> dict[str, Any]:
    """Deterministic input-based mode detection (Video+Script=A, Images+Script=B, Both+Script=C)."""
    all_files = [
        p for p in immutable_dir.rglob("*")
        if p.is_file() and p.name.lower() != "ingest_manifest.json"
    ]
    videos = [p for p in all_files if p.suffix.lower() in VIDEO_EXTS and "reference_media" not in [x.lower() for x in p.parts]]
    images = [p for p in all_files if p.suffix.lower() in IMAGE_EXTS and "brand_overrides" not in [x.lower() for x in p.parts]]
    scripts = [p for p in all_files if p.suffix.lower() in SCRIPT_EXTS and "scripts" in [x.lower() for x in p.parts]]
    if not scripts:
        # Also allow root-level script drop inside 01_input_immutable/
        scripts = [p for p in immutable_dir.iterdir() if p.is_file() and p.suffix.lower() in SCRIPT_EXTS]

    if not scripts:
        return {
            "mode": None,
            "error": "INCOMPLETE_INPUT: No script (.md/.txt) found in 01_input_immutable/scripts/. Clarification required.",
            "videos": len(videos),
            "images": len(images),
            "scripts": 0,
        }
    if videos and images:
        mode = "MODE_C"
    elif videos:
        mode = "MODE_A"
    elif images:
        mode = "MODE_B"
    else:
        return {
            "mode": None,
            "error": "INCOMPLETE_INPUT: Script found, but neither video footage nor images exist in 01_input_immutable/. Clarification required.",
            "videos": 0,
            "images": 0,
            "scripts": len(scripts),
        }

    return {
        "mode": mode,
        "error": None,
        "videos": len(videos),
        "images": len(images),
        "scripts": len(scripts),
        "primary_script": str(scripts[0].resolve()),
    }


def _state_path(project_root: Path) -> Path:
    return project_root / "12_manifests" / "pipeline_state.json"


def _load_state(project_root: Path) -> dict[str, Any]:
    return load_json(_state_path(project_root))


def _save_state(project_root: Path, state: dict[str, Any], new_state: str | None = None, note: str | None = None) -> dict[str, Any]:
    if new_state:
        state["current_state"] = new_state
        if new_state not in state["completed_stages"] and new_state not in ("FAILED", "APPROVAL_PENDING", "FINAL_APPROVAL_PENDING"):
            state["completed_stages"].append(new_state)
    if note:
        state["history"].append({"at_utc": _now_iso(), "state": state["current_state"], "note": note})
        _log(project_root, f"[{state['current_state']}] {note}")
    state["updated_at_utc"] = _now_iso()
    save_json(_state_path(project_root), state)
    return state


def _fail(project_root: Path, state: dict[str, Any], error_msg: str) -> None:
    state["errors"].append({"at_utc": _now_iso(), "error": error_msg})
    _save_state(project_root, state, "FAILED", error_msg)


def init_project(
    project_root: Path,
    project_id: str,
    platform_blueprint: str = "youtube_long_form",
    script_src: Path | None = None,
    videos: list[Path] | None = None,
    images: list[Path] | None = None,
    voiceover_src: Path | None = None,
    music_src: Path | None = None,
) -> dict[str, Any]:
    """Create a non-destructive project folder, copy supplied inputs safely, hash originals, and detect mode."""
    bps = load_json(BLUEPRINTS_JSON)["blueprints"]
    if platform_blueprint not in bps:
        raise ValueError(f"Unknown platform blueprint '{platform_blueprint}'. Options: {list(bps)}")

    safe_root = assert_not_immutable_media(project_root)
    for rel in PROJECT_FOLDERS:
        (safe_root / rel).mkdir(parents=True, exist_ok=True)

    imm = safe_root / "01_input_immutable"
    if script_src:
        shutil.copy2(script_src, imm / "scripts" / script_src.name)
    for v in videos or []:
        shutil.copy2(v, imm / "raw_videos" / v.name)
    for im in images or []:
        shutil.copy2(im, imm / "images_and_photos" / im.name)
    if voiceover_src:
        shutil.copy2(voiceover_src, imm / "voiceovers" / voiceover_src.name)
    if music_src:
        shutil.copy2(music_src, imm / "music" / music_src.name)

    state: dict[str, Any] = {
        "schema_version": "1.0",
        "project_id": project_id,
        "project_root": str(safe_root.resolve()),
        "mode": None,
        "platform_blueprint": platform_blueprint,
        "current_state": "CREATED",
        "completed_stages": ["CREATED"],
        "approvals": {"plan_approved": False, "plan_approved_at": None, "final_approved": False, "final_approved_at": None},
        "artifacts": {},
        "history": [{"at_utc": _now_iso(), "state": "CREATED", "note": f"Project scaffolded for blueprint={platform_blueprint}"}],
        "errors": [],
    }
    _save_state(safe_root, state)

    det = detect_mode(imm)
    if det["error"]:
        _fail(safe_root, state, det["error"])
        raise ValueError(det["error"])

    # Create immutable SHA-256 baseline manifest
    manifest = qc_validator.create_source_manifest(imm, safe_root / "12_manifests" / "ingest_manifest.json")
    # Also keep standard copy inside 01_input_immutable/ingest_manifest.json (explicitly permitted by guard)
    qc_validator.create_source_manifest(imm, imm / "ingest_manifest.json")

    state["mode"] = det["mode"]
    state["artifacts"]["primary_script"] = det["primary_script"]
    state["artifacts"]["ingest_manifest"] = str((safe_root / "12_manifests" / "ingest_manifest.json").resolve())
    state["artifacts"]["input_counts"] = {"videos": det["videos"], "images": det["images"], "scripts": det["scripts"], "hashed_files": manifest["file_count"]}
    _save_state(safe_root, state, "INPUT_VALIDATED", f"Detected {det['mode']} ({det['videos']} video, {det['images']} image, {det['scripts']} script).")
    return state


def run_analysis_and_planning(project_root: Path, wpm: float = 150.0) -> dict[str, Any]:
    """Run script analysis, media probing/scene detection/image audit, scene matching, storyboard, and stop at APPROVAL_PENDING."""
    state = _load_state(project_root)
    if state["current_state"] not in ("INPUT_VALIDATED", "ANALYZED", "STORYBOARD_READY", "APPROVAL_PENDING", "FAILED"):
        return state

    imm = project_root / "01_input_immutable"
    mode = state["mode"]
    bp = load_json(BLUEPRINTS_JSON)["blueprints"][state["platform_blueprint"]]
    aspect = bp["aspect"]

    try:
        # 1. Script analysis
        script_path = Path(state["artifacts"]["primary_script"])
        sb_json_in = project_root / "02_analysis" / "script_breakdown.json"
        vo_clean = project_root / "02_analysis" / "script_vo_clean.txt"
        breakdown = script_analyzer.analyze_script(script_path, target_wpm=wpm, out_breakdown_json=sb_json_in, out_vo_clean_txt=vo_clean)
        state["artifacts"]["script_breakdown"] = str(sb_json_in.resolve())

        # 2. Footage analysis (Mode A & C)
        footage_probe = None
        cuts_by_file: dict[str, dict[str, Any]] = {}
        if mode in ("MODE_A", "MODE_C"):
            vid_dir = imm / "raw_videos"
            footage_probe = media_probe.probe_directory(vid_dir)
            fp_path = project_root / "02_analysis" / "footage_probe.json"
            save_json(fp_path, footage_probe)
            state["artifacts"]["footage_probe"] = str(fp_path.resolve())
            for item in footage_probe.get("items", []):
                if item.get("video"):
                    sc = scene_detector.detect_scenes(Path(item["file"]), threshold=0.35, min_scene_len_sec=0.75)
                    cuts_by_file[item["file"]] = sc
            cuts_path = project_root / "02_analysis" / "scene_cuts.json"
            save_json(cuts_path, cuts_by_file)
            state["artifacts"]["scene_cuts"] = str(cuts_path.resolve())

        # 3. Image analysis (Mode B & C)
        img_audit = None
        if mode in ("MODE_B", "MODE_C"):
            img_dir = imm / "images_and_photos"
            img_audit = image_analyzer.analyze_directory(img_dir)
            ia_path = project_root / "02_analysis" / "image_audit.json"
            save_json(ia_path, img_audit)
            state["artifacts"]["image_audit"] = str(ia_path.resolve())

        _save_state(project_root, state, "ANALYZED", f"Script ({breakdown['scene_count']} scenes) and media analysis completed.")

        # 4. Scene matching + Storyboard + Editing plan
        sb_path = project_root / "03_storyboard" / "storyboard.json"
        ep_path = project_root / "04_editing_plan" / "editing_plan.json"
        storyboard, editing_plan = scene_matcher.match_scenes(
            mode=mode,
            script_breakdown=breakdown,
            footage_probe=footage_probe,
            scene_cuts_by_file=cuts_by_file,
            image_audit=img_audit,
            out_storyboard_json=sb_path,
            out_editing_plan_json=ep_path,
            aspect=aspect,
        )
        state["artifacts"]["storyboard"] = str(sb_path.resolve())
        state["artifacts"]["editing_plan"] = str(ep_path.resolve())

        # Optional Google Flow manual prompt sheet for Mode B/C
        if mode in ("MODE_B", "MODE_C"):
            flow_md = project_root / "06_working" / "ai_i2v_and_depth" / "google_flow_prompts.md"
            image_video_ops.generate_google_flow_prompt_sheet(sb_path, flow_md)
            state["artifacts"]["google_flow_prompts"] = str(flow_md.resolve())

        _save_state(project_root, state, "STORYBOARD_READY", f"Storyboard ready ({storyboard['total_shots']} shots; missing={len(storyboard['missing_coverage_shots'])}; low_conf={len(storyboard['low_confidence_shots'])}).")
        _save_state(project_root, state, "APPROVAL_PENDING", "Awaiting human approval of storyboard & editing plan before editing/rendering.")
        return state
    except Exception as exc:
        _fail(project_root, state, str(exc))
        raise


def grant_approval(project_root: Path, stage: str, note: str = "Approved by user") -> dict[str, Any]:
    state = _load_state(project_root)
    if stage == "plan":
        if state["current_state"] != "APPROVAL_PENDING":
            raise RuntimeError(f"Cannot approve plan while state is '{state['current_state']}' (expected APPROVAL_PENDING).")
        state["approvals"]["plan_approved"] = True
        state["approvals"]["plan_approved_at"] = _now_iso()
        return _save_state(project_root, state, "APPROVED", note)
    elif stage == "final":
        if state["current_state"] not in ("QC_PASSED", "FINAL_APPROVAL_PENDING"):
            raise RuntimeError(f"Cannot grant final approval while state is '{state['current_state']}' (expected QC_PASSED/FINAL_APPROVAL_PENDING).")
        state["approvals"]["final_approved"] = True
        state["approvals"]["final_approved_at"] = _now_iso()
        return _save_state(project_root, state, "FINAL_APPROVAL_PENDING", f"Final export approved: {note}")
    else:
        raise ValueError("stage must be 'plan' or 'final'")


def _prepare_audio(project_root: Path, bp: dict[str, Any]) -> tuple[Path | None, bool]:
    """Mix/normalize supplied VO and/or music cleanly; returns (master_wav_or_none, is_real_audio)."""
    imm = project_root / "01_input_immutable"
    vo_files = sorted(p for p in (imm / "voiceovers").glob("*") if p.is_file() and p.suffix.lower() in AUDIO_EXTS)
    mus_files = sorted(p for p in (imm / "music").glob("*") if p.is_file() and p.suffix.lower() in AUDIO_EXTS)
    out_wav = project_root / "07_audio" / "master_mix.wav"
    if vo_files and mus_files:
        audio_ops.mix_voice_and_music(vo_files[0], mus_files[0], out_wav, target_lufs=-14.0, report_json=project_root / "07_audio" / "loudness_report.json")
        return out_wav, True
    if vo_files:
        audio_ops.normalize_loudness(vo_files[0], out_wav, target_lufs=-14.0)
        return out_wav, True
    if mus_files:
        audio_ops.normalize_loudness(mus_files[0], out_wav, target_lufs=-14.0)
        return out_wav, True
    return None, False


def build_preview_and_qc(project_root: Path, prefer_nvenc: bool = True) -> dict[str, Any]:
    """Compile unified timeline, render preview, and run full QC validation. Hard-blocked without plan approval."""
    state = _load_state(project_root)
    if not state["approvals"].get("plan_approved"):
        raise PermissionError("APPROVAL GATE BLOCK: Cannot build timeline or render preview before plan approval (`approve --stage plan`).")

    bp = load_json(BLUEPRINTS_JSON)["blueprints"][state["platform_blueprint"]]
    sb = load_json(Path(state["artifacts"]["storyboard"]))
    imm = project_root / "01_input_immutable"
    mode = state["mode"]
    aspect = bp["aspect"]

    try:
        # Determine native FPS & genuine 4K eligibility
        fps = 30.0
        eligible_4k = False
        if mode in ("MODE_A", "MODE_C") and state["artifacts"].get("footage_probe"):
            fp = load_json(Path(state["artifacts"]["footage_probe"]))
            fps = float(fp.get("dominant_fps") or 30.0)
            eligible_4k = bool(fp.get("eligible_for_4k_master"))
        if mode in ("MODE_B", "MODE_C") and state["artifacts"].get("image_audit"):
            ia = load_json(Path(state["artifacts"]["image_audit"]))
            img_4k = bool(ia.get("eligible_for_4k_16x9_with_motion"))
            eligible_4k = (eligible_4k and img_4k) if mode == "MODE_C" else img_4k

        # Prepare audio mix if audio supplied
        audio_wav, is_real_audio = _prepare_audio(project_root, bp)
        audio_refs = {"master_mix_wav": str(audio_wav.resolve()), "has_real_audio": is_real_audio} if audio_wav else {"has_real_audio": False}

        # Build & validate unified timeline
        tl_path = project_root / "05_timeline" / "timeline.json"
        tl = timeline_compiler.build_timeline_from_storyboard(
            project_id=state["project_id"],
            mode=mode,
            platform_blueprint=state["platform_blueprint"],
            storyboard=sb,
            aspect=aspect,
            fps=fps,
            color_preset=bp.get("color_preset_ref", "neutral_clean"),
            audio_refs=audio_refs,
            eligible_4k=eligible_4k,
            out_timeline_json=tl_path,
        )
        state["artifacts"]["timeline"] = str(tl_path.resolve())
        _save_state(project_root, state, "TIMELINE_READY", f"Unified timeline built ({len(tl['scenes'])} scenes, {tl['canvas']['width']}x{tl['canvas']['height']}@{tl['canvas']['fps']}fps).")

        _save_state(project_root, state, "EDITING", "Compiling timeline segments, graphics, audio, and subtitles.")
        preview_mp4 = project_root / "09_previews" / f"{state['project_id']}_preview.mp4"
        brand_logos = sorted(p for p in (imm / "brand_overrides").glob("*.png"))
        comp_res = timeline_compiler.compile_timeline(
            timeline=tl,
            work_dir=project_root / "06_working" / "compile",
            output_video=preview_mp4,
            burn_subtitles=bool(bp.get("burn_subtitles")),
            subtitle_out_dir=project_root / "08_subtitles",
            logo_path=brand_logos[0] if brand_logos else None,
            audio_mix_wav=audio_wav,
            prefer_nvenc=prefer_nvenc,
        )
        state["artifacts"]["preview_mp4"] = str(preview_mp4.resolve())
        state["artifacts"]["subtitles"] = comp_res.get("subtitles")
        _save_state(project_root, state, "PREVIEW_READY", f"Preview rendered ({comp_res['duration_sec']}s).")

        # QC validation
        _save_state(project_root, state, "QC_RUNNING", "Running automated QC & SHA-256 immutability verification.")
        qc_json = project_root / "11_qc" / "qc_report.json"
        qc_md = project_root / "11_qc" / "qc_report.md"
        qc_res = qc_validator.audit_export(
            export_path=preview_mp4,
            expected_width=int(tl["canvas"]["width"]),
            expected_height=int(tl["canvas"]["height"]),
            expected_fps=float(tl["canvas"]["fps"]),
            target_lufs=-14.0 if is_real_audio else -70.0,
            immutable_dir=imm,
            report_json=qc_json,
            report_md=qc_md,
        )
        # If silent draft (no audio supplied), do not fail LUFS purely because anullsrc is -inf
        if not is_real_audio and any("Loudness out of bounds" in b for b in qc_res["blocking_issues"]):
            qc_res["blocking_issues"] = [b for b in qc_res["blocking_issues"] if "Loudness out of bounds" not in b]
            qc_res["notes"].append("No real audio supplied; LUFS check skipped for silent preview.")
            qc_res["verdict"] = "FAIL" if qc_res["blocking_issues"] else "PASS_WITH_NOTES"
            save_json(qc_json, qc_res)

        state["artifacts"]["qc_report_json"] = str(qc_json.resolve())
        state["artifacts"]["qc_report_md"] = str(qc_md.resolve())
        if qc_res["verdict"] == "FAIL":
            _fail(project_root, state, f"QC FAILED: {qc_res['blocking_issues']}")
            return state

        _save_state(project_root, state, "QC_PASSED", f"QC verdict: {qc_res['verdict']}")
        _save_state(project_root, state, "FINAL_APPROVAL_PENDING", "Awaiting final approval before final export packaging.")
        return state
    except Exception as exc:
        _fail(project_root, state, str(exc))
        raise


def run_final_export(project_root: Path, prefer_nvenc: bool = True) -> dict[str, Any]:
    """Export final deliverable + manifest. Hard-blocked without QC pass and final approval."""
    state = _load_state(project_root)
    if not state["approvals"].get("final_approved"):
        raise PermissionError("FINAL APPROVAL GATE BLOCK: Cannot export before final approval (`approve --stage final`).")

    bp = load_json(BLUEPRINTS_JSON)["blueprints"][state["platform_blueprint"]]
    profile_ref = bp["export_profile_ref"]
    preview_mp4 = Path(state["artifacts"]["preview_mp4"])
    out_mp4 = project_root / "10_exports" / f"{state['project_id']}_{state['platform_blueprint']}_final.mp4"
    manifest_out = project_root / "12_manifests" / "export_manifest.json"

    try:
        res = export_engine.export_video(
            video_input=preview_mp4,
            output_path=out_mp4,
            profile_name=profile_ref,
            force_cpu=not prefer_nvenc,
            manifest_out=manifest_out,
        )
        # Re-verify immutability on final export
        imm_check = qc_validator.verify_source_manifest(project_root / "01_input_immutable")
        if imm_check["status"] != "PASS":
            raise RuntimeError(f"Source immutability breach detected before export completion: {imm_check}")

        state["artifacts"]["final_export"] = str(out_mp4.resolve())
        state["artifacts"]["export_manifest"] = str(manifest_out.resolve())
        _save_state(project_root, state, "EXPORTED", f"Final export verified ({res['encoder_used']}, SHA-256={res['output_sha256'][:12]}...).")
        return state
    except Exception as exc:
        _fail(project_root, state, str(exc))
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Video Production Pipeline Orchestrator (Mode A/B/C).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("project_root", type=Path)
    p_init.add_argument("--project-id", required=True)
    p_init.add_argument("--platform", default="youtube_long_form")
    p_init.add_argument("--script", type=Path, default=None)
    p_init.add_argument("--videos", nargs="*", type=Path, default=[])
    p_init.add_argument("--images", nargs="*", type=Path, default=[])
    p_init.add_argument("--voiceover", type=Path, default=None)
    p_init.add_argument("--music", type=Path, default=None)

    p_det = sub.add_parser("detect-mode")
    p_det.add_argument("immutable_dir", type=Path)

    p_plan = sub.add_parser("plan")
    p_plan.add_argument("project_root", type=Path)
    p_plan.add_argument("--wpm", type=float, default=150.0)

    p_app = sub.add_parser("approve")
    p_app.add_argument("project_root", type=Path)
    p_app.add_argument("--stage", choices=["plan", "final"], required=True)
    p_app.add_argument("--note", default="Approved by user")

    p_build = sub.add_parser("build")
    p_build.add_argument("project_root", type=Path)
    p_build.add_argument("--cpu", action="store_true")

    p_exp = sub.add_parser("export")
    p_exp.add_argument("project_root", type=Path)
    p_exp.add_argument("--cpu", action="store_true")

    p_st = sub.add_parser("status")
    p_st.add_argument("project_root", type=Path)

    args = parser.parse_args()
    if args.cmd == "init":
        res = init_project(args.project_root, args.project_id, args.platform, args.script, args.videos, args.images, args.voiceover, args.music)
    elif args.cmd == "detect-mode":
        res = detect_mode(args.immutable_dir)
    elif args.cmd == "plan":
        res = run_analysis_and_planning(args.project_root, args.wpm)
    elif args.cmd == "approve":
        res = grant_approval(args.project_root, args.stage, args.note)
    elif args.cmd == "build":
        res = build_preview_and_qc(args.project_root, not args.cpu)
    elif args.cmd == "export":
        res = run_final_export(args.project_root, not args.cpu)
    else:
        res = _load_state(args.project_root)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
