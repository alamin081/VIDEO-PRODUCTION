"""Shared workspace paths, tool discovery, immutability guards, and FFmpeg helpers."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import Any

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
FFMPEG_EXE = WORKSPACE_ROOT / "08_tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
FFPROBE_EXE = WORKSPACE_ROOT / "08_tools" / "ffmpeg" / "bin" / "ffprobe.exe"
PROFILES_JSON = WORKSPACE_ROOT / "03_templates" / "export_profiles" / "platform_profiles.json"
CONFIG_JSON = WORKSPACE_ROOT / "07_scripts" / "configs" / "studio_config.json"

_NVENC_AVAILABLE_CACHE: bool | None = None


def ensure_inside_workspace(path: Path) -> Path:
    resolved = path.resolve()
    root_resolved = WORKSPACE_ROOT.resolve()
    try:
        resolved.relative_to(root_resolved)
    except ValueError as exc:
        raise PermissionError(f"Path escapes VIDEO PRODUCTION workspace: {resolved}") from exc
    return resolved


def assert_not_immutable_media(output_path: Path) -> Path:
    """Block any destructive write inside 01_input_immutable/ (except ingest_manifest.json)."""
    resolved = ensure_inside_workspace(output_path)
    parts_lower = [p.lower() for p in resolved.parts]
    if "01_input_immutable" in parts_lower and resolved.name.lower() != "ingest_manifest.json":
        raise PermissionError(f"Refused to write inside immutable source directory: {resolved}")
    return resolved


def require_ffmpeg() -> tuple[Path, Path]:
    if not FFMPEG_EXE.is_file() or not FFPROBE_EXE.is_file():
        raise FileNotFoundError(
            f"Workspace FFmpeg/FFprobe missing. Expected: {FFMPEG_EXE} and {FFPROBE_EXE}"
        )
    return FFMPEG_EXE, FFPROBE_EXE


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=check)


def is_nvenc_available(force_recheck: bool = False) -> bool:
    """Verify real hardware h264_nvenc availability (not just encoder listing)."""
    global _NVENC_AVAILABLE_CACHE
    if _NVENC_AVAILABLE_CACHE is not None and not force_recheck:
        return _NVENC_AVAILABLE_CACHE
    ffmpeg, _ = require_ffmpeg()
    res = subprocess.run(
        [
            str(ffmpeg), "-hide_banner", "-y",
            "-f", "lavfi", "-i", "color=c=black:s=256x256:r=30:d=0.2",
            "-c:v", "h264_nvenc", "-pix_fmt", "yuv420p", "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    _NVENC_AVAILABLE_CACHE = res.returncode == 0
    return _NVENC_AVAILABLE_CACHE


def select_video_encoder(prefer_nvenc: bool = True, crf: int = 18, nvenc_cq: int = 20) -> tuple[str, list[str]]:
    """Return (encoder_name, ffmpeg_encoder_args) using verified NVENC with reliable libx264 CPU fallback."""
    if prefer_nvenc and is_nvenc_available():
        return (
            "h264_nvenc",
            ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", str(nvenc_cq), "-b:v", "0", "-profile:v", "high"],
        )
    return (
        "libx264",
        ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-profile:v", "high"],
    )


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def save_json(path: Path, payload: Any) -> Path:
    safe_path = assert_not_immutable_media(path)
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    with safe_path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
    return safe_path


def parse_fraction(frac: str | None) -> float:
    if not frac or frac in ("0/0", "N/A"):
        return 0.0
    if "/" in frac:
        num, den = frac.split("/", 1)
        d = float(den)
        return float(num) / d if d != 0 else 0.0
    return float(frac)


def ffmpeg_escape_filter_path(path: Path) -> str:
    """Escape a Windows path safely for FFmpeg libass/subtitles filter arguments."""
    p = str(path.resolve()).replace("\\", "/")
    p = p.replace(":", "\\:").replace("'", "\\'")
    return p


def bt709_args(include_h264_vui_bsf: bool = True) -> list[str]:
    args = [
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709",
        "-color_trc", "bt709",
        "-color_primaries", "bt709",
        "-color_range", "tv",
    ]
    if include_h264_vui_bsf:
        args += [
            "-bsf:v",
            "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
        ]
    return args
