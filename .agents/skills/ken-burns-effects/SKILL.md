---
name: ken-burns-effects
description: >-
  Use this skill to design and render ultra-smooth, jitter-free cinematic Ken
  Burns pan-and-zoom motion clips from still photographs with sub-pixel
  supersampling, easing curves, focal-point tracking, and zero upscaling.
---

# Ken Burns Effects

## Purpose and Responsibilities

`ken-burns-effects` turns still photographs into smooth, cinema-grade animated shots using carefully controlled zoom, pan, and eased camera trajectories—eliminating the classic "shaky/stepped pixel jitter" caused by naive FFmpeg `zoompan` defaults.

Responsibilities:
- Compute mathematically smooth start/end framing rectangles anchored to each photo's focal point (`focal_point_norm`) and target aspect ratio (`16:9`, `9:16`, `1:1`, `4:5`).
- Enforce strict crop-headroom limits so peak zoom never upscales a photograph beyond native pixel resolution (`<= 1.05x`).
- Render sub-pixel-smooth eased motion (cosine / S-curve easing rather than abrupt linear snaps) using supersampled scaling or precision OpenCV/Pillow bicubic/Lanczos resampling.

## Supported Input Formats

- High-resolution still photographs (`.jpg`, `.png`, `.webp`, `.tif`) from `01_input_immutable/images_and_photos/`.
- Shot specifications from `02_storyboard/motion_plan.json` or `03_working/analysis/scene_image_map.json`.

## Required Tools

Verify tool availability before executing renders.

- **Verified Native Antigravity Tools:** `read_file` (visual smoothness and framing check on rendered clips), `write_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` (supersampled `scale` + `zoompan` or frame-piped encode).
  - Recommended for zero-jitter sub-pixel smoothness: Conda `video-production` Python (`conda activate video-production`: `opencv-python` / `Pillow` + `numpy`) generating smooth float-interpolated Lanczos/cubic frames piped directly into workspace FFmpeg.
  - **If FFmpeg is missing:** Emit exact framing trajectories and render commands into `motion_plan.json`, report `BLOCKED: workspace FFmpeg required`, and do not claim rendered clips.

## Step-by-Step Execution Workflow

1. **Resolution & Crop-Headroom Verification**
   - Read source image exact dimensions `(src_w, src_h)` after EXIF normalization.
   - Calculate maximum legal zoom factor without upscaling:
     - `max_zoom = min(src_w / target_w, src_h / target_h)` (for aspect-matched crop).
     - Cap requested peak zoom at `min(desired_zoom, max_zoom * 1.05)`. Never violate the no-auto-upscaling policy.
2. **Motion Recipe Selection (Matched to Narrative Beat)**
   - **Slow Intimate Push-In:** `1.00 -> 1.10` over `3.5-5.0 s` toward subject eyes/product hero (tension, emotion, focus).
   - **Scale Reveal Pull-Out:** `1.12 -> 1.00` over `3.5-5.0 s` from detail to full scene (context reveal, resolution).
   - **Editorial Horizontal/Vertical Drift:** Constant `1.08x` crop gliding `4-8%` across width/height along leading lines (landscapes, architectural shots, product arrays).
   - **Subtle Breathing Drift:** Micro `1.00 -> 1.04` for documentary restraint or clean typography backgrounds.
3. **Sub-Pixel Anti-Jitter Pipeline**
   - **Why naive FFmpeg `zoompan` jitters:** Integer-pixel rounding at `1920x1080` causes visible 1-pixel stepping on slow pans.
   - **Studio Fix:** Either (A) pre-scale/oversample to `2x-4x` working width (if using pure FFmpeg `zoompan`) then downsample with `lanczos`, OR (B) compute exact floating-point affine crop windows per frame in Python (`cv2.warpAffine` with `INTER_LANCZOS4` / `INTER_CUBIC` and smoothstep easing `t_ease = 0.5 - 0.5 * cos(pi * t)`) and pipe raw frames to FFmpeg at exact CFR.
4. **Render Intermediate Clip**
   - Encode to high-quality working intermediate (`03_working/motion_clips/SH###.mov`, `libx264 -crf 14 -pix_fmt yuv420p` or `ProRes 422 HQ`, exact target CFR, `bt709` color tags).
5. **Visual Smoothness Audit**
   - Inspect start, mid, and end frames (and playback smoothness) via `read_file` to confirm zero pixel wobble, no cropped heads/edges, and smooth easing.

## Technical Standards

- **Zoom Velocity Bounds:** Keep zoom rate subtle and cinematic: `1.5% to 3.5% per second` (total `1.05x-1.15x` over `3-5 s`). Faster zooms only for punchy ad/Reel accents (`<= 1.22x`).
- **Easing Curve:** Use cosine/smoothstep easing on isolated hero shots; use gentle linear/slight-ease velocity when cutting directly into another moving shot so momentum stays continuous across the cut.
- **No Border Leaks:** Clamp every interpolated crop rectangle strictly within `[0, src_w]` and `[0, src_h]` so zero black 1-pixel edges ever appear.
- **Exact Frame Count:** Output exact integer frame count `round(duration_sec * fps)` with explicit CFR metadata.

## Expected Outputs

- `03_working/motion_clips/SH###.mov` (jitter-free CFR motion clip).
- Updated trajectory coordinates and verified peak zoom metrics in `02_storyboard/motion_plan.json`.

## Quality-Control Checklist

- [ ] Peak zoom factor obeys `<= 1.05x` native pixel limit (zero unauthorized upscaling).
- [ ] Motion is buttery smooth with zero 1-pixel stepping or horizontal edge shimmer.
- [ ] Subject focal point remains cleanly framed inside platform safe zones from frame 1 to final frame.
- [ ] Zero black border leaks on any frame.
- [ ] Clip duration and CFR match `timeline.json` exactly.

## Error Handling

- **Source Image Resolution Equals Target Resolution Exactly (`max_zoom == 1.0`):** Do not force a `1.12x` zoom that upscales the image; use a clean static/subtle-vignette or `motion-graphics` layer transition, or downgrade target resolution to `1080p` if currently attempting `4K`.
- **Visible Stepping in Pure FFmpeg `zoompan`:** Switch to Python float-precision `cv2.warpAffine` piped to FFmpeg, which completely eliminates integer coordinate snapping.

## Integration with Other Skills

- **Upstream:** `image-to-video`, `cinematic-image-sequencing`, `scene-composition`, `visual-storyboarding`.
- **Peer Alternatives:** `image-parallax-effects`, `ai-image-animation`.
- **Downstream:** `visual-consistency`, `video-editing`, `professional-color-grading`, `video-quality-control`.

## Practical Examples

### Supersampled Jitter-Free FFmpeg Ken Burns Push-In (`1920x1080`, `30 fps`, `4.0 s`)
```powershell
# Supersamples at 3840px width during zoompan, then downsamples cleanly with Lanczos to 1920x1080
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -loop 1 -i "01_input_immutable\images_and_photos\hero.jpg" -vf "scale=3840:-1:flags=lanczos,zoompan=z='1+0.10*(on/120)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=120:s=1920x1080:fps=30,format=yuv420p" -t 4.0 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -crf 14 -preset slow "03_working\motion_clips\SH001.mov"
```
