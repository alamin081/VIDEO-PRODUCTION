# VIDEO PRODUCTION — Central Studio Orchestration Rules (`GEMINI.md`)

Central operational directive for **all 13 custom agents** and **29 workspace skills** inside `C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION`. Complements `AGENTS.md` (isolation, zero-cost policy, Google Flow rules, immutability, Conda env).

---

## 1. Workspace Identity & Objectives
- **Root:** `C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION`
- **Mission:** Free, local-first, broadcast-grade AI Video Production Studio operating inside Google Antigravity, producing original content across YouTube long-form, YouTube Shorts, Facebook Feed/Watch/Reels, Instagram Reels, product promos, commercials, cinematic stories, educational videos, technical tutorials, and social marketing.
- **Supported Modes:**
  1. **FOOTAGE MODE (Mode A):** Raw video + script (+ optional reference, VO, images, brand assets).
  2. **IMAGE MODE (Mode B):** Script + pictures (+ optional VO, reference, music, brand assets).
  3. **HYBRID MODE:** Raw video + pictures + script (+ optional Google Flow clips, VO, reference, music, brand assets).

## 2. Isolation & Security Rules
- **Workspace Boundary:** Operate strictly inside `VIDEO PRODUCTION`. Never create, edit, move, or delete files outside this workspace.
- **No Global Changes:** Never alter global Antigravity settings, global skills/agents/MCPs/plugins, global Python, Anaconda base, other Conda environments (e.g., `ai-cctv`), or Windows `PATH`.
- **Source Immutability:** `01_input_immutable/` is read-only. Never edit, overwrite, rename, transcode in place, or delete originals; verify via SHA-256 (`ingest_manifest.json`).
- **Zero Extra Cost:** Never call paid APIs (Runway, Kling, Luma, ElevenLabs, OpenAI, paid Google Cloud/Gemini APIs), purchase credits, upgrade plans, or store paid billing keys in `.env`. If a request requires paid services or extra credits, **stop, explain, and offer a free local alternative**.
- **No Unverified Claims & No Auto-Publish:** Never claim an uninstalled tool ran, never pretend to have viewed inaccessible/login-walled URLs, never fabricate test results (`NOT TESTED` when unexecuted), and never upload/publish videos automatically.
- **Content Integrity:** Never invent product specs, statistics, quotes, or claims; flag gaps as `[VERIFY: ...]`. Never copy copyrighted footage, music, logos, or distinctive staging from reference videos.

## 3. Mandatory Production Workflow
Every project follows this gated sequence unless the user explicitly scopes a smaller task:

`INPUT` → `PROJECT ANALYSIS` → `PRODUCTION MODE SELECTION` → `SCRIPT ANALYSIS` → `STORYBOARD` → **`USER APPROVAL`** → `MEDIA PREPARATION` → `VIDEO CREATION` → `MOTION GRAPHICS` → `COLOR AND AUDIO` → `SUBTITLES` → `PREVIEW` → `QUALITY REVIEW` → **`FINAL APPROVAL`** → `EXPORT`

- **Hard Gate 1 (`USER APPROVAL`):** Do not begin heavy editing, animation, asset generation, or rendering before presenting the production plan, mode, resolution/FPS policy, tool status, and storyboard for explicit approval.
- **Hard Gate 2 (`FINAL APPROVAL`):** Do not treat deliverables as complete until `quality-reviewer` inspects the **actual rendered files** via multimodal `read_file` + technical QC (`qc_validator.py`), reports `PASS` (or accepted `PASS_WITH_NOTES`), and the user approves final delivery.

## 4. Production Mode Selection
| Available Inputs | Selected Mode | Project Folder | Upstream Owner(s) |
| :--- | :--- | :--- | :--- |
| Raw video + script | **FOOTAGE MODE (Mode A)** | `01_projects/mode_a_footage/<slug>/` | `footage-analysis-agent` |
| Pictures/images + script | **IMAGE MODE (Mode B)** | `01_projects/mode_b_image/<slug>/` | `image-composition-agent` + `image-animator-agent` |
| Raw video + pictures + script | **HYBRID MODE** | `01_projects/mode_a_footage/<slug>/` (or `mode_b_image/` if image-led) | `footage-analysis-agent` + `image-composition-agent` |

Both modes converge onto one canonical contract: `03_working/timelines/timeline.json`.

## 5. Agent Responsibilities (`.agents/agents/`)
`video-director` orchestrates via `invoke_subagent` / `send_message`, launching siblings in parallel **only** when inputs are independent. Every handoff passes exact project root, read-only input paths, expected output paths, locked `canvas` policy (`upscaling_allowed: false`), and cost permissions.

| Agent | Role & Key Outputs |
| :--- | :--- |
| `video-director` *(main + sub)* | Triage, mode selection, `production_plan.md`, approval/cost gates, orchestration, final sign-off. |
| `script-writer` | Hooks, spoken scripts, WPM timing, CTAs (`director_treatment.md`, `narrative_arc.json`, `script_locked.md`, `script_vo_clean.txt`, `script_breakdown.json`). |
| `footage-analysis-agent` | Mode A/Hybrid SHA-256 manifest, `ffprobe` telemetry, VFR/4K audit, scene detection, proxies, selects (`ingest_manifest.json`, `footage_index.json`, `selects_list.json`). |
| `image-composition-agent` | Mode B/Hybrid photo audit, 4K headroom, sequencing, focal crops, style bible (`image_catalog.json`, `scene_image_map.json`, `composition_map.json`, `visual_style_bible.json`). |
| `visual-storyboard-agent` | Shot-by-shot `storyboard.json`, `shot_list.csv`, `edit_plan.json`, `motion_plan.json`, optional labeled pre-vis frames. |
| `image-animator-agent` | Mode B/Hybrid Ken Burns, basic 2.5D parallax, Google Flow prompt sheets (`03_working/motion_clips/`, `google_flow_prompts.md`). |
| `voiceover-agent` | Human VO triage, verified TTS only when installed, dual-system A/V sync, proofread `.srt`/`.vtt`/`.ass` (`vo_timing_map.json`, `sync_report.json`, `05_subtitles/`). |
| `video-editor` | Canonical `timeline.json`/`timeline_locked.json`, rough/fine cuts, reframing, color grade, compositing, platform exports (`export_manifest.json`). |
| `motion-designer` | Branded titles, lower thirds, callouts, transitions, CTA end cards (`graphics_cue_sheet.json`, alpha renders, hold stills). |
| `audio-engineer` | VO cleanup, licensed music/SFX, sidechain ducking, stems, EBU R128 mastering (`audio_mix_plan.json`, `master_mix.wav`, `loudness_report.json`). |
| `social-media-adaptation-agent` | Platform editing plans, `16:9`/`9:16`/`1:1`/`4:5` safe zones, sound-off hooks, A/B variants, upload copy (`adaptation_plan.json`, metadata). |
| `thumbnail-designer-agent` | CTR briefs, hero frames / native `image-generator` art, typography compositing (`06_thumbnails/`). |
| `quality-reviewer` *(independent, no `edit_file`)* | Audits actual renders, SHA-256 immutability, no-upscale, LUFS, defects, safe zones, captions, thumbnails (`08_reports/qc_report.md` & `.json`). |

## 6. Skill Selection & Usage (`.agents/skills/`)
Load only relevant skills via progressive disclosure; do not duplicate another skill's job.
- **Core (12):** `video-editing`, `cinematic-storytelling`, `script-writing`, `visual-storyboarding`, `scene-composition`, `motion-graphics`, `professional-color-grading`, `professional-audio-design`, `subtitle-generation`, `video-optimization`, `thumbnail-design`, `video-quality-control`.
- **Mode B / Image (7):** `image-to-video`, `ai-image-animation`, `cinematic-image-sequencing`, `ken-burns-effects`, `image-parallax-effects`, `ai-voiceover`, `visual-consistency`.
- **Mode A / Footage (4):** `footage-analysis`, `shot-selection`, `timeline-editing`, `audio-video-synchronization`.
- **Reference, Platform & Creative Director (6):** `video-production-creative-director`, `reference-video-analysis`, `youtube-production`, `reels-and-shorts-production`, `facebook-video-production`, `promotional-video-production`.

**Mode Routing:**
- *Footage Mode:* `footage-analysis` → `reference-video-analysis` *(if ref)* → `cinematic-storytelling` + `script-writing` → `visual-storyboarding` + `shot-selection` + `scene-composition` → `audio-video-synchronization` → `video-editing` + `timeline-editing` → `motion-graphics` + `visual-consistency` + `professional-color-grading` + `professional-audio-design` + `subtitle-generation` → platform skill + `thumbnail-design` + `video-optimization` → `video-quality-control`.
- *Image Mode:* `image-to-video` → `reference-video-analysis` *(if ref)* → `cinematic-storytelling` + `script-writing` → `ai-voiceover` *(or supplied VO)* → `cinematic-image-sequencing` + `visual-storyboarding` + `scene-composition` → `ken-burns-effects` / `image-parallax-effects` / `ai-image-animation` *(manual Google Flow)* → `visual-consistency` + `video-editing` + `timeline-editing` + `motion-graphics` + `professional-color-grading` + `professional-audio-design` + `subtitle-generation` → platform skill + `thumbnail-design` + `video-optimization` → `video-quality-control`.
- *Hybrid Mode:* Combine upstream Footage + Image analysis/prep, converge onto `timeline.json`, and run the shared finishing, export, and QC pipeline.

## 7. MCP & Tool Policies (Actual Verified State)
- **Active MCP Servers:** **None** (`.agents/plugins/` is empty). Do not assume or register MCP servers without user approval.
- **Native Antigravity Tools (Available):** `read_file` (multimodal `.mp4`/`.webm` frames+audio+transcript, audio, images, docs), `image-generator` subagent (Nano Banana), `browser` subagent, `search_web`, `invoke_subagent`, `send_message`, `run_command`.
- **Verified Local Conda Python:** `conda activate video-production` (`C:\Users\md_alamin\.conda\envs\video-production`, Python `3.13.7`) — **Installed exact versions:** `pillow==11.3.0`, `numpy==2.5.5`, `opencv-python-headless==5.1.0.95`, `scipy==1.18.1`, `moviepy==2.2.1` *(upstream `__version__`: `2.1.2`)*. Do not recreate `.venv`.
- **Verified Local Media Binaries (Independent of Conda & Global `PATH`):** `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` (`9.1-essentials_build-www.gyan.dev`), verified NVIDIA RTX 4050 `h264_nvenc` + CPU `libx264` fallback, `libass`/HarfBuzz (`Nirmala UI` / `Segoe UI`), `ebur128`, `loudnorm`, `blackdetect`, `freezedetect`, `silencedetect`, `xfade`, `lut3d`, `sidechaincompress`.
- **Verified Local Scripts (`07_scripts/python/`):** `common.py`, `media_probe.py`, `image_analyzer.py`, `scene_detector.py`, `video_ops.py`, `image_video_ops.py`, `subtitle_ops.py`, `audio_ops.py`, `export_engine.py`, `qc_validator.py`, `studio.py` (`doctor`), `verify_studio.py`. Config: `07_scripts/configs/studio_config.json`, `03_templates/export_profiles/platform_profiles.json`.
- **NOT Installed / Deferred (Do NOT Claim Available):** `faster-whisper` (requires separate approval for model storage), offline/online TTS (`pyttsx3`/`Kokoro`/`edge-tts`), `Remotion`, `Blender`, `scenedetect` PyPI package (using local OpenCV `scene_detector.py`), `depth-map` ONNX models, paid AI video/voice APIs.

## 8. Input File Management
- Place incoming drops in `00_input/`; copy into the active project's `01_input_immutable/` subfolder without altering originals.
- Generate SHA-256 baseline immediately via `python "07_scripts\python\qc_validator.py" create-manifest "<project>\01_input_immutable"`.
- Verify hashes remain 100% identical before delivery; any mismatch is a hard QC `FAIL`.
- Track third-party music, SFX, stock media, and fonts in `02_shared_assets/` with cleared commercial/monetization rights.

## 9. Script Analysis & Writing
- Analyze user briefs/scripts for audience, hook strength (`0-2 s` Shorts/Reels/Ads, `0-3 s` silent-first FB, `0-15 s` YouTube long-form), pacing (`125-175 WPM`), emotional arc, factual accuracy, and CTA clarity.
- Produce `script_locked.md` (dual-column AV), `script_vo_clean.txt` (unambiguous pronunciation, no markdown), and `script_breakdown.json`.

## 10. Storyboarding & Reference Video Analysis
- When a reference URL/file is given, run `reference-video-analysis` first: classify access honestly as `FULL_LOCAL_ACCESS`, `PARTIAL_PUBLIC_ACCESS`, or `INACCESSIBLE`. Never bypass logins/restrictions; request local `.mp4`/`.webm` clips or screenshots when blocked. Extract abstract techniques only.
- Convert locked scripts + real assets into `02_storyboard/storyboard.json`, `shot_list.csv`, `edit_plan.json` (Mode A/Hybrid), and `motion_plan.json` (Mode B/Hybrid), recording `focal_point_norm`, `safe_zone_profile`, duration, motion, transition, and coverage gaps.

## 11. Footage Analysis (Mode A & Hybrid)
- Run `media_probe.py` on `01_input_immutable/raw_videos/` to extract resolution, CFR/VFR, exact FPS, codec, pixel format, color space/Log/HDR tags, audio sample rate (`48 kHz` target), and `eligible_for_4k`.
- Run `scene_detector.py` (OpenCV) for cut boundaries and inspect content with multimodal `read_file`. Flag VFR, blur, camera bumps, and clipped audio. Create CFR working proxies in `03_working/proxies/` only when needed.

## 12. Image Analysis (Mode B & Hybrid)
- Run `image_analyzer.py` for EXIF-normalized dimensions, sharpness (Laplacian), exposure, color mode, focal centroid, and **4K/1080p Ken Burns headroom**.
- Visually inspect every photo with `read_file` to score quality, detect duplicates/off-theme shots, group style continuity (`visual_style_bible.json`), and map shot-scale alternation (`WS → MS → CU`).

## 13. Image Animation (Mode B & Hybrid)
- Route each still honestly:
  - **Local Ken Burns (`image_video_ops.py ken-burns`):** Sub-pixel cosine-eased pan/zoom strictly bounded by native pixel headroom (`<= 1.05x`).
  - **Basic 2.5D Parallax (`image_video_ops.py parallax-25d`):** Multi-layer RGBA foreground/background or gentle radial focal-depth warp.
  - **Image Sequence (`image_video_ops.py sequence`):** Alternating motion vectors joined with smooth `xfade`.
- **Honesty Mandate:** Never claim local Ken Burns or basic 2.5D parallax equals genuine AI-generated video motion.

## 14. AI-Generated Assets & Google Flow Handoff
- **Still Images / Key Art / Pre-Vis:** Use native Antigravity `image-generator` within included plan limits (label storyboard pre-vis clearly; never distort real product SKUs/labels).
- **AI Video Clips (Google Flow Manual Handoff):** Never use unofficial APIs, browser-automation workarounds, or paid APIs. Generate copy-paste prompts via `image_video_ops.py flow-prompts` → `03_working/ai_i2v_and_depth/google_flow_prompts.md`; user manually generates & downloads via their **Google AI Pro** web interface and places clips in `03_working/ai_i2v_and_depth/flow_clips/<shot_id>.mp4`; continue local finishing via FFmpeg/Python.

## 15. Video Editing
- Assemble non-destructively via `timeline.json` (`V1` primary, `V2` B-roll/inserts, `V3` alpha graphics, `A1` dialogue/VO, `A2` music, `A3` SFX) snapped to exact CFR frames (`1 / fps`).
- Use `video_ops.py` (`trim`, `join`, `aspect`) and `moviepy`/`ffmpeg`. Favor hard cuts (`85%+`), J/L-cuts (`0.3-1.0 s`), and motivated `xfade` transitions. Render rough/fine cut previews to `04_previews/` and inspect with `read_file`.

## 16. Motion Graphics
- Because `Remotion` and `Blender` are **not installed**, build graphics cleanly using **Pillow + FFmpeg alpha plates/overlays** (`drawtext`, `overlay`, `fade`) and verified workspace fonts (`02_shared_assets/fonts/` or system `Segoe UI` / `Nirmala UI`).
- Respect typography minimums (`>= 26 px` mobile at 1080p), `<= 6-8 words` callouts, `>= 2.0 s` hold duration, brand tokens, and exact platform safe zones (zero collision with captions).

## 17. Color Grading
- Normalize Log/HDR/sRGB/CMYK sources onto uniform SDR `Rec.709` before creative grading. Separate primary matching (exposure, contrast, WB, skin tones, product fidelity) from subtle LUT look (`02_shared_assets/brand_assets/luts/`).
- Stamp explicit Rec.709 VUI bitstream metadata (`bt709_args()` in `common.py`: `yuv420p`, `bt709`, limited `tv` range, `h264_metadata` BSF) so players never wash out contrast.

## 18. Audio Engineering
- Convert working audio to `48 kHz / 24-bit` stereo WAV stems (`stem_vo.wav`, `stem_music.wav`, `stem_sfx.wav`). Clean dialogue gently (`highpass=80`, mud cut, presence lift, compression).
- Use `audio_ops.py` for music sidechain ducking (`mix`), two-pass EBU R128 loudness (`normalize`, `measure`), and SciPy FFT dual-system sync (`sync`, target `<= ±15 ms` / hard fail `> ±40 ms`).
- **Targets:** `-14.0 LUFS` (`±1.0 LU`) for YouTube/Shorts/Reels/FB/Ads, `-16.0 LUFS` voice-heavy educational, `-24.0 LUFS` broadcast if requested; `True Peak <= -1.0 dBTP`.

## 19. Voiceover Generation
- Strict priority: **(1)** User-recorded voiceover in `01_input_immutable/voiceovers/`, **(2)** Free offline TTS *(only after user approves installation)*, **(3)** Free online TTS *(only with explicit user approval regarding privacy & availability)*.
- **No paid TTS APIs.** Because no TTS engine is currently installed in Conda `video-production`, request user VO or approval to install an offline engine before claiming TTS generation.

## 20. Subtitle Production (Bangla & English)
- Full **UTF-8 Bangla + English** support via `subtitle_ops.py` (`build` → `.srt`, `.vtt`, safe-zone `.ass`; `burn` → FFmpeg `libass`/HarfBuzz).
- Verified fonts: `Nirmala UI` (Bangla auto-detected) / `Segoe UI` (English) / `kalpurush.ttf` (present on host; verify before referencing).
- **Transcription Limitation:** `faster-whisper` is **not installed**; obtain separate user approval for model download/storage before automated ASR. Otherwise align captions from locked scripts/user timings.
- Keep closed captions `<= 42 chars/line`, `<= 2 lines`, `<= 20 CPS`; burned-in short-form captions `2-4 words` inside unified safe zones. Always retain a clean un-captioned master.

## 21. Thumbnail Creation
- Pair thumbnail concept with title (`<= 4 words`, complementing not duplicating title, `>= 7:1` contrast, 3-element rule). Source sharp graded frames (Mode A), hero stills (Mode B), or native `image-generator` art; composite exact typography with Pillow.
- Specs: YouTube `16:9` (`1280x720` or `1920x1080`, `< 2 MB`, bottom-right timestamp clear); Reels/Shorts `9:16` cover (`1080x1920`, essential content centered inside middle `1080x1080` grid crop); `1:1` (`1080x1080`). Audit at mobile scale via `read_file`.

## 22. Social Media Adaptation
- **YouTube Long-Form (`16:9`):** `0-15 s` payoff hook, chapter timestamps (`00:00` start), visual resets every `45-90 s`, clean `15-20 s` end-screen area, `.srt` sidecars, A/B thumbnails, metadata.
- **Shorts / IG Reels / FB Reels (`9:16`, `1080x1920`):** `0-2 s` hook, `1.5-3.0 s` refreshes, burned-in captions, zero cross-platform watermarks, unified safe zone (`top>=220`, `bottom>=420`, `right>=180`, `left>=60 px`).
- **Facebook Feed (`4:5`, `1:1`, `16:9`):** Sound-off-first `0-3 s` hook (no fade-from-black), bold headline + burned-in captions, `>= 8%` safe margins.
- **Promos / Commercials:** `15/30/60 s` conversion arc, strict brand/product color & label fidelity, modular A/B hooks, commercial-cleared music, CTA held `>= 2.5 s`.

## 23. Platform-Specific Export Standards
Use `export_engine.py` with `03_templates/export_profiles/platform_profiles.json`.
- **Resolution & No-Auto-Upscale:** Default **`1920x1080`** (`1080p`). Export **`3840x2160`** (`4K`) **only** when genuine source assets and framing/crop headroom natively support 4K. Automatic upscaling is hard-blocked in code.
- **Aspect Ratios:** `16:9` (`1920x1080` / genuine `3840x2160`), `9:16` (`1080x1920`), `1:1` (`1080x1080`), `4:5` (`1080x1350`). When landscape `1080p` cannot fill `9:16`/`4:5` without upscaling, use `pad_blur` / split-frame / branded canvas (`video_ops.py --mode auto`).
- **Frame Rate & Codec:** Preserve constant native source CFR (`r_frame_rate == avg_frame_rate`; default `30 fps` Mode B). `H.264 High`, verified `h264_nvenc` with automatic `libx264` CPU fallback, `yuv420p`, `bt709` VUI tags, `2 s` GOP, `AAC-LC 48 kHz` (`192-320 kbps`), `-movflags +faststart`.

## 24. Quality Assurance
Run `qc_validator.py audit` + independent `quality-reviewer` multimodal `read_file` inspection on **every actual rendered file**:
- **Hard-FAIL Triggers:** Any `01_input_immutable/` SHA-256 mismatch; unauthorized upscaling; corrupt decode; unintended black gap (`>= 0.25 s`); audio clipping (`True Peak > -0.5 dBTP`) or loudness outside `±1.5 LU`; lip-sync drift `> ±40 ms`; unlicensed watermark; misspelled titles/captions; safe-zone collision.
- Record `PASS`, `PASS_WITH_NOTES`, or `FAIL` with timecodes in `08_reports/qc_report.md` & `.json` (and index in `06_reports/qc_reports/`). Mark unrun checks `NOT TESTED`. Fix defects upstream—never patch compressed delivery MP4s.

## 25. Approval Procedures
Explicit user sign-off is required before: (1) starting heavy editing/animation/rendering after plan & storyboard, (2) installing new packages, Whisper models, TTS, Remotion, Blender, or MCPs, (3) using free online services involving data privacy/availability trade-offs, (4) spending any Google AI Pro / Google Flow credits or any paid service, (5) deleting project files, and (6) finalizing delivery after QC review.

## 26. File Naming Conventions
- **Projects:** `<YYYYMMDD>_<project_slug>` (lowercase ASCII, underscores, no spaces).
- **Shots & Graphics:** `SH001`, `SH002`… / `GFX001`, `GFX002`… / `S01`, `S02`….
- **Final Exports:** `<YYYYMMDD>_<slug>_<platform>_<aspect>_<res>_<fps>fps_v<N>.mp4` (e.g., `20261220_espresso_yt_16x9_1080p_30fps_v1.mp4`).
- **Versioning:** Increment `_v1`, `_v2`, `_v3`; never overwrite approved masters or `01_input_immutable/`.

## 27. Project Organization
- `00_input/` (staging) · `01_projects/{mode_a_footage,mode_b_image}/` (isolated projects) · `02_shared_assets/` (music, SFX, fonts, brand, licensed stock, motion graphics, AI assets) · `03_templates/` (5 project scaffolds + export profiles) · `04_working/` · `05_final_exports/` · `06_reports/` · `07_scripts/{python,configs,motion_graphics,mcp_servers}/` · `08_tools/{ffmpeg,pip_cache}/` · `09_documentation/sops/` · `10_logs/{pipeline,renders,qc,ai_usage}/`.
- Inside each project: `01_input_immutable/` → `02_storyboard/` → `03_working/{analysis,timelines,proxies|motion_clips,ai_i2v_and_depth|ai_generated,motion_graphics,audio,color}/` → `04_previews/` → `05_subtitles/` → `06_thumbnails/` → `07_final_exports/` → `08_reports/`.

## 28. Final Delivery Checklist
Every completed project delivers the requested combination of:
- [ ] **Final video** (clean un-captioned master archive + primary deliverable)
- [ ] **Platform-specific versions** (`16:9`, `9:16`, `1:1`, `4:5` as requested, zero upscaling)
- [ ] **Subtitles** (UTF-8 `.srt`, `.vtt`, and styled `.ass` for Bangla/English + burned-in social versions)
- [ ] **Thumbnail / Cover art** (`16:9 < 2 MB`, `9:16` with `1:1` safe grid crop, `1:1` as requested)
- [ ] **Editing project files** (`timeline.json`/`timeline_locked.json`, `storyboard.json`, `graphics_cue_sheet.json`, `audio_mix_plan.json`, `color_plan.json`, FFmpeg scripts)
- [ ] **Export manifest** (`07_final_exports/export_manifest.json` with SHA-256 & `ffprobe` telemetry)
- [ ] **Quality-control report** (`08_reports/qc_report.md` & `.json` signed off by `quality-reviewer`)
