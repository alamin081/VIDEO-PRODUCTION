"""Local video scene-change detector using OpenCV HSV histogram + pixel difference."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from common import save_json


def detect_scenes(
    video_path: Path,
    threshold: float = 0.42,
    min_scene_len_sec: float = 0.75,
    sample_stride: int = 2,
) -> dict[str, Any]:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video for scene detection: {video_path}")

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = round(total_frames / fps, 3) if fps > 0 else 0.0

    cuts: list[dict[str, Any]] = []
    prev_hist = None
    prev_small = None
    last_cut_sec = -min_scene_len_sec
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx % sample_stride != 0:
            frame_idx += 1
            continue

        small = cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA)
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
        cv2.normalize(hist, hist)

        if prev_hist is not None and prev_small is not None:
            hist_diff = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA))
            luma_diff = float(np.abs(small.astype(np.float32) - prev_small.astype(np.float32)).mean() / 255.0)
            score = round(0.7 * hist_diff + 0.3 * luma_diff, 4)
            ts = round(frame_idx / fps, 3)
            if score >= threshold and (ts - last_cut_sec) >= min_scene_len_sec:
                cuts.append({"frame": frame_idx, "time_sec": ts, "score": score})
                last_cut_sec = ts

        prev_hist = hist
        prev_small = small
        frame_idx += 1

    cap.release()

    # Build scene spans
    boundaries = [0.0] + [c["time_sec"] for c in cuts] + [duration_sec]
    scenes = []
    for idx in range(len(boundaries) - 1):
        start = round(boundaries[idx], 3)
        end = round(boundaries[idx + 1], 3)
        if end > start:
            scenes.append({
                "scene_index": idx + 1,
                "start_sec": start,
                "end_sec": end,
                "duration_sec": round(end - start, 3),
            })

    return {
        "file": str(video_path.resolve()),
        "fps": round(fps, 3),
        "total_frames": total_frames,
        "duration_sec": duration_sec,
        "threshold": threshold,
        "cut_count": len(cuts),
        "cuts": cuts,
        "scenes": scenes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect video scene changes using OpenCV.")
    parser.add_argument("video", type=Path, help="Input video file")
    parser.add_argument("--threshold", type=float, default=0.42, help="Cut sensitivity threshold (0.25-0.65)")
    parser.add_argument("--min-len", type=float, default=0.75, help="Minimum seconds between cuts")
    parser.add_argument("--stride", type=int, default=2, help="Frame sampling stride")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args()

    result = detect_scenes(args.video, args.threshold, args.min_len, args.stride)
    if args.out:
        save_json(args.out, result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
