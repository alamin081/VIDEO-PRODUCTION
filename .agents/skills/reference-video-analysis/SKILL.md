---
name: reference-video-analysis
description: >-
  Use this skill to verify access to and analyze user-provided reference video
  URLs (YouTube, YouTube Shorts, Instagram Reels, Facebook videos/Reels), local
  reference video files, or extracted screenshots, translating high-level
  creative techniques into an original, approval-gated production blueprint.
---

# Reference Video Analysis

## Purpose and Responsibilities

`reference-video-analysis` inspects user-supplied reference videos (local files, screenshots, or accessible public URLs) and translates their high-level visual, editorial, storytelling, and audio characteristics into an actionable, **original** production blueprint tailored to the user's own script, media assets, and target platform.

Responsibilities:
- Verify actual access to every reference source before making any observation—never pretending to have watched an inaccessible, private, login-walled, deleted, or restricted video.
- Analyze accessible reference media across all **14 creative and technical dimensions** (using verified timestamps wherever reliable inspection permits):
  1. Video structure and storytelling
  2. Opening hook and audience retention techniques
  3. Scene sequence and shot duration
  4. Camera angles and movement
  5. Composition and framing
  6. Transitions and editing rhythm
  7. Motion graphics and text animation
  8. Typography and caption placement
  9. Color palette and grading characteristics
  10. Lighting and visual atmosphere
  11. Background music and sound effects
  12. Voiceover style and pacing
  13. Aspect ratio and platform formatting
  14. Thumbnail and opening-frame design
- Compare extracted creative principles against the user's script and available assets to recommend **Footage-based (Mode A)**, **Image-based (Mode B)**, or **Hybrid** execution.
- Recommend downstream workspace skills and present the complete blueprint for **explicit user approval before any editing begins**.

## Supported Input Formats

- **Reference video URLs (accessibility must be verified first):**
  - YouTube video URLs (`youtube.com/watch`, `youtu.be`)
  - YouTube Shorts URLs (`youtube.com/shorts`)
  - Instagram Reels URLs (`instagram.com/reel`, `instagram.com/reels`)
  - Facebook video URLs (`facebook.com/watch`, `fb.watch`, video post URLs)
  - Facebook Reels URLs (`facebook.com/reel`)
- **Local reference video files:** `.mp4`, `.mov`, `.mkv`, `.webm`, `.mxf`, `.avi` placed in `01_input_immutable/reference_media/` or `00_input/reference_media/`.
- **Visual fallbacks when a URL is restricted:** User-supplied screenshots (`.png`, `.jpg`, `.webp`), contact sheets, or short local reference clips.
- **User production inputs for comparison:** Scripts (`01_input_immutable/scripts/`), raw footage (`01_input_immutable/raw_videos/`), still images (`01_input_immutable/images_and_photos/`), and brand assets (`02_shared_assets/brand_assets/`).

## Required Tools

Verify tool availability and actual source accessibility before claiming inspection or downstream rendering capabilities.

- **Verified Native Antigravity Tools:**
  - `read_file` — **Primary local inspection engine**: natively reads `.mp4` and `.webm` videos (sampled visual frames at configurable FPS + audio track + timestamped speech transcript) and `.png`/`.jpg`/`.webp` screenshots/thumbnails.
  - `browser` subagent / `search_web` — Used **strictly for verifying public web URL accessibility and inspecting publicly viewable page metadata/visible frames** (never bypassing logins, paywalls, geo-blocks, CAPTCHAs, or platform download restrictions).
  - `write_file`, `edit_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffprobe.exe` & `ffmpeg.exe` — Optional for local reference files: extracts exact technical telemetry (resolution, aspect ratio, CFR/FPS), quantitative shot-cut timestamps (`select='gt(scene,0.35)'`), loudness profile (`ebur128`), or transcodes `.mov`/`.mkv` reference copies into a working `.mp4` preview for `read_file` inspection (never altering `01_input_immutable/`).
  - **Explicit Platform & Tool Limitations:**
    - Public URLs on Instagram Reels, Facebook Video/Reels, and some YouTube videos frequently require login, block automated playback, or expose only static metadata/thumbnails without full playable frames or audio.
    - **Do not** download restricted videos, scrape behind auth walls, or circumvent platform restrictions.
    - If direct full-video inspection is unavailable, accurately report the exact access state (`metadata_only` or `inaccessible`) and request a local video file, representative screenshots, or short reference clips from the user.
    - Never claim AI animation, voiceover, or video rendering capability without verifying the downstream tool in the workspace.

## Step-by-Step Execution Workflow

1. **Receive the Reference Link or File**
   - Record the supplied URL(s) or local file path(s), target platform, and the user's creative goal.
   - If a local file is supplied inside `00_input/reference_media/`, preserve it untouched (copy to project `01_input_immutable/reference_media/` without modifying originals).
2. **Verify Reference Accessibility**
   - **Local `.mp4`/`.webm` file:** Verify file exists and is readable via `read_file` (or convert `.mov`/`.mkv` copy into `03_working/analysis/` only if verified workspace FFmpeg is available).
   - **URL:** Check public accessibility honestly via available web/browser inspection without bypassing auth/restrictions. Classify status strictly as:
     - `FULL_LOCAL_ACCESS` (frames + audio + transcript + exact timestamps)
     - `PARTIAL_PUBLIC_ACCESS` (e.g., public thumbnail/title/description/visible frames only—explicitly state what could *not* be heard or seen)
     - `INACCESSIBLE` (private, login-gated, deleted, geo-blocked, or anti-bot gated -> **STOP analysis of unseen content** and ask user for a local file, clip, or screenshots).
3. **Inspect Available Video Content and Metadata**
   - For accessible local videos, inspect with `read_file` (using `frames` + `transcript` for initial pass, then higher-FPS `frames` + `audio` on key hooks/transitions) and optional `ffprobe` for exact dimensions, FPS, and duration.
   - For screenshots/key frames, inspect every supplied image via `read_file` at high resolution.
4. **Analyze Scene by Scene**
   - Audit all 14 dimensions strictly from verified observed evidence (marking unobserved dimensions as `Not verifiable from available reference access`).
5. **Produce a Timestamped Reference Breakdown**
   - Document scene boundaries (`MM:SS.s - MM:SS.s`), shot durations, camera angles/movement, framing, transitions, motion graphics, caption placement, color/lighting cues, and audio/VO shifts wherever timestamps are reliably observable.
6. **Identify Reusable High-Level Creative Techniques**
   - Distill abstract craft principles (e.g., *"0-2 s macro texture hook -> rhythmic 2.2 s cut cadence -> warm highlight / cool shadow contrast -> center-safe 3-word kinetic captions"*) while **explicitly excluding** copyrighted music, brand logos, proprietary graphics, or distinctive verbatim staging.
7. **Compare Against User's Script and Available Media**
   - Inspect the user's script (`01_input_immutable/scripts/`), raw footage (`raw_videos/`), and still images (`images_and_photos/`).
   - Map where the user's real assets support the reference's energy and identify gaps (missing shots, resolution limits, aspect-ratio mismatches, audio needs).
8. **Recommend Production Mode**
   - Recommend and justify the best mode for the user's actual assets:
     - **Footage-based (Mode A):** When primary narrative coverage exists as usable video clips.
     - **Image-based (Mode B):** When visual assets are still photographs/product stills requiring sequencing, Ken Burns, 2.5D parallax, or verified AI animation.
     - **Hybrid:** When raw footage is combined with animated stills, motion-graphics explainers, or verified AI inserts.
9. **Create Storyboard and Editing Blueprint**
   - Draft an **original** scene-by-scene production blueprint translating the extracted techniques onto the user's story without copying the reference.
10. **Recommend Downstream Craft & Platform Skills**
    - Specify concrete recommendations for transitions, motion graphics, color, audio, subtitles, pacing, and platform formatting, naming the exact workspace skills to invoke next rather than duplicating their execution steps.
11. **Identify Required Tools and Verify Availability**
    - Check every required downstream tool (`08_tools/ffmpeg/`, Conda `video-production`, Remotion, `faster-whisper`, TTS/I2V APIs, native `image-generator`) and report exact `AVAILABLE` vs. `MISSING / UNCONFIGURED` status honestly.
12. **Present the Production Plan for User Approval**
    - Save both human-readable and machine-readable blueprints (`03_working/analysis/reference_analysis_blueprint.md` and `reference_style_blueprint.json`) and present the concise executive plan to the user.
13. **Approval Gate (Hard Stop)**
    - **Do NOT begin editing, cutting, generating media, or rendering** until the user explicitly approves the blueprint (or requests adjustments). Never publish videos automatically.

## Technical Standards

- **Zero Hallucinated Viewing:** Every visual, timing, color, or audio claim must trace directly to inspected frames, audio, transcript, or verified metadata. Unseen aspects must be explicitly labeled `Not inspected (access limited)`.
- **Timestamp Reliability:** Report timestamps only when verified from a playable video stream (`read_file` video frames/transcript or `ffprobe`/scene detection); omit fabricated timestamps when analyzing static screenshots.
- **Originality & Copyright Hygiene:**
  - Never instruct downstream skills to copy copyrighted music, clone trademarked logos/templates, reuse reference footage, or replicate distinctive copyrighted choreography/dialogue.
  - Convert observations into original structural patterns (cut rhythm, shot-scale progression, lighting contrast ratio, safe-zone discipline, audio-ducking dynamics).
- **Quality Policy Compliance:** Ensure recommended resolution/FPS honors workspace rules (4K only when genuine user assets and workflow support it; otherwise 1080p; zero automatic upscaling; preserve source FPS; support `16:9`, `9:16`, `1:1`, `4:5`; preserve all original assets in `01_input_immutable/`).
- **Platform Restriction Compliance:** Never download restricted URLs, bypass login walls, circumvent DRM/anti-bot gates, or auto-publish content.

## Expected Outputs

Write outputs into the active project's `03_working/analysis/` directory (never overwriting `01_input_immutable/`):

1. `03_working/analysis/reference_analysis_blueprint.md` containing **all 13 required sections**:
   - **Reference Overview** (source type, platform, duration/aspect if verified, user goal)
   - **Access and Inspection Status** (`FULL_LOCAL_ACCESS` / `PARTIAL_PUBLIC_ACCESS` / `INACCESSIBLE`, exact tools used, verified gaps)
   - **Scene-by-Scene Breakdown** (table of scenes/shots observed)
   - **Timestamped Editing Observations** (reliable `MM:SS.s` markers for hooks, cuts, pattern interrupts, payoffs)
   - **Visual Style Guide** (camera angles/movement, framing, lighting, atmosphere, thumbnail/opening-frame design)
   - **Color and Typography Guide** (observed palette mood, contrast profile, font personality, caption placement & safe zones)
   - **Transition and Motion Guide** (cut types, transition frequency, motion graphics & text animation rhythm)
   - **Audio and Sound-Design Guide** (music energy/tempo feel, SFX spotting density, VO delivery & WPM pacing—original licensed equivalents only)
   - **Storytelling and Pacing Guide** (hook mechanics, narrative arc, average shot length, retention beats)
   - **Platform and Aspect-Ratio Recommendations** (`16:9`, `9:16`, `1:1`, `4:5` mapping & safe-zone compliance)
   - **Recommended Production Workflow** (Mode A / Mode B / Hybrid selection + ordered workspace skill chain)
   - **Tool Availability and Limitations** (verified available vs. missing/unconfigured workspace tools)
   - **Final Editing Blueprint** (original scene-by-scene plan ready for user approval before editing starts)
2. `03_working/analysis/reference_style_blueprint.json` (structured pacing, ASL, aspect, color-mood, and skill-routing data consumed by downstream skills).

## Quality-Control Checklist

Before presenting the blueprint for approval, verify every item:

- [ ] Reference access status (`FULL_LOCAL_ACCESS`, `PARTIAL_PUBLIC_ACCESS`, or `INACCESSIBLE`) is reported with 100% honesty.
- [ ] Every observation comes strictly from actually inspected frames, audio, transcript, or verified metadata (zero guessed scenes).
- [ ] All reported timestamps are verified and reliable (or explicitly omitted for static screenshots).
- [ ] Recommendations match the user's target platform, aspect ratio(s), and safe zones.
- [ ] The editing blueprint is concrete, asset-grounded, and directly actionable by downstream skills.
- [ ] Every required downstream tool (FFmpeg, Python libs, Remotion, TTS, AI I2V) is verified or explicitly marked unavailable/unconfigured.
- [ ] The production plan is clearly original—extracting high-level creative craft without copying copyrighted music, logos, footage, or distinctive creative elements.
- [ ] User's original assets remain completely untouched, and execution pauses cleanly awaiting user approval.

## Error Handling

- **URL Is Private, Login-Gated, Deleted, Geo-Blocked, or Anti-Bot Protected:** Immediately stop attempting to view or bypass it. Report the exact access block transparently and ask the user to supply a local `.mp4`/`.webm` file in `01_input_immutable/reference_media/`, short reference clips, or key screenshots.
- **Local Reference File Format Not Directly Supported by `read_file` (e.g., `.mov` or `.mkv`):** If verified workspace `08_tools/ffmpeg/bin/ffmpeg.exe` is available, transcode a temporary inspection copy into `03_working/analysis/ref_preview.mp4` (never touching the original); if FFmpeg is not yet installed, report the format limitation and ask for an `.mp4`/`.webm` copy or screenshots.
- **Reference Style Exceeds User's Current Media or Tool Capabilities (e.g., High-Budget VFX or Cloud AI I2V Not Configured):** Flag the gap clearly under *Tool Availability and Limitations* and propose a high-craft feasible alternative (e.g., `image-parallax-effects`, `ken-burns-effects`, or `motion-graphics`) so expectations remain realistic.
- **User Requests Direct Cloning of a Copyrighted Reference:** Refuse verbatim copying of protected music, logos, footage, or distinctive staging; redirect to extracting abstract editorial pacing, framing geometry, and original brand-aligned execution.

## Integration with Other Skills

`reference-video-analysis` diagnoses creative principles and builds the approval-gated blueprint; it **delegates execution** to specialist skills rather than duplicating their responsibilities:

- **Narrative, Visual Planning & Framing:**
  - `cinematic-storytelling` — Adapts extracted narrative arcs and retention mechanics into an original story treatment.
  - `visual-storyboarding` — Expands the approved editing blueprint into shot-level `storyboard.json` and `shot_list.csv`.
  - `scene-composition` — Translates framing and safe-zone insights into exact focal-point crops (`16:9`, `9:16`, `1:1`, `4:5`).
- **Mode A (Footage-Based Execution):**
  - `footage-analysis` — Audits user's raw video files (`ffprobe`, VFR/FPS, 4K eligibility).
  - `shot-selection` — Selects user takes and B-roll matching the blueprint's shot scales and energy.
  - `video-editing` — Executes rough-to-fine editorial assembly aligned to the blueprint's rhythm.
- **Mode B (Image-Based & Hybrid Execution):**
  - `image-to-video` — Orchestrates Mode B image headroom checks and per-shot motion routing.
  - `cinematic-image-sequencing` — Orders user photos to match the blueprint's scale progression and beat cadence.
  - `ai-image-animation` — Handles verified AI I2V shots only when a configured provider is confirmed (otherwise falls back cleanly).
- **Craft & Finishing:**
  - `motion-graphics` — Builds original brand-aligned titles, lower thirds, and animated callouts inspired by the blueprint's typography rhythm.
  - `professional-color-grading` — Translates high-level lighting/color mood into Rec.709 primary balance and brand-safe LUTs.
  - `professional-audio-design` — Realizes the target music mood, SFX density, ducking, and LUFS loudness using licensed studio assets.
- **Platform Packaging:**
  - `youtube-production` — Long-form `16:9` retention, chapters, metadata, and packaging.
  - `reels-and-shorts-production` — `9:16` vertical hooks, cross-platform safe zones, and kinetic captions.
  - `facebook-video-production` — Sound-off-first `4:5`/`1:1`/`16:9`/`9:16` Facebook optimization.
  - `promotional-video-production` — Commercial/product conversion frameworks, brand fidelity, and multi-aspect ad variants.

## Practical Examples

### Structured Blueprint Output Snippet (`03_working/analysis/reference_style_blueprint.json`)
```json
{
  "reference_source": "01_input_immutable/reference_media/ref_product_reel.mp4",
  "access_status": "FULL_LOCAL_ACCESS",
  "verified_specs": { "aspect": "9:16", "duration_sec": 28.4, "avg_shot_length_sec": 2.1 },
  "timestamped_observations": [
    { "range": "00:00.0-00:02.2", "technique": "Cold macro motion hook + 3-word center-top headline; zero logo slate" },
    { "range": "00:02.2-00:11.5", "technique": "Rapid WS->CU alternating cadence (1.8-2.4 s) locked to percussion hits" },
    { "range": "00:24.5-00:28.4", "technique": "Clean high-contrast CTA card inside unified vertical safe zone" }
  ],
  "recommended_mode": "mode_b_image",
  "recommended_skills": [
    "reels-and-shorts-production",
    "cinematic-storytelling",
    "image-to-video",
    "cinematic-image-sequencing",
    "motion-graphics",
    "professional-color-grading",
    "professional-audio-design"
  ],
  "tool_status": {
    "native_read_file_and_image_gen": "AVAILABLE",
    "workspace_ffmpeg": "MISSING_NOT_INSTALLED",
    "workspace_remotion": "MISSING_NOT_INSTALLED",
    "ai_i2v_provider": "UNCONFIGURED"
  },
  "approval_status": "AWAITING_USER_APPROVAL"
}
```
