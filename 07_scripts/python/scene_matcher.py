"""Scene matcher: matches script scenes to video footage cuts (Mode A), images (Mode B), or both (Mode C Hybrid)."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from common import load_json, save_json

LOW_CONFIDENCE_THRESHOLD = 0.45
TOKEN_RE = re.compile(r"[\u0980-\u09FFa-zA-Z0-9]+")
MOTION_CYCLE = ["push_in", "pan_right", "pull_out", "pan_left"]


def _tokenize(text: str) -> set[str]:
    return {t.lower() for t in TOKEN_RE.findall(text.replace("_", " ").replace("-", " ")) if len(t) > 1}


def _score_candidate(
    scene: dict[str, Any],
    candidate: dict[str, Any],
    order_idx: int,
    total_candidates: int,
    mode: str,
    used_counts: dict[str, int],
) -> tuple[float, list[str]]:
    reasons: list[str] = []
    score = 0.0

    # 1. Explicit [ASSET: filename] match (highest confidence)
    hint = (scene.get("explicit_source_hint") or "").strip().lower()
    cand_name = candidate["name"].lower()
    cand_key = candidate["candidate_id"]
    if hint and (hint in cand_name or hint == cand_key.lower()):
        score += 0.85
        reasons.append(f"explicit_asset_hint_match:{hint}")

    # 2. Keyword overlap against filename & metadata tags
    scene_kw = set(k.lower() for k in scene.get("keywords", [])) | _tokenize(scene.get("visual_requirement", ""))
    cand_kw = _tokenize(cand_name) | _tokenize(candidate.get("tags", ""))
    overlap = sorted(scene_kw & cand_kw)
    if overlap:
        kw_bonus = min(0.55, 0.22 * len(overlap))
        score += kw_bonus
        reasons.append(f"keyword_overlap:{','.join(overlap[:4])}")

    # 3. Quality score contribution
    q = float(candidate.get("quality_score", 0.5))
    score += 0.20 * q
    reasons.append(f"quality_score:{q:.2f}")

    # 4. Mode C (Hybrid) source preference: video favored for action/hook, image favored for detail/still holds
    if mode == "MODE_C":
        if scene.get("actions") and candidate["source_type"] == "video":
            score += 0.12
            reasons.append("hybrid_video_preferred_for_action")
        elif scene.get("beat_role") in ("setup", "body") and not scene.get("actions") and candidate["source_type"] == "image":
            score += 0.05
            reasons.append("hybrid_image_suitable_for_hold")
        elif candidate["source_type"] == "video":
            score += 0.06
            reasons.append("hybrid_video_motion_bonus")

    # 5. Soft sequential bonus to preserve natural file order when keywords don't disambiguate
    if total_candidates > 0 and (order_idx % total_candidates) == candidate.get("seq_index", -1):
        score += 0.18
        reasons.append("sequential_order_alignment")

    # 6. Penalize over-reusing the exact same candidate
    uses = used_counts.get(cand_key, 0)
    if uses > 0:
        penalty = min(0.35, 0.18 * uses)
        score -= penalty
        reasons.append(f"reuse_penalty:{uses}")

    return round(max(0.0, min(1.0, score)), 3), reasons


def _build_candidates(
    mode: str,
    footage_probe: dict[str, Any] | None,
    scene_cuts_by_file: dict[str, dict[str, Any]] | None,
    image_audit: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    seq_idx = 0

    if mode in ("MODE_A", "MODE_C") and footage_probe:
        for item in footage_probe.get("items", []):
            if not item.get("video"):
                continue
            fpath = item["file"]
            fname = item["name"]
            w = item["video"]["width"]
            h = item["video"]["height"]
            dur = float(item["duration_sec"] or 0.0)
            q = 0.85 if (w >= 1920 and h >= 1080) else 0.65
            cuts_info = (scene_cuts_by_file or {}).get(fpath)
            scenes_list = cuts_info.get("scenes", []) if cuts_info else []
            if scenes_list:
                for sc in scenes_list:
                    if sc["duration_sec"] < 0.75:
                        continue
                    candidates.append({
                        "candidate_id": f"VID_{seq_idx + 1:03d}",
                        "seq_index": seq_idx,
                        "source_type": "video",
                        "file": fpath,
                        "name": fname,
                        "source_in_sec": round(float(sc["start_sec"]), 3),
                        "source_out_sec": round(float(sc["end_sec"]), 3),
                        "available_duration_sec": round(float(sc["duration_sec"]), 3),
                        "width": w,
                        "height": h,
                        "eligible_for_4k": bool(item.get("eligible_for_4k")),
                        "fps": item["video"]["avg_frame_rate"] or item["video"]["r_frame_rate"] or 30.0,
                        "focal_point_norm": {"x": 0.5, "y": 0.5},
                        "quality_score": q,
                        "tags": f"video scene {sc['scene_index']}",
                    })
                    seq_idx += 1
            else:
                candidates.append({
                    "candidate_id": f"VID_{seq_idx + 1:03d}",
                    "seq_index": seq_idx,
                    "source_type": "video",
                    "file": fpath,
                    "name": fname,
                    "source_in_sec": 0.0,
                    "source_out_sec": round(dur, 3),
                    "available_duration_sec": round(dur, 3),
                    "width": w,
                    "height": h,
                    "eligible_for_4k": bool(item.get("eligible_for_4k")),
                    "fps": item["video"]["avg_frame_rate"] or item["video"]["r_frame_rate"] or 30.0,
                    "focal_point_norm": {"x": 0.5, "y": 0.5},
                    "quality_score": q,
                    "tags": "video full_clip",
                })
                seq_idx += 1

    if mode in ("MODE_B", "MODE_C") and image_audit:
        for item in image_audit.get("items", []):
            # Skip obvious blur/corrupt flags in scoring
            flags = item.get("quality_flags", [])
            sharp = float(item.get("sharpness_score", 0.0))
            q = 0.85 if (sharp >= 60.0 and "low_sharpness_possible_blur" not in flags) else (0.55 if sharp >= 25.0 else 0.30)
            candidates.append({
                "candidate_id": f"IMG_{seq_idx + 1:03d}",
                "seq_index": seq_idx,
                "source_type": "image",
                "file": item["file"],
                "name": item["name"],
                "source_in_sec": 0.0,
                "source_out_sec": 0.0,
                "available_duration_sec": 999.0,
                "width": int(item["width"]),
                "height": int(item["height"]),
                "eligible_for_4k": bool(item.get("headroom", {}).get("4k_16x9", {}).get("eligible_with_ken_burns")),
                "fps": 30.0,
                "focal_point_norm": item.get("estimated_focal_point_norm", {"x": 0.5, "y": 0.5}),
                "quality_score": q,
                "tags": f"image {item.get('orientation', '')}",
            })
            seq_idx += 1

    return candidates


def match_scenes(
    mode: str,
    script_breakdown: dict[str, Any],
    footage_probe: dict[str, Any] | None = None,
    scene_cuts_by_file: dict[str, dict[str, Any]] | None = None,
    image_audit: dict[str, Any] | None = None,
    out_storyboard_json: Path | None = None,
    out_editing_plan_json: Path | None = None,
    aspect: str = "16:9",
) -> tuple[dict[str, Any], dict[str, Any]]:
    candidates = _build_candidates(mode, footage_probe, scene_cuts_by_file, image_audit)
    scenes = script_breakdown.get("scenes", [])
    used_counts: dict[str, int] = {}
    matched_shots: list[dict[str, Any]] = []
    missing_coverage: list[str] = []
    low_conf_shots: list[str] = []
    cursor = 0.0

    for idx, scene in enumerate(scenes):
        sid = scene["scene_id"]
        target_dur = float(scene["est_duration_sec"])

        if not candidates:
            missing_coverage.append(sid)
            matched_shots.append({
                "shot_id": sid,
                "scene_id": sid,
                "beat_role": scene["beat_role"],
                "script_segment": scene["narration"],
                "on_screen_text": scene["on_screen_text"],
                "start_sec": round(cursor, 3),
                "duration_sec": target_dur,
                "end_sec": round(cursor + target_dur, 3),
                "coverage_status": "MISSING_COVERAGE",
                "source_type": "graphic_card",
                "asset_path": None,
                "source_in_sec": 0.0,
                "source_out_sec": target_dur,
                "confidence": 0.0,
                "low_confidence_review_required": True,
                "match_reasons": ["no_media_candidates_available"],
                "fallback_recommendation": "Provide matching video/image asset, use local graphic card, or prepare manual Google Flow prompt.",
                "ranked_alternatives": [],
                "motion": {"type": "static_card"},
                "transition_out": {"type": "cut", "duration_sec": 0.0},
                "focal_point_norm": {"x": 0.5, "y": 0.5},
                "aspect": aspect,
            })
            cursor += target_dur
            continue

        scored = []
        for c in candidates:
            sc, rsn = _score_candidate(scene, c, idx, len(candidates), mode, used_counts)
            scored.append((sc, rsn, c))
        scored.sort(key=lambda x: x[0], reverse=True)

        best_score, best_reasons, best = scored[0]
        used_counts[best["candidate_id"]] = used_counts.get(best["candidate_id"], 0) + 1
        low_conf = best_score < LOW_CONFIDENCE_THRESHOLD
        if low_conf:
            low_conf_shots.append(sid)

        if best["source_type"] == "video":
            avail = best["available_duration_sec"]
            use_dur = round(min(target_dur, avail), 3) if avail >= 0.75 else target_dur
            src_in = best["source_in_sec"]
            src_out = round(src_in + use_dur, 3)
            motion_spec = {"type": "native_video", "note": "Preserves original camera motion"}
        else:
            use_dur = target_dur
            src_in = 0.0
            src_out = use_dur
            pan_vec = scene.get("motion_hint") or MOTION_CYCLE[idx % len(MOTION_CYCLE)]
            if pan_vec == "ai_i2v":
                motion_spec = {
                    "type": "ai_i2v",
                    "local_fallback": "ken_burns",
                    "pan": "push_in",
                    "zoom_start": 1.0,
                    "zoom_end": 1.10,
                    "prompt": f"Subtle cinematic camera motion matching: {scene['visual_requirement']}. Preserve exact geometry and lighting; no morphing.",
                    "note": "Local fallback uses FFmpeg/OpenCV Ken Burns; generate genuine AI clip manually via Google Flow if desired.",
                }
            elif pan_vec == "parallax_25d":
                motion_spec = {
                    "type": "parallax_25d",
                    "note": "Basic local 2.5D focal-depth parallax (not equivalent to genuine AI-generated video).",
                }
            else:
                motion_spec = {
                    "type": "ken_burns",
                    "pan": pan_vec if pan_vec in MOTION_CYCLE else MOTION_CYCLE[idx % len(MOTION_CYCLE)],
                    "zoom_start": 1.0,
                    "zoom_end": 1.10,
                    "note": "Local sub-pixel cosine-eased Ken Burns motion (not equivalent to genuine AI-generated video).",
                }

        alternatives = [
            {
                "candidate_id": alt["candidate_id"],
                "source_type": alt["source_type"],
                "name": alt["name"],
                "file": alt["file"],
                "confidence": asc,
                "reasons": arsn,
            }
            for asc, arsn, alt in scored[1:4]
        ]

        transition = (
            {"type": "crossfade", "duration_sec": 0.35}
            if (idx < len(scenes) - 1 and mode in ("MODE_B", "MODE_C") and best["source_type"] == "image")
            else {"type": "cut", "duration_sec": 0.0}
        )

        matched_shots.append({
            "shot_id": sid,
            "scene_id": sid,
            "beat_role": scene["beat_role"],
            "script_segment": scene["narration"],
            "on_screen_text": scene["on_screen_text"],
            "audio_cue": scene.get("audio_cue"),
            "start_sec": round(cursor, 3),
            "duration_sec": use_dur,
            "end_sec": round(cursor + use_dur, 3),
            "coverage_status": "MATCHED_LOW_CONFIDENCE" if low_conf else "MATCHED",
            "source_type": best["source_type"],
            "asset_path": best["file"],
            "asset_name": best["name"],
            "source_in_sec": src_in,
            "source_out_sec": src_out,
            "source_resolution": f"{best['width']}x{best['height']}",
            "eligible_for_4k": best["eligible_for_4k"],
            "confidence": best_score,
            "low_confidence_review_required": low_conf,
            "match_reasons": best_reasons,
            "fallback_recommendation": (
                "Review match before approval; low semantic confidence."
                if low_conf else None
            ),
            "ranked_alternatives": alternatives,
            "motion": motion_spec,
            "transition_out": transition,
            "focal_point_norm": best["focal_point_norm"],
            "aspect": aspect,
        })
        cursor += use_dur

    storyboard = {
        "schema_version": "1.0",
        "mode": mode,
        "aspect": aspect,
        "total_shots": len(matched_shots),
        "estimated_total_sec": round(cursor, 3),
        "missing_coverage_shots": missing_coverage,
        "low_confidence_shots": low_conf_shots,
        "shots": matched_shots,
    }

    editing_plan = {
        "schema_version": "1.0",
        "mode": mode,
        "aspect": aspect,
        "summary": {
            "video_shots": sum(1 for s in matched_shots if s["source_type"] == "video"),
            "image_shots": sum(1 for s in matched_shots if s["source_type"] == "image"),
            "graphic_card_shots": sum(1 for s in matched_shots if s["source_type"] == "graphic_card"),
            "missing_coverage_count": len(missing_coverage),
            "low_confidence_count": len(low_conf_shots),
            "requires_human_approval_before_render": True,
        },
        "ai_i2v_note": "No automated AI video API is installed or enabled. Use manual Google Flow prompt sheet for optional hero clips.",
        "shot_sequence": [
            {
                "shot_id": s["shot_id"],
                "source_type": s["source_type"],
                "asset_name": s.get("asset_name"),
                "duration_sec": s["duration_sec"],
                "motion_type": s["motion"]["type"],
                "transition_out": s["transition_out"]["type"],
                "confidence": s["confidence"],
                "coverage_status": s["coverage_status"],
            }
            for s in matched_shots
        ],
    }

    if out_storyboard_json:
        save_json(out_storyboard_json, storyboard)
    if out_editing_plan_json:
        save_json(out_editing_plan_json, editing_plan)

    return storyboard, editing_plan


def main() -> None:
    parser = argparse.ArgumentParser(description="Match script scenes to analyzed footage and/or images.")
    parser.add_argument("--mode", choices=["MODE_A", "MODE_B", "MODE_C"], required=True)
    parser.add_argument("--script-json", type=Path, required=True)
    parser.add_argument("--footage-probe", type=Path, default=None)
    parser.add_argument("--image-audit", type=Path, default=None)
    parser.add_argument("--aspect", default="16:9")
    parser.add_argument("--out-storyboard", type=Path, required=True)
    parser.add_argument("--out-plan", type=Path, required=True)
    args = parser.parse_args()

    sb, ep = match_scenes(
        mode=args.mode,
        script_breakdown=load_json(args.script_json),
        footage_probe=load_json(args.footage_probe) if args.footage_probe else None,
        image_audit=load_json(args.image_audit) if args.image_audit else None,
        out_storyboard_json=args.out_storyboard,
        out_editing_plan_json=args.out_plan,
        aspect=args.aspect,
    )
    print(json.dumps({"storyboard": sb, "editing_plan": ep}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
