---
name: image-to-video
description: >-
  Use this skill to orchestrate Mode B image-based video production from raw
  photographs and scripts—auditing image resolution/crop headroom, routing
  shots to Ken Burns, 2.5D parallax, or verified AI animation, and converging
  onto the canonical video timeline.
---

# Image to Video

## Purpose and Responsibilities

`image-to-video` is the master Mode B orchestration skill that converts a collection of still images, a script, and optional voiceover/music/reference media into a cohesive, broadcast-quality video timeline (`03_working/timelines/timeline.json`) that never looks like a flat slideshow.

Responsibilities:
- Audit every supplied still image in `01_input_immutable/images_and_photos/` for pixel resolution, aspect ratio, orientation, sharpness, crop headroom (4K vs. 1080p eligibility), and focal subjects.
- Decide the optimal motion strategy per shot—routing each image to `ken-burns-effects`, `image-parallax-effects`, or `ai-image-animation` (strictly only when a verified AI I2V tool/API is configured).
- Coordinate `cinematic-image-sequencing`, `visual-consistency`, `ai-voiceover` (or supplied VO), `motion-graphics`, and shared finishing stages so Mode B outputs match Mode A production polish.
- Enforce the no-auto-upscaling rule: 4K output is allowed ONLY when images have genuine pixel headroom after pan/zoom cropping and all active clips are native 4K.

## Supported Input Formats

- Still images: `.jpg`, `.jpeg`, `.png`, `.webp`, `.tif`, `.tiff`, `.bmp` in `01_input_immutable/images_and_photos/`.
- Scripts (`01_input_immutable/scripts/`), optional voiceovers (`01_input_immutable/voiceovers/`), optional music (`01_input_immutable/music/`), optional reference video (`01_input_immutable/reference_media/`), and brand assets (`02_shared_assets/brand_assets/`).

## Required Tools

Verify tool availability before attempting any synthesis or rendering. Never claim video rendering or AI animation without a verified tool.

- **Verified Native Antigravity Tools:**
  - `read_file` (high-resolution visual audit of every input image and rendered preview clip).
  - `write_file`, `edit_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - Conda `video-production` Python (`conda activate video-production`: `Pillow`, `opencv-python`, `numpy`) for EXIF orientation normalization, sharpness/blur scoring, and 4K/1080p crop-headroom math.
  - `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` for rendering synthesized motion clips and assembling `timeline.json`.
  - Optional verified AI I2V adapter (`07_scripts/python/` + valid provider API key in workspace `.env`) — strictly optional; never assumed present.
  - **If FFmpeg is missing:** Complete the full image audit (`image_catalog.json`), scene-to-image mapping (`scene_image_map.json`), and motion plan (`motion_plan.json`), then report `BLOCKED: workspace FFmpeg required for clip rendering`.

## Step-by-Step Execution Workflow

1. **Immutable Ingest & Image Catalog (`image_catalog.json`)**
   - Hash all source photos in `01_input_immutable/images_and_photos/` (never overwrite originals).
   - Inspect each image via `read_file` (visual content, subject, lighting, mood, focal point) and Python/Pillow (exact `width x height`, EXIF orientation, color space, sharpness).
   - Calculate **4K eligibility with motion headroom**: for a `1.15x` Ken Burns zoom at `16:9` 4K (`3840x2160`), an image needs `>= 4416x2484`; if images fall below 4K headroom (or if any non-4K AI I2V clip is used), lock project master to **1080p** (`1920x1080`, `1080x1920`, `1080x1080`, or `1080x1350`).
2. **Audio-First Timing Lock**
   - Lock narration timing first—either from supplied `01_input_immutable/voiceovers/` or generated via verified `ai-voiceover`—so every image clip duration matches real spoken rhythm rather than arbitrary guesses.
3. **Scene-to-Image Matching & Sequencing**
   - Delegate to `cinematic-image-sequencing` to pair images with script beats, enforce visual variety, and detect uncovered scenes.
4. **Per-Shot Motion Strategy Routing**
   - Assign each shot an intentional, verified motion method in `02_storyboard/motion_plan.json`:
     - **`ken_burns`**: reliable default for crisp editorial/cinematic photography (`ken-burns-effects`).
     - **`parallax_25d`**: hero portraits, products, landscapes with clear foreground/background separation (`image-parallax-effects`, requires verified depth/layer tooling).
     - **`ai_i2v`**: hero moments needing organic subtle movement (water, clouds, subtle camera dolly) **ONLY** if a verified I2V provider/API is configured (`ai-image-animation`); otherwise route cleanly to `parallax_25d` or `ken_burns`.
     - **`motion_graphic_card`**: typography/product-spec beats or missing visual coverage (`motion-graphics`).
5. **Clip Synthesis, Consistency & Timeline Convergence**
   - Render each shot as a clean CFR intermediate clip into `03_working/motion_clips/` at the locked master resolution and FPS (`24 fps` cinematic or `30 fps` standard/social).
   - Run `visual-consistency` across the sequence, assemble `03_working/timelines/timeline.json`, and hand off to the shared downstream pipeline (`motion-graphics`, `professional-audio-design`, `professional-color-grading`, `subtitle-generation`, `video-optimization`, `video-quality-control`).

## Technical Standards

- **Orientation Hygiene:** Always honor EXIF rotation before reading pixel dimensions or rendering motion.
- **No-Auto-Upscaling:** Never scale any still image above `1.05x` native pixel density (including peak zoom factor).
- **Consistent Frame Rate:** Lock all synthesized clips to a single exact CFR (`24`, `30`, or `60 fps`).
- **Color Space Normalization:** Convert all `CMYK` / `Display P3` / `AdobeRGB` stills cleanly to `sRGB` -> `Rec.709` before encoding so colors never shift dull or neon.
- **Zero Slideshow Monotony:** Alternate motion types, camera directions, shot durations (`2.0-5.5 s`), and cut rhythms aligned to music beats and voiceover clauses.

## Expected Outputs

- `03_working/analysis/image_catalog.json` (dimensions, EXIF, focal points, 4K headroom flags, visual descriptions).
- `03_working/analysis/scene_image_map.json` (mapping of script beats to source images).
- `02_storyboard/motion_plan.json` (per-shot motion method, parameters, and verified tool assignments).
- `03_working/motion_clips/SH###.mov` (synthesized CFR clips when renderer is verified).
- `03_working/timelines/timeline.json` (converged canonical timeline).

## Quality-Control Checklist

- [ ] Every original image in `01_input_immutable/images_and_photos/` is untouched and hashed.
- [ ] Master resolution reflects true source pixel headroom (zero unauthorized upscaling).
- [ ] EXIF rotation and non-sRGB color profiles are properly normalized.
- [ ] Motion methods only reference verified available tools/APIs.
- [ ] Every synthesized clip matches exact target CFR and aspect ratio with zero jitter or black borders.
- [ ] Preview cut reviewed via `read_file` to verify cinematic flow and pacing.

## Error Handling

- **Mixed Portrait & Landscape Source Images:** Never stretch or aggressively crop portraits into `16:9` (or vice versa); use multi-image triptychs, split cards, or blurred branded-canvas framing via `scene-composition`.
- **Image Too Small for Requested Zoom:** Reduce peak zoom factor (`1.0x-1.03x`), use subtle ambient overlay/graphic motion, or downgrade project master to 1080p.
- **Requested AI I2V Unavailable (No API Key / Tool):** Report transparently that AI I2V is unconfigured and automatically route affected shots to `image-parallax-effects` or `ken-burns-effects` upon approval.

## Integration with Other Skills

- **Upstream:** `script-writing`, `cinematic-storytelling`, `visual-storyboarding`.
- **Direct Mode B Specialists:** `cinematic-image-sequencing`, `ken-burns-effects`, `image-parallax-effects`, `ai-image-animation`, `ai-voiceover`, `visual-consistency`.
- **Shared Downstream:** `video-editing`, `motion-graphics`, `professional-audio-design`, `professional-color-grading`, `subtitle-generation`, `thumbnail-design`, `video-optimization`, `video-quality-control`.

## Practical Examples

### Image Headroom Audit Entry (`03_working/analysis/image_catalog.json`)
```json
{
  "image_id": "IMG004",
  "path": "01_input_immutable/images_and_photos/roastery_wide.jpg",
  "width": 5472,
  "height": 3648,
  "aspect": "3:2",
  "color_profile": "sRGB",
  "focal_point_norm": { "x": 0.48, "y": 0.45 },
  "max_zoom_1080p_16x9": 2.85,
  "max_zoom_4k_16x9": 1.42,
  "eligible_4k_with_motion": true,
  "recommended_motion": "ken_burns_slow_push_in"
}
```
