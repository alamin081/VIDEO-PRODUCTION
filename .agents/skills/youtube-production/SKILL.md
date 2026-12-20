---
name: youtube-production
description: >-
  Use this skill to architect, pace, package, and deliver YouTube long-form
  (16:9) videos—covering educational, technical tutorial, documentary, and
  storytelling formats with retention engineering, chapters, captions,
  thumbnails, and YouTube upload metadata.
---

# YouTube Production

## Purpose and Responsibilities

`youtube-production` specializes the studio pipeline for **YouTube long-form (`16:9`)** content across storytelling, educational videos, technical tutorials, reviews, and brand documentaries—aligning Mode A or Mode B workflows to YouTube's viewer retention curve, packaging (title + thumbnail), chapter indexing, and technical upload standards.

Responsibilities:
- Engineer the critical `0-30 s` intro: instant promise confirmation (matching thumbnail/title), zero slow logo slates, clear stakes, and fast transition into value.
- Structure chapters (`00:00` mandatory start) and mid-video pattern interrupts every `45-90 s` (B-roll shifts, motion-graphics diagrams, zoom punch-ins where resolution permits, chapter bumpers) to sustain AVD (Average View Duration).
- Deliver complete YouTube upload packages: `16:9` master MP4 (`4K` only if genuine, otherwise `1080p`), `.srt` closed captions, `1280x720`/`1920x1080` `< 2 MB` thumbnails (with A/B variants), end-screen clearance (`last 15-20 s`), and SEO-ready metadata (`title`, `description`, `chapters`, `tags`).

## Supported Input Formats

- Mode A raw videos / screen recordings / talking-head footage (`01_input_immutable/raw_videos/`, `screen_recordings/`).
- Mode B image collections + scripts (`01_input_immutable/images_and_photos/`, `scripts/`).
- Brand kits (`02_shared_assets/brand_assets/`) and project template `03_templates/projects/04_youtube_long_form/`.

## Required Tools

- **Verified Native Antigravity Tools:** `read_file`, `write_file`, `edit_file`, `search_web`, `image-generator` (via `thumbnail-design`).
- **Workspace-Local External Tools (Verify Before Use):**
  - Delegated through core rendering skills (`video-editing`, `motion-graphics`, `professional-audio-design`, `subtitle-generation`, `video-optimization`, `video-quality-control`) using verified workspace FFmpeg, Conda `video-production` (`conda activate video-production`), and Remotion.

## Step-by-Step Execution Workflow

1. **Packaging-First Alignment (Before Cutting)**
   - Lock the video's **Title + Thumbnail Premise** jointly with `script-writing` and `thumbnail-design` so the first `10 seconds` of the video immediately validate why the viewer clicked.
2. **Retention-Engineered Structure**
   - `0:00 - 0:15`: Hook + payoff preview + immediate context (never waste 10 seconds on a generic animated logo intro).
   - `Body Chapters`: Organize into `3-7` clear chapters with visual signposts (`motion-graphics` chapter titles) and deliberate visual resets every `45-90 s`.
   - `Final 15-20 s`: Native end-screen layout leaving clean space for YouTube's clickable **Next Video** card + **Subscribe** button without burying key content or subtitles.
3. **Production Mode Execution**
   - **Mode A:** Execute `footage-analysis` -> `shot-selection` -> `timeline-editing` -> `audio-video-synchronization`. For technical tutorials, keep UI text razor-sharp (record/edit native `1080p` or `4K` without blurry scaling; add subtle `motion-graphics` callout highlights).
   - **Mode B:** Execute `image-to-video` -> `cinematic-image-sequencing` -> `ken-burns-effects` / `image-parallax-effects` / verified `ai-image-animation` + `ai-voiceover` -> `visual-consistency`.
4. **Audio, Subtitles & Packaging**
   - Master audio to `-14.0 LUFS` (`True Peak <= -1.0 dBTP`) via `professional-audio-design`.
   - Export clean `.srt` closed captions via `subtitle-generation` (preferred over burned-in captions on YouTube long-form for accessibility and multi-language translation).
   - Produce `2-3` A/B testable thumbnails via `thumbnail-design` into `06_thumbnails/ab_variants/` and `final_16x9/`.
   - Generate `07_final_exports/chapters_and_metadata/youtube_metadata.md` (3 title options, description with exact chapter timecodes synced to the locked export, pinned comment prompt, and clean tags).
5. **YouTube Export & QC Gate**
   - Encode via `video-optimization` (`16:9`, `1080p` or genuine `4K`, preserved CFR, `H.264 High`, `CRF 17`, `bt709`, `AAC 320 kbps 48 kHz`, `faststart`) into `07_final_exports/youtube_16x9/`.
   - Pass full `video-quality-control` audit before sign-off.

## Technical Standards

- **Aspect Ratio & Resolution:** `16:9` — `1920x1080` default; `3840x2160` strictly when genuine 4K assets & workflow qualify (zero automatic upscaling).
- **Frame Rate:** Preserve native source CFR (`24`, `25`, `30`, `50`, or `60 fps`; `60 fps` recommended for high-motion UI/screen tutorials when captured natively at 60 fps).
- **Audio:** `-14.0 LUFS` (`±1.0 LU`), `True Peak <= -1.0 dBTP`, `AAC-LC 320 kbps`, `48 kHz` stereo.
- **Captions:** Uploadable UTF-8 `.srt` sidecar (clean video master without permanent burned-in captions unless specifically requested for a visual quote).
- **Thumbnails:** `1280x720` or `1920x1080`, `16:9`, `< 2 MB`, bottom-right duration badge zone clear.
- **Chapters:** Must start at `00:00`, minimum 3 chapters, each `>= 10 s` long, verified against exact exported video timestamps.

## Expected Outputs

- `07_final_exports/youtube_16x9/<project>_yt_16x9_<res>_<fps>fps.mp4`
- `05_subtitles/<project>.srt` (YouTube CC upload file)
- `06_thumbnails/final_16x9/` + `ab_variants/` (`< 2 MB` each)
- `07_final_exports/chapters_and_metadata/youtube_metadata.md`
- `08_reports/qc_report.md`

## Quality-Control Checklist

- [ ] First 15 seconds immediately confirm the title/thumbnail promise with zero slow intro fluff.
- [ ] Chapter timestamps in `youtube_metadata.md` match actual visual chapter transitions in the final MP4 within `±1 s`.
- [ ] End-screen area (`final 15-20 s`) accommodates YouTube's video/subscribe overlays cleanly.
- [ ] Exported MP4 passes `16:9`, `bt709`, CFR, `-14 LUFS`, `faststart`, and no-auto-upscale checks.
- [ ] `.srt` captions are proofread and timed accurately.
- [ ] Thumbnails pass mobile-scale legibility test and stay `< 2 MB`.

## Error Handling

- **Screen Recording Captured at Non-16:9 Ratio (e.g., 16:10 laptop):** Do not stretch horizontally; place inside a clean `16:9` branded canvas frame or crop non-essential OS taskbars cleanly without upscaling.
- **Intro Exceeds 25 Seconds Before Core Value Starts:** Restructure opening edit in `video-editing` by lifting the strongest mid-video visual proof into a `3-5 s` cold open.

## Integration with Other Skills

- **Upstream / Core Orchestration:** `script-writing`, `cinematic-storytelling`, `visual-storyboarding`, `scene-composition`.
- **Mode A / Mode B Engines:** Full Mode A (`footage-analysis`..`audio-video-synchronization`) or Mode B (`image-to-video`..`visual-consistency`).
- **Finishing:** `motion-graphics`, `professional-color-grading`, `professional-audio-design`, `subtitle-generation`, `thumbnail-design`, `video-optimization`, `video-quality-control`.

## Practical Examples

### YouTube Chapter & Metadata Block (`youtube_metadata.md`)
```markdown
## Title Candidates
1. How to Build an Automated Video Pipeline From Scratch
2. Stop Editing Manually: A Complete Local Video Production Workflow

## Chapters (Verified Against Final Export)
00:00 Why Most Video Workflows Break at Scale
00:42 Folder Architecture & Source Immutability
03:18 Footage Mode vs. Image-to-Video Mode
06:05 Automated Loudness, Captions & Quality Control
08:40 Final Export Checklist & Next Steps
```
