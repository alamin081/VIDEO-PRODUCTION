---
name: facebook-video-production
description: >-
  Use this skill to produce and optimize Facebook Feed videos (4:5, 1:1, 16:9)
  and Facebook Reels (9:16) engineered for silent mobile auto-play, rapid 3-second
  thumb-stop hooks, high-contrast captions, and native Watch/Feed specs.
---

# Facebook Video Production

## Purpose and Responsibilities

`facebook-video-production` adapts Mode A footage or Mode B image productions to Facebook's distinct viewing behavior—where a large share of feed impressions begin **muted on mobile auto-play** and where **`4:5` vertical feed (`1080x1350`)** and **`1:1` square (`1080x1080`)** command significantly more mobile screen real estate than `16:9` while **Facebook Watch / Desktop** favors `16:9` and **Facebook Reels** requires `9:16`.

Responsibilities:
- Design a **sound-off-first opening (`0-3 s`)** combining immediate visual motion, a bold headline banner/callout, and legible captions so muted feed viewers hook immediately.
- Produce properly reframed aspect-ratio variants (`4:5`, `1:1`, `16:9`, and `9:16` Reels) without unauthorized upscaling or blind center-cropping.
- Optimize encoding specifically to survive Facebook's aggressive server-side transcoding without macroblocking or audio pumping.
- Deliver both burned-in mobile captions (for feed variants) and clean `.srt` sidecars (for Facebook native captions / Watch).

## Supported Input Formats

- Mode A footage (`01_input_immutable/raw_videos/`) or Mode B still photography (`01_input_immutable/images_and_photos/`).
- Scripts, voiceover, music, brand assets, and reference videos.

## Required Tools

- **Verified Native Antigravity Tools:** `read_file`, `write_file`, `edit_file`, `image-generator` (cover thumbnails if needed).
- **Workspace-Local External Tools (Verify Before Use):**
  - Delegated through core/mode skills using verified workspace FFmpeg, Conda `video-production` (`conda activate video-production`), and optional Remotion.

## Step-by-Step Execution Workflow

1. **Placement & Aspect-Ratio Selection**
   - Confirm exact Facebook placements required:
     - **Mobile Feed Priority:** `4:5` (`1080x1350`) — highest mobile feed vertical footprint without Reels crop.
     - **Cross-Feed / Carousel Standard:** `1:1` (`1080x1080`).
     - **Facebook Watch / Long-Form (>3 min):** `16:9` (`1920x1080` or genuine `4K` if eligible).
     - **Facebook Reels:** `9:16` (`1080x1920`, delegate safe-zone rules to `reels-and-shorts-production`).
2. **Sound-Off Auto-Play Engineering (`0-3 s`)**
   - Place the strongest visual payoff or visual question on frame 1 (zero fade-in from black on feed placements—fade-ins lose silent scrollers immediately).
   - Add a crisp top or bottom visual hook graphic (`<= 6 words`) and readable burned-in captions on `4:5`/`1:1` feed cuts so the full story makes sense muted.
3. **Production Mode Execution & Multi-Aspect Reframe**
   - Execute Mode A (`footage-analysis` -> `shot-selection` -> `timeline-editing`) or Mode B (`image-to-video` -> `cinematic-image-sequencing` -> `ken-burns-effects` / `image-parallax-effects` / verified `ai-image-animation`).
   - Use `scene-composition` focal points to generate clean `4:5`, `1:1`, and `16:9` frames without upscaling above `1.05x`.
4. **Compression-Resilient Finishing**
   - Keep dark shadows clean (avoid heavy noisy grain or confetti/strobe flashes that trigger Facebook H.264 macroblocking).
   - Master audio to `-14.0 LUFS`, `True Peak <= -1.0 dBTP`, `AAC-LC 192-256 kbps`, `48 kHz` stereo.
   - Generate clean `.srt` sidecar (`subtitle-generation`) + custom cover thumbnail matching each aspect ratio (`thumbnail-design`).
5. **Export, Metadata & QC Gate**
   - Export to `07_final_exports/` (`4x5`, `1x1`, `16x9`, `facebook_reels_9x16`) via `video-optimization` with `H.264 High`, `yuv420p`, `bt709`, `2-second GOP`, and `faststart`.
   - Write Facebook post copy (`hook first 2 lines before "See more"`, clear CTA, hashtags) into `07_final_exports/facebook_copy.md`.
   - Verify every derivative with `video-quality-control`.

## Technical Standards

- **Supported Aspects & Resolutions:**
  - `4:5` Feed: `1080x1350`
  - `1:1` Square: `1080x1080`
  - `16:9` Watch/Feed: `1920x1080` (4K `3840x2160` only if genuine source/workflow supports it)
  - `9:16` Reels: `1080x1920`
- **Frame Rate:** `30 fps` standard (or preserved native `24/25/30 fps`; avoid `60 fps` on standard feed videos unless native high-motion requires it, as Facebook heavily bit-starves 60 fps feed uploads).
- **Bitrate / Codec:** `H.264 High`, `CRF 18`, maxrate `10-12 Mbps` (`1080p`), `yuv420p`, `bt709`, `-movflags +faststart`.
- **Safe Margins:** Keep `>= 8%` clean margin on all edges for `4:5` and `1:1`; full unified vertical safe zone for `9:16` Reels.
- **Audio:** `-14.0 LUFS` (`±1.0 LU`), `True Peak <= -1.0 dBTP`, `48 kHz` stereo `AAC-LC`.

## Expected Outputs

- `07_final_exports/` platform files (`facebook_4x5`, `facebook_1x1`, `facebook_16x9`, and/or `facebook_reels_9x16`).
- `05_subtitles/<project>.srt` (Facebook native caption upload file).
- `06_thumbnails/` aspect-matched cover frames.
- `07_final_exports/facebook_copy.md` (feed copy + CTA + thumbnail recommendations).
- `08_reports/qc_report.md`.

## Quality-Control Checklist

- [ ] Video communicates its hook clearly in the first `3 seconds` with audio completely muted (zero black fade-in).
- [ ] Every requested aspect ratio (`4:5`, `1:1`, `16:9`, `9:16`) is intentionally reframed around subject focal points without upscaling.
- [ ] Captions and graphics are large, high-contrast, and comfortably inside feed/Reels safe margins.
- [ ] Exported MP4 uses `H.264 High`, `yuv420p`, `bt709`, `faststart`, and `-14 LUFS` stereo audio.
- [ ] Both clean master and captioned feed variant are preserved.

## Error Handling

- **Dark Noisy Footage Breaking Down Under Facebook Bitrate Limits:** Apply gentle temporal denoise (`hqdn3d` conservative) before encoding and keep bitrate cleanly constrained (`10-12 Mbps`) with 2-second keyframes.
- **Mixed Aspect Deliverables Requested From One 16:9 1080p Source:** Deliver native `16:9` (`1920x1080`) and cleanly composed `1:1` (`1080x1080` exact native height crop—zero upscaling!), and use a branded top/bottom-header layout for `4:5` (`1080x1350`) rather than upscaling vertically.

## Integration with Other Skills

- **Upstream / Core:** `script-writing`, `cinematic-storytelling`, `scene-composition`, `visual-storyboarding`.
- **Sibling Platform Skills:** `reels-and-shorts-production` (for `9:16` Facebook Reels), `promotional-video-production` (for paid Meta/Facebook ad campaigns).
- **Finishing:** `motion-graphics`, `subtitle-generation`, `professional-audio-design`, `professional-color-grading`, `thumbnail-design`, `video-optimization`, `video-quality-control`.

## Practical Examples

### Clean Zero-Upscale `1:1` Square Reframe From `1920x1080` Source (`focal_x = 0.55`)
```powershell
# Crops exact 1080x1080 native pixels (x = clamp(0.55*1920 - 540, 0, 840) = 516) -> zero upscaling!
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "03_working\color\graded_master.mov" -vf "crop=1080:1080:516:0,format=yuv420p" -c:v libx264 -profile:v high -crf 18 -maxrate 10M -bufsize 20M -g 60 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "07_final_exports\1x1\project_fb_1x1_1080p_30fps.mp4"
```
