"""Unified CLI health check and launcher for the isolated VIDEO PRODUCTION studio engine."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from common import FFMPEG_EXE, FFPROBE_EXE, WORKSPACE_ROOT, is_nvenc_available, run_cmd


def doctor() -> dict:
    report = {
        "workspace_root": str(WORKSPACE_ROOT),
        "python_env_name": os.environ.get("CONDA_DEFAULT_ENV") or Path(sys.prefix).name,
        "python_prefix": sys.prefix,
        "python_exe": sys.executable,
        "python_version": sys.version.split()[0],
        "ffmpeg_exists": FFMPEG_EXE.is_file(),
        "ffprobe_exists": FFPROBE_EXE.is_file(),
        "ffmpeg_version": None,
        "nvenc_verified": False,
        "packages": {},
        "uninstalled_optional_capabilities": [
            "faster-whisper (requires separate approval for model download/storage)",
            "offline/online TTS (requires separate approval)",
            "Remotion (deferred per Phase 11)",
            "Blender (deferred per Phase 11)",
            "MCP server (deferred per Phase 11)",
            "Paid AI video/voice APIs (prohibited by cost policy)",
        ],
    }
    if report["ffmpeg_exists"]:
        report["ffmpeg_version"] = run_cmd([str(FFMPEG_EXE), "-version"]).stdout.splitlines()[0]
        report["nvenc_verified"] = is_nvenc_available(force_recheck=True)

    for pkg in ("PIL", "numpy", "cv2", "scipy", "moviepy"):
        try:
            mod = __import__(pkg)
            report["packages"][pkg] = getattr(mod, "__version__", "installed")
        except Exception as exc:
            report["packages"][pkg] = f"MISSING ({exc})"
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="VIDEO PRODUCTION local studio diagnostics.")
    parser.add_argument("command", choices=["doctor"], default="doctor", nargs="?")
    args = parser.parse_args()
    if args.command == "doctor":
        print(json.dumps(doctor(), indent=2))


if __name__ == "__main__":
    main()
