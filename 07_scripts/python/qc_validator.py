"""Quality Control validator: SHA-256 source integrity, resolution/FPS/no-upscale validation, black/freeze/silence & LUFS checks."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from audio_ops import measure_loudness
from common import assert_not_immutable_media, load_json, require_ffmpeg, run_cmd, save_json, sha256_file
from media_probe import probe_file


def create_source_manifest(immutable_dir: Path, manifest_path: Path | None = None) -> dict[str, Any]:
    """Hash every original source file inside 01_input_immutable/ without modifying any media."""
    out = manifest_path or (immutable_dir / "ingest_manifest.json")
    files = sorted(
        p for p in immutable_dir.rglob("*")
        if p.is_file() and p.name.lower() != "ingest_manifest.json"
    )
    entries = []
    for f in files:
        entries.append({
            "relative_path": f.relative_to(immutable_dir).as_posix(),
            "size_bytes": f.stat().st_size,
            "sha256": sha256_file(f),
        })
    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "immutable_root": str(immutable_dir.resolve()),
        "file_count": len(entries),
        "files": entries,
    }
    save_json(out, manifest)
    return manifest


def verify_source_manifest(immutable_dir: Path, manifest_path: Path | None = None) -> dict[str, Any]:
    """Verify every original source file matches its recorded SHA-256 checksum."""
    m_path = manifest_path or (immutable_dir / "ingest_manifest.json")
    manifest = load_json(m_path)
    missing: list[str] = []
    mismatched: list[str] = []
    verified = 0

    for entry in manifest.get("files", []):
        rel = entry["relative_path"]
        target = immutable_dir / rel
        if not target.is_file():
            missing.append(rel)
            continue
        actual_hash = sha256_file(target)
        if actual_hash != entry["sha256"]:
            mismatched.append(rel)
        else:
            verified += 1

    passed = (not missing) and (not mismatched)
    return {
        "status": "PASS" if passed else "FAIL",
        "verified_files": verified,
        "missing_files": missing,
        "mismatched_files": mismatched,
    }


def detect_defects(video_path: Path, black_min_sec: float = 0.25, freeze_min_sec: float = 1.5, silence_min_sec: float = 2.0) -> dict[str, Any]:
    """Run FFmpeg full decode integrity + blackdetect + freezedetect + silencedetect."""
    ffmpeg, _ = require_ffmpeg()
    has_audio = probe_file(video_path)["audio"] is not None
    cmd = [
        str(ffmpeg), "-hide_banner",
        "-i", str(video_path),
        "-vf", f"blackdetect=d={black_min_sec}:pix_th=0.10,freezedetect=n=-60dB:d={freeze_min_sec}",
    ]
    if has_audio:
        cmd += ["-af", f"silencedetect=n=-50dB:d={silence_min_sec}"]
    cmd += ["-f", "null", "-"]

    res = run_cmd(cmd, check=False)
    stderr = res.stderr

    blacks = [
        {"start_sec": float(s), "end_sec": float(e), "duration_sec": float(d)}
        for s, e, d in re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", stderr)
    ]
    freezes = [
        {"duration_sec": float(d)}
        for d in re.findall(r"freeze_duration:\s*([\d.]+)", stderr)
    ]
    silences = [
        {"end_sec": float(e), "duration_sec": float(d)}
        for e, d in re.findall(r"silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)", stderr)
    ]
    return {
        "decode_exit_code": res.returncode,
        "black_segments": blacks,
        "freeze_segments": freezes,
        "silence_segments": silences,
    }


def audit_export(
    export_path: Path,
    expected_width: int | None = None,
    expected_height: int | None = None,
    expected_fps: float | None = None,
    max_source_width: int | None = None,
    max_source_height: int | None = None,
    target_lufs: float = -14.0,
    immutable_dir: Path | None = None,
    report_json: Path | None = None,
    report_md: Path | None = None,
) -> dict[str, Any]:
    probe = probe_file(export_path)
    defects = detect_defects(export_path)
    loudness = measure_loudness(export_path) if probe["audio"] else None
    immutability = verify_source_manifest(immutable_dir) if immutable_dir else {"status": "NOT_TESTED"}

    blocking_issues: list[str] = []
    notes: list[str] = []

    v = probe["video"]
    if not v:
        blocking_issues.append("No video stream present in export.")
    else:
        if expected_width and v["width"] != expected_width:
            blocking_issues.append(f"Width mismatch: expected {expected_width}, got {v['width']}.")
        if expected_height and v["height"] != expected_height:
            blocking_issues.append(f"Height mismatch: expected {expected_height}, got {v['height']}.")
        if expected_fps and abs((v["avg_frame_rate"] or 0.0) - expected_fps) > 0.15:
            blocking_issues.append(f"FPS mismatch: expected {expected_fps}, got {v['avg_frame_rate']}.")
        if v["is_vfr"]:
            blocking_issues.append(f"Variable frame rate detected in final export ({v['r_frame_rate']} vs {v['avg_frame_rate']}).")
        if max_source_width and max_source_height:
            if max(v["width"], v["height"]) > max(max_source_width, max_source_height) * 1.05:
                blocking_issues.append(
                    f"Unauthorized upscaling detected: export {v['width']}x{v['height']} exceeds source {max_source_width}x{max_source_height}."
                )
        if v["pix_fmt"] != "yuv420p":
            notes.append(f"Non-standard web pix_fmt: {v['pix_fmt']}")
        if v["color_primaries"] != "bt709" or v["color_transfer"] != "bt709":
            notes.append(f"Color tags incomplete: primaries={v['color_primaries']}, transfer={v['color_transfer']}")

    if defects["decode_exit_code"] != 0:
        blocking_issues.append(f"FFmpeg stream decode check failed with exit code {defects['decode_exit_code']}.")
    if defects["black_segments"]:
        blocking_issues.append(f"Detected {len(defects['black_segments'])} black-frame segment(s).")
    if defects["freeze_segments"]:
        notes.append(f"Detected {len(defects['freeze_segments'])} frozen-frame segment(s) >= 1.5s.")

    if loudness and loudness["integrated_lufs"] is not None:
        if abs(loudness["integrated_lufs"] - target_lufs) > 1.5:
            blocking_issues.append(f"Loudness out of bounds: {loudness['integrated_lufs']} LUFS (target {target_lufs} ±1.5 LU).")
        if loudness["true_peak_dbtp"] is not None and loudness["true_peak_dbtp"] > -0.5:
            blocking_issues.append(f"True Peak exceeds limit: {loudness['true_peak_dbtp']} dBTP (limit <= -1.0 dBTP).")

    if immutability["status"] == "FAIL":
        blocking_issues.append(f"Source immutability failed: {immutability}")

    verdict = "FAIL" if blocking_issues else ("PASS_WITH_NOTES" if notes else "PASS")

    report = {
        "audited_at_utc": datetime.now(timezone.utc).isoformat(),
        "export_file": str(export_path.resolve()),
        "verdict": verdict,
        "blocking_issues": blocking_issues,
        "notes": notes,
        "source_immutability": immutability,
        "probe": probe,
        "defects": defects,
        "loudness": loudness,
    }

    if report_json:
        save_json(report_json, report)
    if report_md:
        safe_md = assert_not_immutable_media(report_md)
        safe_md.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            f"# Quality Control Report — `{export_path.name}`",
            "",
            f"- **Verdict:** `{verdict}`",
            f"- **Resolution / FPS:** `{v['width']}x{v['height']} @ {v['avg_frame_rate']} fps` (VFR: `{v['is_vfr']}`)" if v else "- **Video:** MISSING",
            f"- **Color Tags:** `{v['color_primaries']} / {v['color_transfer']} / {v['pix_fmt']}`" if v else "",
            f"- **Loudness:** `{loudness['integrated_lufs']} LUFS / {loudness['true_peak_dbtp']} dBTP`" if loudness else "- **Audio:** None",
            f"- **Source Immutability:** `{immutability['status']}`",
            f"- **Black Segments:** `{len(defects['black_segments'])}` | **Freeze Segments:** `{len(defects['freeze_segments'])}`",
            "",
            "## Blocking Issues",
            *(["- None"] if not blocking_issues else [f"- {b}" for b in blocking_issues]),
            "",
            "## Notes",
            *(["- None"] if not notes else [f"- {n}" for n in notes]),
        ]
        safe_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Video QC validator and source immutability checker.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cm = sub.add_parser("create-manifest")
    p_cm.add_argument("immutable_dir", type=Path)
    p_cm.add_argument("--out", type=Path, default=None)

    p_vm = sub.add_parser("verify-manifest")
    p_vm.add_argument("immutable_dir", type=Path)
    p_vm.add_argument("--manifest", type=Path, default=None)

    p_aud = sub.add_parser("audit")
    p_aud.add_argument("export_video", type=Path)
    p_aud.add_argument("--width", type=int, default=None)
    p_aud.add_argument("--height", type=int, default=None)
    p_aud.add_argument("--fps", type=float, default=None)
    p_aud.add_argument("--max-src-w", type=int, default=None)
    p_aud.add_argument("--max-src-h", type=int, default=None)
    p_aud.add_argument("--target-lufs", type=float, default=-14.0)
    p_aud.add_argument("--immutable-dir", type=Path, default=None)
    p_aud.add_argument("--json", type=Path, default=None)
    p_aud.add_argument("--md", type=Path, default=None)

    args = parser.parse_args()
    if args.cmd == "create-manifest":
        res = create_source_manifest(args.immutable_dir, args.out)
    elif args.cmd == "verify-manifest":
        res = verify_source_manifest(args.immutable_dir, args.manifest)
    else:
        res = audit_export(
            args.export_video, args.width, args.height, args.fps,
            args.max_src_w, args.max_src_h, args.target_lufs,
            args.immutable_dir, args.json, args.md,
        )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
