---
name: scene-composition
description: >-
  Use this skill to design and audit visual framing, focal hierarchy,
  multi-aspect safe zones, foreground/midground/background depth, and overlay
  placement across 16:9, 9:16, 1:1, and 4:5 frames.
---

# Scene Composition

## Purpose and Responsibilities

`scene-composition` enforces cinema-grade visual layout within every frame—whether framing live footage crops (Mode A), cropping/animating photographs (Mode B), or positioning motion graphics, logos, and captions on top of video.

Responsibilities:
- Establish visual hierarchy (primary subject, secondary context, negative space for typography/UI).
- Compute exact focal-point crop windows and headroom/lead-room rules for `16:9`, `9:16`, `1:1`, and `4:5` aspect ratios.
- Enforce platform UI safe zones (YouTube Shorts, Instagram Reels, Facebook Reels buttons, captions, and progress bars).
- Prevent graphic clutter, edge tension, awkward limb/head crops, and text-over-busy-background illegibility.

## Supported Input Formats

- Still images (`.jpg`, `.png`, `.webp`, `.tiff`) in `01_input_immutable/images_and_photos/`.
- Video frames or preview clips (`.mp4`, `.mov`, `.png`) in `01_input_immutable/raw_videos/` or `04_previews/`.
- Storyboard specs (`02_storyboard/storyboard.json`) and brand tokens (`02_shared_assets/brand_assets/`).

## Required Tools

- **Verified Native Antigravity Tools:** `read_file` (high-resolution visual inspection of images and video frames), `write_file`, `edit_file`.
- **Workspace-Local External Tools (Verify Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` for extracting keyframe inspection stills and applying crop/pad/overlay filters.
  - Workspace Python (`Pillow`, `opencv-python`) for automated crop-box math, safe-zone grid overlays, and contrast verification.

## Step-by-Step Execution Workflow

1. **Subject & Focal-Point Audit**
   - Inspect each key shot/image via `read_file`.
   - Identify the primary focal anchor (eyes on human subjects, product hero face/logo, UI focal area in tutorials) and record normalized coordinates `(x, y)` in `0.0-1.0`.
2. **Framing Geometry & Balance Rules**
   - Apply rule-of-thirds or intentional center symmetry (especially effective in `9:16` vertical and luxury product ads).
   - Preserve proper headroom (`8-15%` above head on MCU/CU) and looking/lead room in the direction of gaze or motion.
   - Never crop across joints (wrists, ankles, chin, forehead mid-line).
3. **Multi-Aspect Reframe Calculation**
   - Compute exact pixel crop rectangles for every requested aspect ratio without exceeding `1.05x` scale:
     - `16:9` (`1920x1080` or genuine `3840x2160`)
     - `9:16` (`1080x1920` or genuine `2160x3840`)
     - `1:1` (`1080x1080`)
     - `4:5` (`1080x1350`)
   - When a wide `16:9` shot cannot cleanly crop to `9:16` without cutting off dual subjects or upscaling, select an alternative layout: split-frame stack, dynamic pan-tracking crop, or clean branded-backdrop letterbox.
4. **Platform Safe-Zone & Negative-Space Allocation**
   - Reserve clear negative space for titles, lower thirds, and captions using platform safe margins:
     - **16:9 Title Safe:** `5%` action safe, `10%` title safe (`>= 192 px` horizontal / `108 px` vertical at 1080p).
     - **9:16 Reels / Shorts Safe Zone (`1080x1920`):** Top `>= 220 px` clear, Bottom `>= 380 px` clear (platform caption + audio bar), Right `>= 160 px` clear (like/comment/share stack), Left `>= 60 px` clear.
     - **4:5 & 1:1 Feed Safe Zone:** `>= 8%` all-around margin.
5. **Contrast & Separation Verification**
   - Ensure any text/graphic overlay sitting over footage or photography achieves `>= 4.5:1` contrast (use subtle gradient scrims `rgba(0,0,0,0.45)`, soft drop shadows, or clean card plates where needed).

## Technical Standards

- **Zero Unintended Upscaling:** Crop rectangle dimensions `(crop_w, crop_h)` must be `>= 95%` of target output pixel dimensions.
- **Line-of-Action & Eye-Line Continuity:** Maintain consistent screen direction and eye-level height across dialogue/interview cuts (`±5%` vertical eye-line variance).
- **Visual Breathing Room:** Avoid placing more than 2 competing visual layers (e.g., subject + 1 clean graphic or caption block) on screen simultaneously.
- **Logo Restraint:** Brand watermarks/bugs stay at `4-6%` frame width inside title-safe corners at `60-80%` opacity unless full-screen end-card.

## Expected Outputs

- Updated `focal_point_norm` and `crop_boxes` per aspect ratio inside `02_storyboard/storyboard.json` or `03_working/analysis/composition_map.json`.
- Optional visual safe-zone verification frames in `04_previews/safe_zone_checks/`.

## Quality-Control Checklist

- [ ] Primary subject eyes/product hero sit cleanly on balanced focal axes without awkward edge crops.
- [ ] No text, logo, lower third, or caption enters blocked platform UI zones (`9:16` bottom `380 px` / right `160 px` / top `220 px`).
- [ ] Every crop rectangle obeys the no-auto-upscale pixel threshold.
- [ ] Text overlays maintain high legibility (`>= 4.5:1` contrast) even on bright/busy frames.
- [ ] Multi-aspect derivatives preserve visual story intent rather than blindly center-cropping.

## Error Handling

- **Dual Subjects Too Wide for 9:16 Crop:** Switch shot to split-screen, alternating speaker punch-in cuts (if resolution permits), or branded blurred-backdrop letterbox.
- **Busy Background Behind Required Text:** Insert a localized feathered gradient scrim (`0% -> 55%` opacity) behind the text zone rather than inflating font stroke.
- **Portrait Image Forced Into 16:9 Timeline:** Use an editorial multi-panel layout (image + subtle motion backdrop or side-by-side typography card) instead of stretching or extreme zoom-cropping.

## Integration with Other Skills

- **Upstream:** `visual-storyboarding`, `footage-analysis`, `image-to-video`.
- **Parallel:** `motion-graphics`, `ken-burns-effects`, `image-parallax-effects`, `visual-consistency`.
- **Downstream:** `subtitle-generation`, `thumbnail-design`, `reels-and-shorts-production`, `video-quality-control`.

## Practical Examples

### Composition Map Entry (`03_working/analysis/composition_map.json`)
```json
{
  "shot_id": "SH004",
  "source_px": [3840, 2160],
  "focal_point_norm": { "x": 0.62, "y": 0.40 },
  "crops": {
    "16:9": { "x": 0, "y": 0, "w": 3840, "h": 2160, "eligible_4k": true },
    "9:16": { "x": 1773, "y": 0, "w": 1215, "h": 2160, "eligible_4k": false, "max_clean_output": "1080x1920" },
    "4:5":  { "x": 1516, "y": 0, "w": 1728, "h": 2160, "eligible_4k": false, "max_clean_output": "1080x1350" }
  }
}
```
