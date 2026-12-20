---
name: motion-graphics
description: >-
  Use this skill to design, specify, and render broadcast-quality titles, lower
  thirds, intro/outro bumpers, product callouts, animated charts, and UI
  annotations integrated cleanly into Mode A and Mode B timelines.
---

# Motion Graphics

## Purpose and Responsibilities

`motion-graphics` delivers crisp, brand-consistent animated graphic overlays (title cards, lower thirds, chapter bumpers, feature callouts, progress indicators, end cards, and data visualizations) that elevate clarity and production value across all content categories.

Responsibilities:
- Design modular, reusable graphics parameterized by brand tokens (`02_shared_assets/brand_assets/`).
- Render transparent-alpha overlay assets (`ProRes 4444 .mov` or `VP9/WebM alpha` or PNG image sequences) matched to the exact master resolution and frame rate.
- Enforce typography hierarchy, motion easing curves, readable hold durations, and platform safe zones.
- Keep motion graphics cleanly separated from base footage/images so revisions do not require re-editing the core timeline.

## Supported Input Formats

- Brand tokens, logos (`.svg`, `.png`), and licensed fonts (`.ttf`, `.otf`, `.woff2`) from `02_shared_assets/brand_assets/` and `02_shared_assets/fonts/`.
- Graphic cues from `02_storyboard/storyboard.json` and `02_storyboard/script_breakdown.json`.
- Project timeline metadata (`03_working/timelines/timeline.json` — exact FPS, resolution, and aspect ratio).

## Required Tools

Verify tool availability before claiming or attempting a render.

- **Verified Native Antigravity Tools:** `read_file` (visual inspection of rendered stills/overlays), `write_file`, `edit_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - **Primary (Programmatic Motion Graphics):** Workspace-local Remotion (`07_scripts/motion_graphics/node_modules/.bin/remotion`) when installed inside the workspace.
  - **Secondary (Lightweight Overlays / Compositing):** `08_tools/ffmpeg/bin/ffmpeg.exe` (`drawtext`, `overlay`, `fade`) and/or workspace Python (`Pillow` / `cairosvg`) for crisp static/faded PNG title plates and lower thirds.
  - **If neither Remotion nor FFmpeg is installed yet:** Author the complete motion-graphics specification (`graphics_cue_sheet.json`) and Remotion/FFmpeg template source code, explicitly report the missing local renderer, and do not fabricate rendered files.

## Step-by-Step Execution Workflow

1. **Brand & Technical Sync**
   - Load brand colors, fonts, logo paths (`02_shared_assets/brand_assets/`), and project `canvas` (`width`, `height`, `fps`, `aspect`).
   - Verify all referenced font files actually exist in `02_shared_assets/fonts/` or project `brand_overrides/`.
2. **Cue Sheet Specification**
   - Extract every graphic cue from `storyboard.json` into `03_working/motion_graphics/graphics_cue_sheet.json` with exact `in_sec`, `out_sec`, `duration_sec`, `component_type`, `copy`, and `safe_zone`.
3. **Typography & Motion Design**
   - Apply clean easing curves (`cubic-bezier(0.22, 1, 0.36, 1)` ease-out for entrances; `cubic-bezier(0.4, 0, 1, 1)` brisk ease-in for exits; never linear robotic motion).
   - Keep entrance animations `0.25-0.45 s`, exits `0.20-0.35 s`, and readable on-screen hold time `>= 0.35 s per word` (minimum `2.0 s` for lower thirds).
4. **Render Transparent Overlays**
   - Render each graphic cue at exact project resolution and CFR frame rate with premultiplied/straight alpha into `03_working/motion_graphics/renders/`.
   - Export keyframe verification stills (mid-hold frame) so composition and spelling can be audited before compositing.
5. **Composite & Visual QA**
   - Composite onto the timeline at exact frame boundaries (`video-editing` / `timeline-editing`).
   - Inspect rendered stills and preview clip via `read_file` to verify crisp edges, zero aliasing, no text clipping, and full safe-zone clearance.

## Technical Standards

- **Typography Minimums (at 1080p):**
  - Headline / Title Card: `64-110 px` bold/semibold
  - Lower Third Name / Subtitle: `42-56 px` / `28-36 px`
  - Callout / Annotation: `>= 32 px` (never below `26 px` for mobile readability)
  - Scale proportionally (`2x`) when rendering genuine 4K (`3840x2160`) masters.
- **Line & Word Limits:** Max `6-8 words` for titles/callouts; max `2 lines` for lower thirds.
- **Alpha Channel Cleanliness:** Export transparent overlays using `prores_ks -profile:v 4 -pix_fmt yuva444p10le` (`.mov`) or lossless PNG sequence so zero black haloing or compression banding appears around edges.
- **Frame-Rate Lock:** Graphic render FPS must exactly match project timeline FPS.

## Expected Outputs

- `03_working/motion_graphics/graphics_cue_sheet.json` (timed cue manifest).
- `03_working/motion_graphics/renders/GFX###_<name>.mov` (or PNG sequence when renderer is verified).
- `03_working/motion_graphics/previews/GFX###_hold.png` (mid-hold verification stills).

## Quality-Control Checklist

- [ ] Every graphic matches brand palette, approved logos, and licensed workspace fonts.
- [ ] All spelling, numbers, URLs, and product names are double-checked against `script_locked.md`.
- [ ] Minimum readable hold duration (`>= 2.0 s` or `0.35 s/word`) is respected.
- [ ] Zero graphic overlap with subtitles or platform UI safe zones (`16:9`, `9:16`, `1:1`, `4:5`).
- [ ] Alpha transparency composites cleanly with no black fringes or pixelation.
- [ ] Render FPS and resolution match master timeline identically.

## Error Handling

- **Missing Remotion / Node Renderer:** Fall back to FFmpeg + Pillow layered PNG alpha overlays if verified, or stop and report `BLOCKED: motion graphics renderer not installed` while delivering `graphics_cue_sheet.json`.
- **Missing Brand Font:** Do not silently fall back to system Arial/Times; flag the missing font file in `02_shared_assets/fonts/` and request approval of a substitute licensed font.
- **Text Overflow on Narrow 9:16 Aspect:** Auto-wrap cleanly to 2 lines max or shorten display copy in coordination with `script-writing` rather than shrinking font size below mobile-readable limits.

## Integration with Other Skills

- **Upstream:** `visual-storyboarding`, `scene-composition`, `script-writing`.
- **Parallel:** `subtitle-generation` (to guarantee zero spatial overlap between captions and lower thirds), `visual-consistency`.
- **Downstream:** `video-editing`, `timeline-editing`, `video-quality-control`.

## Practical Examples

### Graphics Cue Sheet (`03_working/motion_graphics/graphics_cue_sheet.json`)
```json
{
  "canvas": { "width": 1920, "height": 1080, "fps": 30 },
  "cues": [
    {
      "id": "GFX001",
      "type": "lower_third",
      "in_sec": 4.2,
      "out_sec": 8.7,
      "safe_zone": "16x9_bottom_left",
      "props": {
        "primary_text": "Dr. Nadia Rahman",
        "secondary_text": "Lead Acoustic Engineer",
        "accent_color": "#E63946"
      }
    }
  ]
}
```

### FFmpeg Alpha Overlay Composite Example (When FFmpeg Is Verified)
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "03_working\timelines\base_cut.mov" -i "03_working\motion_graphics\renders\GFX001_lower_third.mov" -filter_complex "[1:v]setpts=PTS+4.2/TB[ov];[0:v][ov]overlay=0:0:eof_action=pass:shortest=0" -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a copy "04_previews\cut_with_gfx.mp4"
```
