---
name: thumbnail-design
description: >-
  Use this skill to conceptualize, design, compose, and export high-CTR
  thumbnails and cover frames (16:9, 9:16 cover, 1:1 grid crop) aligned with
  brand identity, visual storytelling, and mobile readability.
---

# Thumbnail Design

## Purpose and Responsibilities

`thumbnail-design` produces click-worthy, honest, visually striking thumbnails and social cover frames that pass the 1-second mobile glance test and accurately deliver on the video's promise.

Responsibilities:
- Develop 2-3 distinct high-CTR visual concepts tied directly to the video's title and opening hook (avoiding repeating the title verbatim in thumbnail text).
- Source clean hero frames from graded video (Mode A), hero still imagery (Mode B), or bespoke key art generated via Antigravity's native `image-generator` subagent.
- Composite crisp typography, subject separation, and brand cues at exact platform dimensions (`1280x720` or `1920x1080` 16:9; `1080x1920` 9:16 cover with centered `1080x1080` grid safe zone).
- Audit thumbnails at mobile thumbnail scale (~`160 px` wide) for instant legibility and emotional clarity.

## Supported Input Formats

- Graded video stills or hero footage frames (`03_working/color/` or `04_previews/`).
- Hero source photographs (`01_input_immutable/images_and_photos/`).
- Brand tokens, logos, and licensed fonts (`02_shared_assets/brand_assets/`, `02_shared_assets/fonts/`).
- Video title, hook, and target audience (`02_storyboard/script_locked.md`, `02_storyboard/director_treatment.md`).

## Required Tools

- **Verified Native Antigravity Tools:**
  - Built-in `image-generator` subagent (Nano Banana) — natively verified for generating clean background plates, product hero compositions, or concept candidates.
  - `read_file` — high-resolution visual critique and mobile-scale readability inspection.
  - `write_file`, `edit_file`.
- **Workspace-Local External Tools (Verify Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` for extracting crisp uncompressed stills from graded video (`-vframes 1`).
  - Conda `video-production` Python (`conda activate video-production`: `Pillow`) or Remotion (`renderStill`) for pixel-exact typography compositing, logo badges, and safe-zone cropping.

## Step-by-Step Execution Workflow

1. **Title + Thumbnail Synergy Brief**
   - Write `06_thumbnails/thumbnail_brief.md` defining:
     - Exact video title
     - Emotional curiosity trigger (contrast, transformation, shock/proof, clear outcome)
     - 2-3 distinct visual concepts (e.g., Concept A: expressive close-up + 2-word hook; Concept B: before/after split; Concept C: clean product/diagram focal hero)
2. **Hero Visual Extraction or Generation**
   - **Mode A:** Extract the sharpest, most expressive non-motion-blurred frames from graded footage using FFmpeg (`select` / exact timestamp).
   - **Mode B / Custom Art:** Select the highest-resolution hero photograph from `01_input_immutable/images_and_photos/` or invoke native `image-generator` with explicit aspect ratio, lighting direction, and clean negative space for typography.
3. **Composition & Visual Hierarchy**
   - Enforce the **3-Element Rule**: at most 1 hero subject + 1 contextual visual cue + 1 bold short text hook (`0-4 words max`).
   - Separate subject from background via depth-of-field blur, subtle rim light, and color contrast (`complementary warm/cool` or dark backdrop vs. bright subject).
   - Avoid putting critical elements in the bottom-right corner on YouTube (`16:9`) where the duration timestamp badge sits.
4. **Multi-Format Export & Safe-Zone Alignment**
   - **YouTube `16:9`:** `1920x1080` master + `1280x720` `< 2 MB` `.jpg`/`.png` upload deliverable.
   - **Reels / Shorts `9:16` Cover:** `1080x1920` with all essential subject + title text centered inside the middle `1080x1080` square (`y: 420-1500 px`) so Instagram profile grids never slice off heads or letters.
   - **Square `1:1`:** `1080x1080` clean derivative.
5. **Small-Scale Glance Test**
   - Inspect final renders via `read_file` and confirm readability, contrast, color harmony, and zero AI-text spelling artifacts (prefer compositing crisp text via Pillow/Remotion over AI-baked text whenever exact typography matters).

## Technical Standards

- **YouTube Thumbnail Spec:** `1280x720` minimum (`16:9`), `sRGB`, `.jpg` (quality 92) or `.png`, file size strictly `< 2 MB`.
- **Reels / Shorts Cover Spec:** `1080x1920` (`9:16`) with `1080x1080` center-square safe zone for profile grid crops.
- **Text Discipline:** Maximum `4 words` (ideal `2-3 words`), bold sans-serif display font, contrast ratio `>= 7:1` against backdrop, readable at `160 px` preview width.
- **Honesty Standard:** Visual claims must reflect actual video content (high CTR without misleading clickbait that harms audience retention).

## Expected Outputs

- `06_thumbnails/thumbnail_brief.md` (title pairing + 2-3 A/B concepts).
- `06_thumbnails/candidates/` (extracted stills and concept drafts).
- `06_thumbnails/final_16x9.jpg` (`< 2 MB`, `1280x720` or `1920x1080`).
- `06_thumbnails/final_9x16_cover.jpg` and `06_thumbnails/final_1x1_cover.jpg` (when vertical/square deliverables are included).

## Quality-Control Checklist

- [ ] Subject and text are instantly legible at small mobile thumbnail size.
- [ ] Thumbnail text complements—rather than duplicates—the video title (`<= 4 words`).
- [ ] Bottom-right corner of YouTube `16:9` thumbnail is clear of text/logos (duration overlay zone).
- [ ] Vertical `9:16` cover keeps faces and text cleanly inside the center `1080x1080` grid crop.
- [ ] Zero spelling errors, distorted hands/faces, or jagged cutout edges.
- [ ] File size is `< 2 MB` for YouTube upload compliance.

## Error Handling

- **Motion-Blurred Source Frames (Mode A):** Step frame-by-frame around the peak expression to find a sharp still, or generate a matched high-res background plate with `image-generator` while keeping authentic subject framing.
- **Misspelled Text in Generated Concept Art:** Regenerate the art textless (`no text, clean negative space on left`) and composite exact typography cleanly using workspace Python (`Pillow`) or Remotion.
- **File Exceeds 2 MB Limit:** Export high-quality optimized JPEG (`quality=90, optimize=True, subsampling=0`) instead of uncompressed PNG.

## Integration with Other Skills

- **Upstream:** `script-writing`, `cinematic-storytelling`, `professional-color-grading`, `scene-composition`.
- **Downstream:** `youtube-production`, `reels-and-shorts-production`, `facebook-video-production`, `promotional-video-production`, `video-quality-control`.

## Practical Examples

### Extract Clean Uncompressed Still From Graded Master (When FFmpeg Is Verified)
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -ss 00:01:42.200 -i "03_working\color\graded_master.mov" -vframes 1 -q:v 1 "06_thumbnails\candidates\hero_01m42s.png"
```
