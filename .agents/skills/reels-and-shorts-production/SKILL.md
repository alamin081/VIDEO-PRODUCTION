---
name: reels-and-shorts-production
description: >-
  Use this skill to produce high-retention 9:16 vertical short-form videos for
  YouTube Shorts, Instagram Reels, and Facebook Reels with 0-2s visual hooks,
  mobile safe zones, kinetic burned-in captions, and platform-safe exports.
---

# Reels and Shorts Production

## Purpose and Responsibilities

`reels-and-shorts-production` adapts Mode A footage or Mode B image productions into thumb-stopping **`9:16` vertical (`1080x1920`, or genuine `2160x3840`)** short-form deliverables tailored simultaneously for **YouTube Shorts**, **Instagram Reels**, and **Facebook Reels**.

Responsibilities:
- Engineer an immediate **`0.0-2.0 s` visual + verbal hook** so silent auto-play scrollers stop instantly.
- Enforce the **Unified Cross-Platform `9:16` Safe Zone** so faces, titles, logos, and burned-in captions are never covered by YouTube Shorts, Instagram Reels, or Facebook Reels UI overlays.
- Maintain tight kinetic pacing (`1.5-3.0 s` visual refreshes), crisp burned-in captions (`subtitle-generation`), punchy `-14 LUFS` mobile-optimized audio, and optional seamless loop endings.
- Produce clean platform-specific exports (zero cross-platform watermarks!) plus `9:16` cover images with centered `1:1` profile-grid safe framing.

## Supported Input Formats

- Native vertical (`9:16`) or genuine 4K landscape (`16:9` with sufficient vertical height `2160 px` for clean `1080x1920` reframe without upscaling) footage in `01_input_immutable/raw_videos/`.
- Mode B high-resolution photographs in `01_input_immutable/images_and_photos/`.
- Scripts, optional voiceover, licensed music, and project template `03_templates/projects/05_reels_and_shorts/`.

## Required Tools

- **Verified Native Antigravity Tools:** `read_file` (vertical framing, safe-zone, and caption legibility audit), `write_file`, `edit_file`, `image-generator` (cover art if needed).
- **Workspace-Local External Tools (Verify Before Use):**
  - Delegated via core/mode skills using verified workspace FFmpeg, Conda `video-production` (`conda activate video-production`: `faster-whisper`, `Pillow`/`opencv-python`), and optional Remotion.

## Step-by-Step Execution Workflow

1. **Duration & Platform Cap Verification**
   - Lock runtime strictly to target platform sweet spots:
     - **High-retention default:** `15-45 s` (punchy, high completion/replay rate)
     - **Hard platform awareness:** YouTube Shorts (`<= 60 s` classic / up to `3 min` square-or-vertical eligible), Instagram Reels (`<= 90 s` recommended for reach), Facebook Reels (`<= 90 s` recommended).
2. **Vertical Resolution & Reframe Integrity Check**
   - Verify source assets support `1080x1920` natively without upscaling:
     - Native `1080x1920` or `2160x3840` vertical source -> full-bleed `9:16` cleanly.
     - Native `3840x2160` (`4K 16:9`) source -> crop `1215x2160` around focal point -> clean downscale to `1080x1920` (zero upscaling!).
     - `1920x1080` (`1080p 16:9`) source -> **do NOT zoom-crop 1.78x to fill 9:16** (violates no-auto-upscaling rule); instead use a sharp split-frame stack, top-footage + bottom-graphics/captions layout, or branded stylized backdrop frame.
3. **Hook, Pacing & Loop Engineering**
   - Frame `0-2 s`: Bold visual motion or curiosity title card inside safe zone + instant opening line (no greetings like "Hey guys welcome back!").
   - Visual refresh every `1.5-3.0 s` (shot cut, focal shift, Mode B parallax/Ken Burns contrast, or crisp graphic callout).
   - Optional seamless loop: end the final sentence so it flows syntactically back into the first spoken line with zero trailing dead air.
4. **Unified `9:16` Safe-Zone & Burned-In Captions (`1080x1920`)**
   - Keep ALL faces, titles, logos, and captions strictly inside the **intersection safe zone** covering YT Shorts + IG Reels + FB Reels:
     - **Top margin:** `>= 220 px` clear
     - **Bottom margin:** `>= 420 px` clear (accounts for IG/FB/YT captions, username, audio pill, and seek bar)
     - **Right margin:** `>= 180 px` clear (like/comment/share/remix vertical action column)
     - **Left margin:** `>= 60 px` clear
   - Burn in bold, rhythmic `2-4 word` mobile captions via `subtitle-generation` (and retain a clean textless-caption master in `07_final_exports/master/`).
5. **Platform Exports, Cover Frame & QC**
   - Export separate clean files (identical high quality or platform-tailored CTAs—never carrying another app's watermark) to:
     - `07_final_exports/youtube_shorts_9x16/`
     - `07_final_exports/instagram_reels_9x16/`
     - `07_final_exports/facebook_reels_9x16/`
   - Create `06_thumbnails/cover_9x16/` (`1080x1920`) with hero subject and title strictly centered inside the middle `1080x1080` (`grid_1x1_crop/`) for clean Instagram profile grids.
   - Pass full `video-quality-control` audit.

## Technical Standards

- **Resolution & Aspect:** `1080x1920` (`9:16`, default); `2160x3840` ONLY if genuine 4K vertical sources & workflow qualify.
- **Frame Rate:** `30 fps` or preserved native `24/60 fps` CFR.
- **Bitrate / Codec:** `H.264 High Level 4.2`, `CRF 18`, maxrate `12-15 Mbps` (`yuv420p`, `bt709`, `faststart`) — avoids aggressive Instagram/Facebook server re-compression mush.
- **Audio:** `-14.0 LUFS` (`±1.0 LU`), `True Peak <= -1.0 dBTP`, `AAC-LC 192-256 kbps`, `48 kHz` stereo, verified mono-compatible for phone speakers.
- **Silent-Scroll Resilience:** First 3 seconds must communicate meaning visually via hook text + clear action even with sound muted.

## Expected Outputs

- `07_final_exports/youtube_shorts_9x16/<project>_shorts_9x16.mp4`
- `07_final_exports/instagram_reels_9x16/<project>_ig_reels_9x16.mp4`
- `07_final_exports/facebook_reels_9x16/<project>_fb_reels_9x16.mp4`
- `07_final_exports/master/<project>_master_clean_9x16.mov` (no burned-in captions)
- `06_thumbnails/cover_9x16/cover.jpg` and `06_thumbnails/grid_1x1_crop/grid_preview.jpg`
- `08_reports/qc_report.md`

## Quality-Control Checklist

- [ ] Visual + verbal hook lands within `0.0-2.0 s` and reads cleanly even on mute.
- [ ] Every title, logo, face, and burned-in caption sits inside the unified `9:16` safe zone (Top `220 px`, Bottom `420 px`, Right `180 px`, Left `60 px`).
- [ ] Zero upscaling occurred when adapting landscape sources to `9:16`.
- [ ] Zero cross-platform watermarks (no TikTok/IG/YT watermarks baked in).
- [ ] Audio is crisp, centered, `-14 LUFS`, and intelligible on small phone speakers.
- [ ] `9:16` cover image crops cleanly to `1:1` center square without cutting off heads or text.

## Error Handling

- **1080p Landscape Source Requested as Full-Bleed Vertical:** Refuse silent `1.78x` upscale; implement a sharp multi-zone vertical layout (e.g., `1080x608` native landscape top/center + branded dark backdrop + bold hook headline above + kinetic captions below).
- **Caption Line Colliding With Right Action Buttons:** Narrow `.ass` right margin (`MarginR >= 180` at `1080x1920`) or center captions cleanly within `760 px` horizontal text box width.

## Integration with Other Skills

- **Upstream / Core:** `script-writing`, `cinematic-storytelling`, `scene-composition`, `visual-storyboarding`.
- **Mode A / Mode B:** Full Mode A (`footage-analysis`..`audio-video-synchronization`) or Mode B (`image-to-video`..`visual-consistency`).
- **Finishing:** `motion-graphics`, `subtitle-generation`, `professional-audio-design`, `professional-color-grading`, `thumbnail-design`, `video-optimization`, `video-quality-control`.

## Practical Examples

### Unified `9:16` Safe-Zone Coordinates (`1080x1920`)
```json
{
  "canvas": { "width": 1080, "height": 1920 },
  "safe_zone_px": { "x_min": 60, "x_max": 900, "y_min": 220, "y_max": 1500 },
  "recommended_zones": {
    "hook_headline_y": [260, 420],
    "subject_focus_y": [420, 1220],
    "burned_in_captions_y": [1260, 1460]
  }
}
```
