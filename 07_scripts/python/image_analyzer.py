"""Image dimension, EXIF orientation, sharpness, exposure, and 4K/1080p crop headroom analyzer."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageOps

from common import save_json, sha256_file

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}


def analyze_image(image_path: Path, ken_burns_zoom: float = 1.12) -> dict[str, Any]:
    with Image.open(image_path) as im:
        exif_transposed = ImageOps.exif_transpose(im)
        color_mode = exif_transposed.mode
        icc_present = "icc_profile" in exif_transposed.info
        rgb = exif_transposed.convert("RGB")
        w, h = rgb.size
        arr = np.array(rgb)

    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    sharpness_laplacian = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    mean_luma = float(gray.mean())
    contrast_std = float(gray.std())

    # Estimate simple visual-salience focal centroid using gradient energy
    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    total_mag = float(mag.sum())
    if total_mag > 1e-6:
        ys, xs = np.indices(gray.shape)
        focal_x = round(float((xs * mag).sum() / total_mag) / max(w, 1), 3)
        focal_y = round(float((ys * mag).sum() / total_mag) / max(h, 1), 3)
    else:
        focal_x, focal_y = 0.5, 0.5

    def headroom(target_w: int, target_h: int) -> dict[str, Any]:
        # Maximum crop factor without exceeding 1.0x native pixel scaling
        scale_w = w / target_w
        scale_h = h / target_h
        max_zoom = round(min(scale_w, scale_h), 3)
        return {
            "max_zoom_no_upscale": max_zoom,
            "eligible_static": max_zoom >= 0.95,
            "eligible_with_ken_burns": max_zoom >= ken_burns_zoom,
        }

    headrooms = {
        "1080p_16x9": headroom(1920, 1080),
        "1080p_9x16": headroom(1080, 1920),
        "1080p_1x1": headroom(1080, 1080),
        "1080p_4x5": headroom(1080, 1350),
        "4k_16x9": headroom(3840, 2160),
        "4k_9x16": headroom(2160, 3840),
    }

    orientation = "landscape" if w > h else ("portrait" if h > w else "square")
    quality_flags: list[str] = []
    if sharpness_laplacian < 35.0:
        quality_flags.append("low_sharpness_possible_blur")
    if mean_luma < 35.0:
        quality_flags.append("underexposed_dark")
    elif mean_luma > 225.0:
        quality_flags.append("overexposed_bright")
    if color_mode == "CMYK":
        quality_flags.append("cmyk_requires_srgb_conversion")

    return {
        "file": str(image_path.resolve()),
        "name": image_path.name,
        "sha256": sha256_file(image_path),
        "width": w,
        "height": h,
        "aspect_ratio": round(w / max(h, 1), 4),
        "orientation": orientation,
        "color_mode": color_mode,
        "has_icc_profile": icc_present,
        "sharpness_score": round(sharpness_laplacian, 2),
        "mean_luma": round(mean_luma, 2),
        "contrast_std": round(contrast_std, 2),
        "estimated_focal_point_norm": {"x": focal_x, "y": focal_y},
        "headroom": headrooms,
        "quality_flags": quality_flags,
    }


def analyze_directory(folder: Path, ken_burns_zoom: float = 1.12) -> dict[str, Any]:
    images = sorted(
        p for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    )
    items = [analyze_image(p, ken_burns_zoom=ken_burns_zoom) for p in images]
    eligible_4k_16x9 = bool(items) and all(i["headroom"]["4k_16x9"]["eligible_with_ken_burns"] for i in items)
    return {
        "scanned_folder": str(folder.resolve()),
        "total_images": len(items),
        "ken_burns_zoom_reference": ken_burns_zoom,
        "eligible_for_4k_16x9_with_motion": eligible_4k_16x9,
        "recommended_master_tier": "4K" if eligible_4k_16x9 else "1080p",
        "items": items,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze image dimensions, sharpness, focal point, and 4K headroom.")
    parser.add_argument("target", type=Path, help="Image file or folder")
    parser.add_argument("--zoom", type=float, default=1.12, help="Planned Ken Burns zoom headroom factor")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON report path")
    args = parser.parse_args()

    result = analyze_directory(args.target, args.zoom) if args.target.is_dir() else analyze_image(args.target, args.zoom)
    if args.out:
        save_json(args.out, result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
