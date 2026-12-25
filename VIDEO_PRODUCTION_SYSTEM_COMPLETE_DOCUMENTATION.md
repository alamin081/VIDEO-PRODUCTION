# `VIDEO PRODUCTION` — সম্পূর্ণ AI Video Production System Technical Documentation

> **Audit ও Documentation ধরন:** সম্পূর্ণ Read-only Audit (কোনো Existing File, Skill, Agent, Script বা Configuration পরিবর্তন করা হয়নি; কোনো Package ইনস্টল করা হয়নি; কোনো Production Pipeline চালানো হয়নি।)  
> **Audit তারিখ:** `2026-12-24`  
> **Workspace Root:** `C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION`  
> **উদ্দেশ্য:** Beginner থেকে Advanced Level পর্যন্ত যেকোনো পাঠক যেন এই একটি মাত্র Markdown ফাইল পড়েই পুরো AI Video Production System-এর Architecture, Skills, MCPs, Agents, Tools, Python Engine, Workflows, সীমাবদ্ধতা এবং ভবিষ্যৎ Roadmap স্পষ্টভাবে বুঝতে পারেন।

---

## Executive Summary (সংক্ষিপ্ত সারসংক্ষেপ)

`VIDEO PRODUCTION` হলো Google Antigravity-এর ভেতরে পরিচালিত একটি **strictly isolated, free এবং local-first AI Video Production Studio**। এটি মূলত আপনার বিদ্যমান কম্পিউটার (Windows + NVIDIA GeForce RTX 4050 Laptop GPU 6 GB), পোর্টেবল `FFmpeg 9.1`, ডেডিকেটেড Conda Python `3.13.7` Environment (`video-production`), `29`টি Custom Workspace Skill, `13`টি Custom AI Agent, এবং `18`টি Modular Python Script নিয়ে গঠিত।

এই System-এর **মূল দর্শন** তিনটি:
1. **Zero Extra Cost & Isolation:** কোনো Paid API (`Runway`, `Kling`, `Luma`, `ElevenLabs`, `OpenAI`, paid `Gemini/Google Cloud API`) বা Global Configuration পরিবর্তন ছাড়া সম্পূর্ণ Workspace-ভিত্তিক কাজ করা।
2. **Non-Destructive & Honest Engineering:** মূল ফাইল (`01_input_immutable/`) কখনো পরিবর্তন না করা (SHA-256 checksum দিয়ে সুরক্ষিত), কোনো Automatic Upscaling না করা (`4K` কেবল genuine source থাকলেই), এবং যে tool বা analysis বাস্তবে নেই তা কখনো কাজ করেছে বলে দাবি না করা।
3. **Human-in-the-Loop Bengali Creative Direction:** Antigravity Chat-কে একমাত্র UI রেখে `video-production-creative-director` Skill-এর মাধ্যমে বাংলায় কথোপকথন করে `approve --stage plan` ও `approve --stage final` — এই দুটি hard approval gate পার হয়ে ভিডিও তৈরি করা।

**বাস্তব অডিটে পাওয়া গুরুত্বপূর্ণ আপডেট (Documentation Drift সহ):**
- Workspace-এ এখন একটি বাস্তব **Mode C Hybrid প্রোজেক্ট** চালু ও export হয়েছে: `01_projects/mode_c_hybrid/20261220_pookie_mart_newborn_winter_care/` (`95`টি ফাইল; ৪টি ম্যানুয়ালি এক্সপোর্ট করা `1080×1920` Google Flow ক্লিপ, `SH001_opening.jpg` zero-upscale canvas, `Pookie Mart BD` গোলাকার লোগো end card, এবং বাংলা voiceover যুক্ত চূড়ান্ত ভিডিও)।
- **`edge-tts 7.4.2` বর্তমানে Conda `video-production` environment-এ ইনস্টল আছে** এবং `bn-BD-NabanitaNeural` কণ্ঠ দিয়ে বাস্তব বাংলা voiceover তৈরি করেছে (`06_working/generate_vo_segments.py`), যদিও `AGENTS.md`, `GEMINI.md`, `studio.py` এবং `requirements.txt`-এ এখনো লেখা আছে TTS ইনস্টল করা নেই — এটি একটি গুরুত্বপূর্ণ Documentation Drift।
- Workspace-এ `.git/` repository সক্রিয় আছে (latest commit: `10c9b5f push remote`), কিন্তু পুরোনো `.venv/` এবং কোনো `.env` ফাইল নেই।

---

## PART 1: Complete Project Architecture (সম্পূর্ণ প্রোজেক্ট আর্কিটেকচার)

### 1.1 Project Root Directory ও শীর্ষস্তরের পরিসংখ্যান
- **Root Path:** `C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION`
- **মোট ডিরেক্টরি (`.git`, cache ও `08_tools` সহ):** `957`
- **মোট ফাইল (`.git`, cache ও `08_tools` সহ):** `1,245`
- **Git Repository:** সক্রিয় (`.git/` বিদ্যমান, `HEAD`: `10c9b5f push remote`)
- **Secret / API Key ফাইল (`.env`):** অনুপস্থিত (`ENV_FILE: False`)
- **পুরোনো `.venv/`:** অপসারিত (`OLD_VENV: False`)

### 1.2 সম্পূর্ণ Folder Structure ও প্রতিটি অংশের কাজ

```text
VIDEO PRODUCTION/
├── AGENTS.md                        # (5,485 B) মূল Workspace Rules: Isolation, Zero-cost, Google Flow handoff, Conda, Bengali policy
├── GEMINI.md                        # (23,002 B) Central Studio Orchestration Rules: 28টি সেকশন, 15-stage workflow, 13 Agent ও 29 Skill routing
├── .gitignore                       # (416 B) .venv, heavy caches, ffmpeg binaries, .env ইত্যাদি Git থেকে বাদ দেওয়ার নিয়ম
├── .git/                            # Local Git version control
├── .agents/                         # Antigravity-এর native workspace customization root (মোট 45টি ফাইল)
│   ├── agents/                      # 13টি Custom AI Agent (.md + YAML frontmatter)
│   ├── skills/                      # 29টি Custom Workspace Skill (SKILL.md + references/)
│   ├── plugins/                     # খালি (0টি Workspace MCP Plugin)
│   └── hooks/                       # খালি (0টি lifecycle hook script; hooks.json নেই)
├── 00_input/                        # নতুন কাঁচা ফাইল রাখার staging এলাকা (বর্তমানে scripts/ এ 2টি ফাইল: script_locked.md, script_vo_clean.txt)
│   ├── brand_overrides/
│   ├── images_and_photos/
│   ├── raw_videos/
│   ├── reference_media/
│   ├── scripts/
│   ├── storyboards/
│   └── voiceovers/
├── 01_projects/                     # সব Active ও বাস্তব প্রোজেক্ট (মোট 95টি ফাইল)
│   ├── mode_a_footage/              # খালি (0টি প্রোজেক্ট)
│   ├── mode_b_image/                # খালি (0টি প্রোজেক্ট)
│   └── mode_c_hybrid/               # 1টি বাস্তব প্রোজেক্ট:
│       └── 20261220_pookie_mart_newborn_winter_care/
│           ├── 01_input_immutable/  # Read-only মূল ইনপুট + ingest_manifest.json (SHA-256)
│           ├── 02_analysis/         # image_audit.json, script_breakdown.json, script_vo_clean.txt
│           ├── 03_storyboard/       # storyboard.json, remaining_image_prompts.md
│           ├── 04_editing_plan/     # editing_plan.json
│           ├── 06_working/          # generate_vo_segments.py, run_qc_and_manifest.py, flow_clips/ (4x 1080p MP4), graphics/, motion_clips/, qc_frames/
│           ├── 07_audio/            # vo_generated/ (S01..S06), vo_assembled.wav, vo_master_14lufs.wav, vo_timing_map.json
│           ├── 08_subtitles/        # বাংলা .ass, .srt, .vtt ফাইলসমূহ
│           ├── 09_previews/         # partial_preview_v1.mp4, partial_preview_v2.mp4
│           ├── 10_exports/          # final.mp4, final_with_voice.mp4, silent_master.mp4, QC ও technical report
│           ├── 11_qc/               # qc_*.json, qc_*.md, asset_gap_and_capability_report.md
│           ├── 12_manifests/        # ingest_manifest.json, pipeline_state.json, production_asset_manifest.json
│           └── logs/                # pipeline.log
├── 02_shared_assets/                # Reusable brand, music, SFX, fonts, stock, AI assets (বর্তমানে সব খালি: 0 ফাইল)
├── 03_templates/                    # Reusable configuration, schemas ও project templates (মোট 12টি ফাইল)
│   ├── export_profiles/platform_profiles.json      # 5টি Export Profile + no-upscale/bt709 policy
│   ├── content_blueprints/platform_blueprints.json # 6টি Platform Blueprint
│   ├── color_presets/color_presets.json            # 4টি Rec.709 Color Preset
│   ├── subtitle_styles/subtitle_styles.json        # 3টি Subtitle Style (Bangla Nirmala UI / EN Segoe UI)
│   ├── schemas/                                    # timeline.schema.json, pipeline_state.schema.json
│   └── projects/                                   # 01_footage_based .. 06_hybrid (প্রতিটিতে project_template.json)
├── 04_working/                      # Shared working/cache এলাকা (155টি ফাইল — মূলত synthetic test fixtures ও output)
│   ├── cache/pipeline_tests/        # Mode A, B, C end-to-end synthetic verification ফলাফল
│   ├── cache/verification_tests/    # Studio engine unit/smoke test fixtures
│   ├── previews/ proxies/ subtitles/ thumbnails/ timelines/  # খালি
├── 05_final_exports/                # Shared platform export folders (বর্তমানে খালি: 0 ফাইল)
├── 06_reports/                      # Shared reports folders (export_manifests, license_audits, qc_reports — খালি)
├── 07_scripts/                      # Local studio automation code ও config
│   ├── configs/studio_config.json   # Conda env, FFmpeg paths, encoding ও LUFS defaults
│   ├── python/                      # 18টি Python script + requirements.txt + __pycache__/
│   ├── mcp_servers/                 # খালি (কোনো workspace MCP server নেই)
│   └── motion_graphics/             # খালি (Remotion ইনস্টল করা নেই)
├── 08_tools/                        # Workspace-local portable binaries ও cache (মোট 6টি ফাইল + pip_cache)
│   ├── ffmpeg/bin/                  # ffmpeg.exe, ffprobe.exe, ffplay.exe (9.1-essentials_build-www.gyan.dev)
│   ├── ffmpeg/downloads/            # ffmpeg-release-essentials.zip
│   └── pip_cache/                   # Python wheel cache
├── 09_documentation/sops/           # conda_environment_guide.md, cost_and_google_flow_policy.md, pipeline_usage_guide.md
└── 10_logs/                         # Shared log dirs (ai_usage, pipeline, qc, renders — বর্তমানে খালি)
```

### 1.3 Configuration Files, Environment ও Integration সারসংক্ষেপ
| ক্ষেত্র | বাস্তব অবস্থান / মান | মন্তব্য |
| :--- | :--- | :--- |
| **Root Rule Files** | `AGENTS.md` (`5,485 B`), `GEMINI.md` (`23,002 B`) | উভয়ই Antigravity-এর `24,000 B` per-file সীমার নিচে। |
| **Studio Config** | `07_scripts/configs/studio_config.json` | Conda `video-production`, `FFmpeg`/`FFprobe`, `prefer_nvenc: true`, `allow_auto_upscale: false`, `target_lufs: -14.0`। |
| **Export Profiles** | `03_templates/export_profiles/platform_profiles.json` | ৫টি profile: `youtube_long_16x9_1080p`, `youtube_long_16x9_4k`, `reels_shorts_9x16_1080p`, `facebook_feed_4x5_1080p`, `social_square_1x1_1080p`। |
| **Blueprints** | `03_templates/content_blueprints/platform_blueprints.json` | ৬টি blueprint: `youtube_long_form`, `youtube_shorts`, `facebook_video`, `facebook_reels`, `instagram_reels`, `commercial_promo`। |
| **Color / Subtitles** | `color_presets.json` (`4`), `subtitle_styles.json` (`3`) | `WrapStyle: 0` (smart wrap), বাংলা `Nirmala UI` ও ইংরেজি `Segoe UI`। |
| **MCP Config** | **Not Found in Workspace** | `.agents/plugins/`, `.agents/mcp_config.json`, `mcp_config.json` নেই। |
| **Python Environment** | `C:\Users\md_alamin\.conda\envs\video-production` | Python `3.13.7` (সক্রিয় করার কমান্ড: `conda activate video-production`)। |
| **FFmpeg Integration** | `08_tools/ffmpeg/bin/{ffmpeg,ffprobe,ffplay}.exe` | ভার্সন `9.1-essentials_build-www.gyan.dev`। Global `PATH`-এ যুক্ত নয়; `common.py` সরাসরি absolute path ব্যবহার করে। |
| **AI Model Integration** | Native Antigravity LLM + `image-generator` + `edge-tts` | কোনো paid external API key `.env`-এ নেই; Google Flow ব্যবহার হয় ম্যানুয়ালি। |
| **External API Integration** | `edge-tts 7.4.2` (free Microsoft Edge neural TTS endpoint) | অন্য কোনো cloud API integration কোডে নেই। |
| **Logging & Error Handling** | প্রতি প্রোজেক্টে `logs/pipeline.log` + `12_manifests/pipeline_state.json` | Shared `10_logs/` এখনো খালি; errors `state["errors"]`-এ সংরক্ষিত হয়। |

### 1.4 High-Level Component Connection (Architecture Diagram)

```mermaid
flowchart TB
    USER["User (Antigravity Chat)"] --> VD["video-director (Main Agent)"]
    RULES["AGENTS.md + GEMINI.md"] -.-> VD
    CD["video-production-creative-director Skill"] -.-> VD
    VD --> SUB["12 Specialist Sub-Agents (.agents/agents/)"]
    SUB --> SK["28 Specialist Skills (.agents/skills/)"]
    VD --> ORCH["pipeline_orchestrator.py (14-State Machine)"]
    ORCH --> ANA["Analysis: media_probe / image_analyzer / scene_detector / script_analyzer"]
    ORCH --> MATCH["scene_matcher.py -> storyboard.json + editing_plan.json"]
    ORCH --> COMP["timeline_compiler.py + graphics_ops.py + subtitle_ops.py + audio_ops.py + image_video_ops.py"]
    ORCH --> EXP["export_engine.py + qc_validator.py"]
    COMP --> FFMPEG["Portable FFmpeg / FFprobe 9.1 (NVENC / libx264 / libass)"]
    EXP --> FFMPEG
    CONFIG["03_templates/ (Profiles, Blueprints, Presets, Schemas) + studio_config.json"] -.-> ORCH
    INP["01_input_immutable/ (SHA-256 Read-Only)"] --> ORCH
    EXP --> OUT["09_previews/ + 10_exports/ + 11_qc/ + 12_manifests/"]
```

---

## PART 2: Complete Skills Audit (সম্পূর্ণ Skills অডিট)

Workspace-এর `.agents/skills/` ডিরেক্টরিতে মোট **`29`টি Custom Skill** পাওয়া গেছে। সবগুলোতেই বৈধ YAML Frontmatter (`name`, `description`) এবং ১০টি আদর্শ Section আছে। কোনো Skill-ই MCP Server-এর ওপর নির্ভরশীল নয় (workspace-এ `0` MCP)।

> **Activation (Trigger) পদ্ধতি:** Antigravity **Progressive Disclosure** ব্যবহার করে। শুরুতে প্রতিটি Skill-এর শুধু `name` ও `description` সিস্টেমে থাকে; User-এর অনুরোধের সঙ্গে `description` মিলে গেলে (অথবা Agent-এর `skills:` তালিকায় থাকলে) পূর্ণ `SKILL.md` লোড হয়।

### 2.1 বিশেষ বিশ্লেষণ: `video-production-creative-director`
- **অবস্থান:** `.agents/skills/video-production-creative-director/SKILL.md` (`134` লাইন, `14,095 B`)
- **Supporting References (`3`টি):**
  1. `references/bengali-and-conversational-workflow.md` — বাংলা কথোপকথন নীতি, Asset-first / Idea-first / Hybrid workflow।
  2. `references/mode-blueprint-and-presets.md` — প্রকৃত `MODE_A`/`MODE_B`/`MODE_C`, `6` Blueprint, `5` Profile, `4` Color, `3` Subtitle Style এবং tool capability সীমাবদ্ধতা।
  3. `references/production-planning-and-pipeline.md` — ১৯-পয়েন্ট বাংলা Production Plan, exact CLI কমান্ড, QC ফরম্যাট ও versioning সতর্কতা।
- **কীভাবে কাজ করে:**
  1. **Mandatory Bengali Policy:** User ইংরেজিতে লিখলেও বা ইংরেজি ফাইল দিলেও সব উত্তর বাংলায় দেবে; শুধু User স্পষ্টভাবে চাইলে ইংরেজিতে যাবে। Technical names/paths/IDs ইংরেজিতে রেখে বাংলায় ব্যাখ্যা করবে। কথোপকথনের ভাষা (বাংলা) এবং ভিডিওর কনটেন্ট ভাষা (VO/Subtitle/Text) আলাদা রাখবে।
  2. **Input Detection & Inspection:** `00_input/` বা chat-এ আসা Script/Image/Video/Audio দেখে আগে বাস্তব tool (`read_file`, `media_probe.py`, `image_analyzer.py`, `scene_detector.py`, `script_analyzer.py`, `scene_matcher.py`, `audio_ops.py`) চালায়; যা সম্ভব নয় (যেমন `faster-whisper`, emotion/noise-floor) তা সৎভাবে বাংলায় জানায়।
  3. **Creative Direction ও Mode Selection:** Storytelling, hook, pacing, visual style ও বাস্তব `MODE_A`/`MODE_B`/`MODE_C` + Blueprint + Preset সুপারিশ করে।
  4. **One-at-a-Time Clarifying Questions:** একবারে কেবল ১টি প্রয়োজনীয় প্রশ্ন বাংলায় করে।
  5. **Approval Gate:** ১৯-পয়েন্ট Production Plan দেখিয়ে `approve --stage plan` না হওয়া পর্যন্ত editing/rendering শুরু করে না, এবং QC শেষ করে `approve --stage final` ছাড়া final export করে না।
- **Status:** `Active` *(live end-to-end conversational test বাস্তব প্রোজেক্টে আংশিক ব্যবহৃত হয়েছে — `pipeline_state.json`-এ `User approved 19-point production plan in chat` নথিভুক্ত আছে!)*

### 2.2 সব `29`টি Skill-এর Comparison Table

| # | Skill Name | Category | Main Purpose | Key Tools / Scripts | Deps | Input → Output | Status |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| 1 | `video-production-creative-director` | Orchestration | বাংলা Conversational Creative Director, 19-point plan, mode/blueprint advice | `read_file`, ১৭টি Python script (`pipeline_orchestrator.py` ইত্যাদি) | 28 | Idea/Assets → Bengali plan, approval, delegated execution | Active |
| 2 | `reference-video-analysis` | Intake / Ref | URL বা local reference video বিশ্লেষণ করে মৌলিক blueprint তৈরি | `read_file`, `browser`, `search_web`, FFmpeg/FFprobe | 16 | URL/MP4/frames → `reference_analysis_blueprint.md`, JSON | Active |
| 3 | `video-editing` | Core | Mode A/B/C rough-to-fine cut ও editorial assembly | `read_file`, FFmpeg, timeline scripts | 17 | Storyboard/selects/clips → `timeline.json`, previews | Active |
| 4 | `cinematic-storytelling` | Core | Story arc, hook, tension curve, visual motif ও pacing ডিজাইন | `read_file`, `write_file` | 9 | Script/brief/ref → `director_treatment.md`, `narrative_arc.json` | Active |
| 5 | `script-writing` | Core | Spoken-word script, WPM timing, TTS-clean copy ও AV breakdown | `read_file`, `search_web` | 10 | Brief/raw script → `script_locked.md`, `script_vo_clean.txt`, JSON | Active |
| 6 | `visual-storyboarding` | Core | Shot-by-shot storyboard, shot list ও pre-vis concept frames | `read_file`, `image-generator` (optional), Pillow | 13 | Breakdown + catalogs → `storyboard.json`, `shot_list.csv` | Active |
| 7 | `scene-composition` | Core | Focal hierarchy, crop math ও `16:9/9:16/1:1/4:5` safe zones | `read_file`, FFmpeg, Pillow/OpenCV | 11 | Images/frames/storyboard → `composition_map.json` | Active |
| 8 | `motion-graphics` | Core | Titles, lower thirds, callouts, bumpers ও alpha overlays | `read_file`, Pillow+FFmpeg *(Remotion NOT installed)* | 8 | Brand tokens + cues → `graphics_cue_sheet.json`, overlays | Active |
| 9 | `professional-color-grading` | Core | Color-space audit, shot matching, LUT ও `bt709` pipeline | `read_file`, FFmpeg (`lut3d`, `eq`, `colorbalance`) | 9 | Clips/LUTs → `color_plan.json`, graded master | Active |
| 10 | `professional-audio-design` | Core | Dialogue cleanup, music/SFX, sidechain ducking ও `ebur128` mastering | `read_file`, FFmpeg, NumPy/SciPy | 9 | VO/music/SFX → stems, `master_mix.wav`, `loudness_report.json` | Active |
| 11 | `subtitle-generation` | Core | Proofread `.srt`/`.vtt`/safe-zone `.ass` ও burn-in *(ASR `faster-whisper` নেই)* | FFmpeg `libass`, `subtitle_ops.py` *(ASR missing)* | 12 | Script/VO/timings → `.srt`, `.vtt`, `.ass` | Active *(ASR সীমিত)* |
| 12 | `video-optimization` | Core | Platform-specific encoding, Rec.709, `+faststart` ও no-upscale | FFmpeg/FFprobe (`h264_nvenc`/`libx264`) | 8 | Graded master + audio → platform MP4s, `export_manifest.json` | Active |
| 13 | `thumbnail-design` | Core | High-CTR `16:9 (<2MB)`, `9:16` (`1:1` safe grid) ও `1:1` cover art | `read_file`, `image-generator`, FFmpeg, Pillow | 9 | Hero frames/brief → `thumbnail_brief.md`, final covers | Active |
| 14 | `video-quality-control` | Core | SHA-256, no-upscale, black/freeze/silence, LUFS ও multimodal audit | `read_file`, FFprobe/FFmpeg, `qc_validator.py` | 8 | Exports + manifest → `qc_report.md`, `qc_report.json` | Active |
| 15 | `image-to-video` | Mode B | Mode B master routing: photo audit, 4K headroom, motion routing | `read_file`, Pillow/OpenCV, FFmpeg | 17 | Images + script → `image_catalog.json`, `motion_plan.json` | Active |
| 16 | `ai-image-animation` | Mode B | AI I2V prompting, manual Google Flow handoff ও artifact check | `read_file`, FFprobe *(Paid API prohibited)* | 9 | Cropped hero stills → `prompts_and_seeds.json`, Flow clips | Active *(Manual Flow)* |
| 17 | `cinematic-image-sequencing` | Mode B | Photo triage, ordering, scale alternation ও anti-slideshow rhythm | `read_file`, Pillow/OpenCV/NumPy | 9 | Images + script → `scene_image_map.json` | Active |
| 18 | `ken-burns-effects` | Mode B | Sub-pixel cosine-eased jitter-free pan-and-zoom | OpenCV `warpAffine` + FFmpeg | 10 | Photos + motion spec → `SH###.mov/.mp4` | Active |
| 19 | `image-parallax-effects` | Mode B | Multi-layer RGBA বা basic radial 2.5D parallax *(ONNX depth নেই)* | OpenCV/NumPy/Pillow + FFmpeg | 10 | Photos / RGBA layers → parallax clips | Active *(ONNX নেই)* |
| 20 | `ai-voiceover` | Mode B | TTS narration prep ও timing map (`edge-tts` বাস্তবে আছে, কিন্তু docs-এ অসামঞ্জস্য) | `read_file`, `edge-tts` (`bn-BD-NabanitaNeural`), FFmpeg | 7 | `script_vo_clean.txt` → `vo_generated/`, `vo_timing_map.json` | Active *(Drift আছে)* |
| 21 | `visual-consistency` | Mode B | Mixed photo/footage/AI harmonization ও Style Bible | `read_file`, Pillow/OpenCV/FFmpeg | 10 | Assets + brand tokens → `visual_style_bible.json` | Active |
| 22 | `footage-analysis` | Mode A | SHA-256, `ffprobe`, VFR/color audit, scene cuts ও proxy creation | FFprobe/FFmpeg, OpenCV *(PyPI `scenedetect`/ASR নেই)* | 7 | Raw videos → `ingest_manifest.json`, `footage_index.json` | Active |
| 23 | `shot-selection` | Mode A | A-roll take ranking, B-roll mapping ও coverage gap audit | `read_file`, FFmpeg (optional) | 8 | `footage_index.json` + script → `selects_list.json` | Active |
| 24 | `timeline-editing` | Mode A | Frame-exact track math (`V1–V3`, `A1–A3`), J/L-cut ও `xfade` compile | FFmpeg, Python timeline compiler | 11 | Selects/motion clips → `timeline.json`, `picture_lock` | Active |
| 25 | `audio-video-synchronization` | Mode A | Dual-system FFT sync, VFR drift repair ও `±15 ms` check | SciPy `correlate`, FFmpeg, `read_file` | 8 | Cam + ext WAV → `sync_report.json`, synced clips | Active |
| 26 | `youtube-production` | Platform | Long-form `16:9` hook, chapters, `.srt`, end screen ও metadata | Core/Mode skills + `search_web` | 15 | Master + script → YouTube 16:9 package | Active |
| 27 | `reels-and-shorts-production` | Platform | `9:16` Shorts/Reels, `0–2 s` hook, unified safe zone, `1:1` cover | Core/Mode skills | 15 | Master/assets → `9:16` exports + covers | Active |
| 28 | `facebook-video-production` | Platform | Silent-first `4:5`/`1:1`/`16:9`/`9:16` Feed/Watch/Reels | Core/Mode skills | 13 | Master/assets → FB exports + copy | Active |
| 29 | `promotional-video-production` | Platform | `15/30/60 s` commercial ads, A/B hooks, multi-aspect brand fidelity | Core/Mode skills | 18 | Product assets + brand → 4-aspect campaign kit | Active |

*(সব ২৯টি Skill-এর অবস্থান: `.agents/skills/<skill-name>/SKILL.md`।)*

### 2.3 সাধারণ Limitations (Skills জুড়ে)
- Skill ফাইলগুলো **instruction runbook** — নিজে থেকে কোড চালায় না; Agent-কে সেগুলো পড়ে `07_scripts/python/` বা native tools চালাতে হয়।
- `faster-whisper`, `Remotion`, `Blender`, `onnxruntime` depth model, এবং PyPI `scenedetect` **ইনস্টল করা নেই** — তাই সংশ্লিষ্ট Skill-গুলোর উন্নত শাখাগুলো fallback-এ কাজ করে।

---

## PART 3: Complete MCP Server Audit

### 3.1 সহজ বাংলায় MCP ধারণা (Beginner Guide)
- **MCP (Model Context Protocol) কী?** AI Agent-এর সঙ্গে বাইরের tool, database বা service-এর নিরাপদ ও standardized যোগাযোগের একটি open protocol।
- **MCP Server vs MCP Client:** **MCP Server** হলো সেই প্রোগ্রাম যেটি আসল tool/data সরবরাহ করে (যেমন ফাইল পড়া, docs খোঁজা); **MCP Client** হলো Google Antigravity, যেটি Server-এর সাথে connect হয়ে tool-গুলো Agent-কে দেয়।
- **MCP Tools:** Callable function (যেমন `query-docs`) — Agent input পাঠায়, Server action চালিয়ে ফল ফেরত দেয়।
- **MCP Resources:** Read-only ডেটা উৎস (যেমন file/document URI) যা Agent পড়তে পারে।
- **MCP Prompts:** Reusable prompt template যা Server দেয়।
- **Agent কীভাবে Tool Call করে:** Antigravity tool schema দেখে → Agent JSON argument পাঠায় → Server execute করে → ফলাফল context-এ আসে।
- **একাধিক MCP Server:** একই workflow-তে আলাদা আলাদা server আলাদা কাজ করতে পারে (যেমন একটি docs-এর জন্য, একটি media-এর জন্য), এবং তাদের নাম global namespace-এ unique থাকতে হয়।

### 3.2 Workspace-এর বাস্তব MCP অবস্থা
| স্কোপ | পাওয়া গেছে? | বিবরণ |
| :--- | :---: | :--- |
| **Workspace MCP (`.agents/plugins/`)** | **`0` (Not Found)** | `.agents/plugins/` সম্পূর্ণ খালি; কোনো `plugin.json` বা `mcp_config.json` নেই। `07_scripts/mcp_servers/`-ও খালি। |
| **Standalone Workspace `mcp_config.json`** | **Not Found** | `VIDEO PRODUCTION` root বা `.agents/`-এ কোনো `mcp_config.json` নেই (Antigravity-তে workspace MCP কেবল `.agents/plugins/<name>/mcp_config.json`-এ কাজ করে)। |
| **Session-level External MCP (Workspace-এর বাইরে)** | `2`টি *(Pipeline-এ অব্যবহৃত)* | বর্তমান Antigravity সেশনে দুটি lazy-loaded global MCP দেখা যায়: `context7_context7` (library docs) এবং `rea` (reverse engineering)। **এগুলোর কোনোটিই `VIDEO PRODUCTION` প্রোজেক্টের ভেতরে কনফিগার করা নয় এবং ভিডিও পাইপলাইনে ব্যবহৃত হয় না।** |

**সিদ্ধান্ত:** `VIDEO PRODUCTION` ভিডিও প্রোডাকশন সিস্টেমে **Installed Workspace MCP Server = `0`**। পূর্বের নীতিমালা অনুযায়ী ভারী FFmpeg/Python রেন্ডারিং সরাসরি CLI script (`run_command`) দিয়েই চালানো হচ্ছে।

---

## PART 4: Complete AI Agent Audit

`.agents/agents/` ডিরেক্টরিতে মোট **`13`টি Custom Agent** পাওয়া গেছে। সবগুলোতেই `model:` unset (অর্থাৎ parent session model **inherit** করে), এবং কারো কাছেই কোনো Workspace MCP Server যুক্ত নেই।

### 4.1 `13`টি Custom Agent-এর পূর্ণাঙ্গ Inventory

| # | Agent Name (`.agents/agents/*.md`) | Mode | Tools | Assigned Skills | মূল দায়িত্ব ও Handoff |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `video-director` | `mainAgent: true`, `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `send_message`, `manage_subagents`, `ask_question` (`9`) | `11`টি (`video-production-creative-director`, `reference-video-analysis`, `cinematic-storytelling`, `video-editing`, `image-to-video`, `footage-analysis`, 4 platform skills, `video-quality-control`) | প্রধান Orchestrator ও বাংলা Creative Director; Mode নির্বাচন, Production Plan, approval gates ও final sign-off। |
| 2 | `script-writer` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `search_web` (`4`) | `6`টি (`script-writing`, `cinematic-storytelling`, 4 platform skills) | Script, hook, WPM timing, `script_locked.md`, `script_vo_clean.txt` → `video-director`, `visual-storyboard-agent`, `voiceover-agent`। |
| 3 | `footage-analysis-agent` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task` (`5`) | `4`টি (`footage-analysis`, `shot-selection`, `reference-video-analysis`, `audio-video-synchronization`) | Mode A/C SHA-256, `ffprobe`, scene cuts, proxy ও selects → `video-director`, `visual-storyboard-agent`, `video-editor`। |
| 4 | `image-composition-agent` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command` (`4`) | `5`টি (`cinematic-image-sequencing`, `scene-composition`, `visual-consistency`, `image-to-video`, `professional-color-grading`) | Mode B/C photo audit, 4K headroom, sequencing ও `visual_style_bible.json` → `visual-storyboard-agent`, `image-animator-agent`। |
| 5 | `visual-storyboard-agent` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `invoke_subagent`, `send_message` (`5`) | `5`টি (`visual-storyboarding`, `cinematic-storytelling`, `scene-composition`, `reference-video-analysis`, `visual-consistency`) | `storyboard.json`, `shot_list.csv`, `edit_plan.json`, `motion_plan.json` ও pre-vis → `video-director`, `image-animator-agent`, `video-editor`। |
| 6 | `image-animator-agent` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task` (`5`) | `6`টি (`image-to-video`, `ken-burns-effects`, `image-parallax-effects`, `ai-image-animation`, `visual-consistency`, `scene-composition`) | Ken Burns, basic 2.5D parallax, Google Flow prompt sheets → `video-editor`, `motion-designer`, `quality-reviewer`। |
| 7 | `voiceover-agent` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task` (`5`) | `4`টি (`ai-voiceover`, `subtitle-generation`, `audio-video-synchronization`, `script-writing`) | VO prep/TTS, A/V sync, `.srt/.vtt/.ass` → `audio-engineer`, `visual-storyboard-agent`, `video-editor`, `quality-reviewer`। |
| 8 | `video-editor` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task` (`5`) | `7`টি (`video-editing`, `timeline-editing`, `shot-selection`, `professional-color-grading`, `video-optimization`, `audio-video-synchronization`, `visual-consistency`) | `timeline.json`, rough/fine cut, color grade, platform export ও `export_manifest.json` → `video-director`, `quality-reviewer`। |
| 9 | `motion-designer` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task` (`5`) | `4`টি (`motion-graphics`, `scene-composition`, `visual-consistency`, `professional-color-grading`) | Titles, lower thirds, callouts, alpha overlays → `video-editor`, `voiceover-agent`, `audio-engineer`, `quality-reviewer`। |
| 10 | `audio-engineer` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task` (`5`) | `3`টি (`professional-audio-design`, `audio-video-synchronization`, `ai-voiceover`) | Dialogue cleanup, music/SFX, ducking, stems, `master_mix.wav` (`ebur128`) → `video-editor`, `voiceover-agent`, `quality-reviewer`। |
| 11 | `social-media-adaptation-agent` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `search_web` (`4`) | `7`টি (4 platform skills + `scene-composition`, `video-optimization`, `subtitle-generation`) | Platform safe-zone layouts, A/B hooks, `adaptation_plan.json`, upload copy → `video-editor`, `thumbnail-designer-agent`। |
| 12 | `thumbnail-designer-agent` | `subagent: true` | `read_file`, `write_file`, `edit_file`, `run_command`, `invoke_subagent`, `send_message` (`6`) | `6`টি (`thumbnail-design`, `scene-composition`, `visual-consistency`, `youtube-production`, `reels-and-shorts-production`, `promotional-video-production`) | `thumbnail_brief.md`, `16:9 < 2MB`, `9:16` (`1:1` safe grid) ও `1:1` covers → `video-director`, `quality-reviewer`। |
| 13 | `quality-reviewer` | `subagent: true` *(Independent)* | `read_file`, `write_file`, `run_command` (`3` — **`edit_file` নেই!**) | `5`টি (`video-quality-control`, `scene-composition`, `visual-consistency`, `video-optimization`, `subtitle-generation`) | Render-কৃত আসল ফাইলের independent technical + multimodal QC (`qc_report.md/.json`) → `video-director`। |

*(Built-in Antigravity subagents যারা প্রোজেক্টে সহায়ক হিসেবে ব্যবহৃত হয়: `image-generator`, `browser`, `research`, `self` — এগুলো Custom Agent নয়, Antigravity প্ল্যাটফর্মের অন্তর্নির্মিত অংশ।)*

### 4.2 আপনার উল্লেখ করা ৭টি ভূমিকার বাস্তব ম্যাপিং
| কাঙ্ক্ষিত ভূমিকা | বাস্তবে আছে? | কীভাবে কাজ হচ্ছে |
| :--- | :---: | :--- |
| 1. Main Creative Director Agent | **হ্যাঁ** | `video-director.md` + `video-production-creative-director` Skill |
| 2. Script Analysis Agent | **আলাদা নামে নেই** | `script-writer.md` + `07_scripts/python/script_analyzer.py` |
| 3. Scene Matching Agent | **আলাদা নামে নেই** | `image-composition-agent` / `footage-analysis-agent` + `07_scripts/python/scene_matcher.py` |
| 4. Video Production Agent | **হ্যাঁ (সম্মিলিত)** | `video-editor.md` (Mode A/B/C) + `image-animator-agent.md` (Mode B/C) |
| 5. Timeline / Editing Agent | **হ্যাঁ** | `video-editor.md` + `timeline_compiler.py` |
| 6. Subtitle Generation Agent | **আলাদা নামে নেই** | `voiceover-agent.md` + `subtitle-generation` Skill + `subtitle_ops.py` |
| 7. Quality Control / Verification Agent | **হ্যাঁ** | `quality-reviewer.md` (independent, `edit_file` নেই) + `qc_validator.py` |

### 4.3 Communication, Error Handling ও Limitations
- **Agent-to-Agent Communication:** `video-director` মূলত `invoke_subagent` ও `send_message` ব্যবহার করে এবং structured JSON/Markdown ফাইলের মাধ্যমে (`storyboard.json`, `timeline.json`, `ingest_manifest.json`) handoff হয়।
- **Limitation:** `quality-reviewer` ছাড়া বাকি এজেন্টগুলোর prompt-level safety rule আছে, তবে এখনো কোনো `PreToolUse` `.agents/hooks.json` hook নেই — runtime guard কেবল Python script (`common.py`)-এ আছে।

---

## PART 5: Complete Tools and Technologies Audit

| Tool / Library | Category | কেন / কী কাজ করে | Script / Agent / Skill | Cost / API Key | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Python `3.13.7` (Conda `video-production`)** | Runtime | সব local pipeline ও analysis script চালায় | `07_scripts/python/*.py` | Free / না | **Verified** |
| **Portable `FFmpeg 9.1` & `FFprobe 9.1`** | Video / Audio Engine | Probing, trimming, joining, NVENC/x264 encode, `libass` HarfBuzz subtitles, `ebur128`/`loudnorm`, `blackdetect`/`freezedetect` | `common.py`, সব media script | Free / না | **Verified** (`08_tools/ffmpeg/bin/`) |
| **Portable `FFplay 9.1`** | Preview Binary | লোকাল প্লেব্যাক বাইনারি | `08_tools/ffmpeg/bin/ffplay.exe` | Free / না | **Present (Not Tested)** |
| **NVIDIA RTX 4050 (`h264_nvenc`)** | GPU Encoding | হার্ডওয়্যার H.264/HEVC encoding (CPU `libx264` fallback সহ) | `common.py` → `select_video_encoder` | Local HW / না | **Verified** |
| **Pillow `11.3.0`** | Image / Graphics | Image audit, RGBA logo/card/lower-third plates | `image_analyzer.py`, `graphics_ops.py`, `image_video_ops.py` | Free / না | **Verified** (`raqm: False`) |
| **NumPy `2.5.5`** | Numerical | Frame array, waveform ও audio math | `image_analyzer`, `scene_detector`, `image_video_ops`, `audio_ops` | Free / না | **Verified** |
| **OpenCV Headless `5.1.0.95`** | Computer Vision | Sharpness (Laplacian), Sobel focal point, HSV scene detection, `warpAffine`/`remap` Ken Burns ও 2.5D | `image_analyzer.py`, `scene_detector.py`, `image_video_ops.py` | Free / না | **Verified** |
| **SciPy `1.18.1`** | Signal Processing | FFT cross-correlation audio sync ও WAV I/O | `audio_ops.py` | Free / না | **Verified** |
| **MoviePy `2.2.1`** *(module reports `2.1.2`)* | Video Library | Installed in Conda; core engine FFmpeg-কেই primary হিসেবে ব্যবহার করে | `studio.py` doctor-এ verified | Free / না | **Installed** |
| **`edge-tts 7.4.2`** | Free Online TTS | Microsoft Edge neural TTS (`bn-BD-NabanitaNeural`) | প্রোজেক্ট-লোকাল `generate_vo_segments.py` *(core `07_scripts/` এ নেই)* | Free endpoint / না *(Internet লাগে)* | **Installed & Used (Docs Drift!)** |
| **Git** | Version Control | Workspace version tracking (`.git/` বিদ্যমান) | Root repo (`10c9b5f`) | Free / না | **Verified** |
| **Antigravity Native `read_file`** | Multimodal Inspection | Video (`.mp4`/`.webm`), audio, image ও doc inspection | সব এজেন্ট ও `quality-reviewer` | Plan included / না | **Verified** |
| **Antigravity Native `image-generator`** | AI Image Generation | Storyboard pre-vis, thumbnail art ও still generation | `visual-storyboard-agent`, `thumbnail-designer-agent` | Plan quota / না | **Verified (Quota-limited: HTTP 429 encountered)** |
| **Google Flow (Web UI)** | Manual AI Video | User-এর Google AI Pro subscription থেকে ম্যানুয়ালি ক্লিপ তৈরি ও download | `image_video_ops.py flow-prompts` → `flow_clips/` | Existing AI Pro credits / না (No API) | **Manual Verified (4 real 1080p clips)** |
| **Windows Fonts (`Nirmala UI`, `Segoe UI`, `kalpurush.ttf`)** | Typography | HarfBuzz/`libass` বাংলা ও ইংরেজি rendering | `subtitle_ops.py`, `graphics_ops.py` | OS built-in / না | **Verified** |
| `python-docx`, `openpyxl`, `docx2pdf`, `pywin32`, `git-filter-repo` | Extra Conda/USER_SITE pkgs | `video-production` pip list-এ দেখা যায় (USER_SITE থেকে আসা) | ভিডিও ইঞ্জিনে ব্যবহৃত নয় | Free | **Present (Unused)** |
| **`faster-whisper` / STT** | Speech-to-Text | স্বয়ংক্রিয় transcription | — | — | **Not Installed** |
| **`Remotion` / `Blender`** | Advanced Motion / 3D | Programmatic React video / 3D CGI | `07_scripts/motion_graphics/` খালি | — | **Not Installed** |
| **Paid Video/Voice APIs** *(Runway, Kling, Luma, ElevenLabs, OpenAI, paid Gemini)* | Cloud APIs | নিষিদ্ধ (Cost Policy) | — | Paid | **Not Integrated / Prohibited** |

---

## PART 6: Complete Video Production Workflow

সবগুলো Mode-এ **একই 14-স্টেট Orchestrator** (`pipeline_orchestrator.py`) এবং **একই Unified Timeline** (`timeline_compiler.py`) কাজ করে।

### 6.1 Mode A: Footage + Script (`MODE_A`)
1. **Input Upload:** `01_input_immutable/raw_videos/` + `scripts/` (+ optional `voiceovers/`, `music/`)।
2. **Mode Detection & Hashing:** `pipeline_orchestrator.py init` → `detect_mode()` (`videos > 0, images == 0` → `MODE_A`) → SHA-256 `ingest_manifest.json`।
3. **Footage & Script Analysis:** `media_probe.py` (resolution/VFR/4K/FPS) + `scene_detector.py` (HSV cut boundaries) + `script_analyzer.py` (`script_breakdown.json`, `script_vo_clean.txt`)।
4. **Scene Matching & Planning:** `scene_matcher.py` → `storyboard.json` ও `editing_plan.json` (low-confidence `< 0.45` flag সহ)।
5. **Hard Approval Gate 1:** `APPROVAL_PENDING` → User বাংলায় ১৯-পয়েন্ট plan দেখে `approve --stage plan`।
6. **Timeline Compilation & Editing:** `timeline_compiler.py` → `05_timeline/timeline.json` → FFmpeg normalize/crop/Rec.709 color preset + `graphics_ops.py` overlays/logo।
7. **Audio & Subtitles:** `audio_ops.py` (`mix` / `normalize` `-14 LUFS`, `sync` FFT) + `subtitle_ops.py` (`.srt`, `.vtt`, `.ass`; `burn_subtitles` blueprint অনুযায়ী)।
8. **Preview & QC:** `09_previews/<id>_preview.mp4` → `qc_validator.py audit` (SHA-256, resolution, CFR, black/freeze, LUFS) + `quality-reviewer` (`read_file`)।
9. **Hard Approval Gate 2 & Final Export:** `approve --stage final` → `export_engine.py` → `10_exports/<id>_<blueprint>_final.mp4` + `12_manifests/export_manifest.json`।

*(অবস্থা: `verify_pipeline.py` synthetic test-এ **PASS**; বাস্তব বড় raw footage দিয়ে **Not Verified**।)*

### 6.2 Mode B: Script + Images (`MODE_B`)
1. **Input & Mode Detection:** `images_and_photos/` + `scripts/` → `detect_mode()` → `MODE_B` + SHA-256 manifest।
2. **Script & Image Analysis:** `script_analyzer.py` + `image_analyzer.py` (EXIF, sharpness, focal centroid, 4K headroom)।
3. **Scene Matching & Motion Plan:** `scene_matcher.py` → `storyboard.json` (`ken_burns` / `parallax_25d` / `ai_i2v` local fallback) + `image_video_ops.py flow-prompts` → `google_flow_prompts.md`।
4. **Approval Gate 1:** `approve --stage plan`।
5. **Animation / Clip Synthesis:** Local `image_video_ops.py` (sub-pixel Ken Burns বা basic 2.5D parallax; ছোট landscape ছবি `9:16`-এ এলে zero-upscale `_render_image_pad_blur` fallback)। **নোট:** Automated AI Image-to-Video API **Not Implemented**; কেবল manual Google Flow সম্ভব।
6. **Audio, Graphics & Subtitles:** User VO/music থাকলে `audio_ops.py`; *(core orchestrator-এ TTS এখনো যুক্ত নয়, যদিও `edge-tts 7.4.2` আলাদা script-এ কাজ করেছে)*। `graphics_ops.py` + `subtitle_ops.py` (`WrapStyle: 0` বাংলা+ইংরেজি)।
7. **Preview, QC & Final Export:** `qc_validator.py` + `approve --stage final` + `export_engine.py`।

*(অবস্থা: `verify_pipeline.py` synthetic `youtube_shorts 9:16` test-এ **PASS_WITH_NOTES** — static pad-blur fallback-এ expected freeze note।)*

### 6.3 Mode C: Hybrid Production (`MODE_C`)
**দুইভাবেই প্রমাণিত:**
1. **Orchestrated Synthetic Pipeline:** `verify_pipeline.py` → `raw_videos/` + `images_and_photos/` + `scripts/` → `MODE_C` auto-detected → `scene_matcher.py` প্রতিটি scene-এ video ও image দুটোই score করে সেরা source বেছে নেয় → `timeline_compiler.py` একই `timeline.json`-এ video + Ken Burns + brand logo + subtitles compile করে → **`1080×1350` `4:5` `PASS`**।
2. **Real-World Project (`20261220_pookie_mart_newborn_winter_care`):**
   - `pipeline_orchestrator.py`-তে শুরুতে শুধু ৩টি ছবি থাকায় `MODE_B` শনাক্ত হয় (`APPROVED` পর্যন্ত state সংরক্ষিত)।
   - এরপর User ম্যানুয়ালি **৪টি `1080×1920` Google Flow ক্লিপ** (`flow_clips/SH002..SH005`) যোগ করেন, `generate_vo_segments.py` দিয়ে `edge-tts` (`bn-BD-NabanitaNeural`) বাংলা voiceover তৈরি হয়, `SH001_opening.jpg` zero-upscale canvas ও `SH006B_end_card_v2.png` যুক্ত করে **`pookie_mart_newborn_winter_care_final_with_voice.mp4`** (`1080×1920 @ 25fps`, `33.75s`, **`-14.0 LUFS / -1.0 dBTP`**, `PASS_WITH_NOTES`, `5/5` SHA-256 `PASS`) তৈরি করা হয়! *(লক্ষ্যণীয়: এই প্রোজেক্টে Flow clip ingest ও `edge-tts` voiceover ম্যানুয়াল/প্রোজেক্ট-লোকাল script দিয়ে করা হয়েছে — মূল `pipeline_orchestrator.py`-তে এখনো স্বয়ংক্রিয়ভাবে যুক্ত নয়।)*

---

## PART 7: Python Video Production Engine Audit (`07_scripts/python/`)

মোট **`18`টি `.py` ফাইল** — সবগুলোই pure modular functional design (**`0`টি Class**)।

### 7.1 পাঁচটি মূল Pipeline Script-এর বিস্তারিত বিশ্লেষণ

1. **`pipeline_orchestrator.py`** (`509` লাইন, `23,099 B`)
   - **Purpose:** কেন্দ্রীয় ১৪-স্টেট workflow controller।
   - **Important Functions (`14`):** `detect_mode`, `init_project`, `run_analysis_and_planning`, `grant_approval`, `_prepare_audio`, `build_preview_and_qc`, `run_final_export`, `_save_state`, `_load_state`, `_fail`, `_log`, `main`.
   - **CLI Subcommands:** `init`, `detect-mode`, `plan`, `approve`, `build`, `export`, `status`.
   - **Dependencies:** `common`, `media_probe`, `image_analyzer`, `scene_detector`, `script_analyzer`, `scene_matcher`, `image_video_ops`, `audio_ops`, `timeline_compiler`, `export_engine`, `qc_validator`.
   - **Output:** `12_manifests/pipeline_state.json`, `logs/pipeline.log`, এবং প্রতিটি ধাপের artifacts।
   - **Error Handling:** `try/except`-এ `_fail()` কল করে `FAILED` state ও error log সংরক্ষণ করে; approval ছাড়া `build`/`export` `PermissionError` দিয়ে আটকায়।
   - **Limitations:** `edge-tts` VO generation, Google Flow clip auto-ingest, এবং automatic `_v1/_v2` export versioning এখনো এতে যুক্ত নয়।

2. **`script_analyzer.py`** (`213` লাইন, `8,616 B`)
   - **Purpose:** বাংলা ও ইংরেজি স্ক্রিপ্ট বিশ্লেষণ করে scene breakdown ও clean VO text তৈরি।
   - **Important Functions (`7`):** `detect_language`, `_strip_markdown`, `_extract_bracket_cue`, `_extract_keywords`, `_parse_sections`, `analyze_script`, `main`.
   - **Input/Output:** `.md`/`.txt` + `--wpm` → `script_breakdown.json` ও `script_vo_clean.txt`.
   - **Error Handling:** খালি স্ক্রিপ্টে `ValueError`; immutable লিখতে বাধা (`assert_not_immutable_media`).
   - **Limitations:** Heuristic regex-ভিত্তিক (LLM semantic understanding নয়); `00_input/scripts/` ও complex table script পার্সিং সীমিত।

3. **`scene_matcher.py`** (`392` লাইন, `16,523 B`)
   - **Purpose:** Script scenes-কে video cuts (`MODE_A`), images (`MODE_B`), অথবা উভয়ের (`MODE_C`) সঙ্গে score ও rank করে মেলানো।
   - **Important Functions (`5`):** `_tokenize`, `_score_candidate`, `_build_candidates`, `match_scenes`, `main`.
   - **Scoring Logic:** Explicit `[ASSET: ...]`, keyword overlap, quality score, Mode C action-video preference, sequential bonus ও reuse penalty। Low confidence (`< 0.45`) হলে `low_confidence_review_required: true`।
   - **Output:** `storyboard.json` ও `editing_plan.json` (ranked alternatives ও missing coverage সহ)।
   - **Limitations:** Keyword/filename-ভিত্তিক — visual semantic understanding (যেমন ছবির ভেতরে কী আছে তা দেখা) এখনো স্বয়ংক্রিয় নয়।

4. **`timeline_compiler.py`** (`420` লাইন, `17,369 B`)
   - **Purpose:** Unified `timeline.json` তৈরি, validate এবং chunk-safe FFmpeg দিয়ে বাস্তব MP4 compile করা।
   - **Important Functions (`6`):** `build_timeline_from_storyboard`, `validate_timeline`, `_render_video_segment_normalized`, `compile_timeline`, `_render_image_pad_blur`, `main`.
   - **CLI Subcommands:** `validate`, `compile`.
   - **Dependencies:** `common`, `graphics_ops`, `image_video_ops`, `media_probe`, `subtitle_ops`.
   - **Error Handling:** `upscaling_allowed != False` হলে `ValueError`, missing source file-এ `FileNotFoundError`, এবং `ken_burns`/`parallax_25d` upscale block হলে `_render_image_pad_blur` fallback।
   - **Limitations:** Cross-clip `xfade` transition ও J/L-cut `timeline_compiler.py`-তে এখনো hard-cut `concat` হিসেবে ব্যবহৃত হচ্ছে (বিস্তারিত `xfade` কেবল `image_video_ops.py sequence`-এ আছে)।

5. **`verify_pipeline.py`** (`233` লাইন, `11,070 B`)
   - **Purpose:** Synthetic fixtures দিয়ে Mode A, B, C, blueprints ও negative gate-গুলোর end-to-end integration test।
   - **Important Functions (`3`):** `_make_fixtures`, `_run_full_mode`, `main`.
   - **Limitations:** কেবল synthetic ছোট ক্লিপ পরীক্ষা করে; real-world 4K বা noisy dual-camera audio পরীক্ষা করে না।

### 7.2 অন্য `13`টি সহায়ক Python Script (সংক্ষিপ্ত তালিকা)
| Script | লাইন | মূল কাজ ও Dependency |
| :--- | ---: | :--- |
| `common.py` | 137 | Paths, `ensure_inside_workspace`, `assert_not_immutable_media`, `is_nvenc_available`, `select_video_encoder`, `sha256_file`, `bt709_args` |
| `media_probe.py` | 134 | `ffprobe` দিয়ে resolution, CFR/VFR, color, audio ও `eligible_for_4k` (`common`) |
| `image_analyzer.py` | 125 | EXIF, Laplacian sharpness, Sobel focal point, 4K headroom (`common`, `PIL`, `cv2`, `numpy`) |
| `scene_detector.py` | 105 | OpenCV HSV histogram + luma diff scene-cut detection (`common`, `cv2`, `numpy`) |
| `video_ops.py` | 242 | `trim`, `join`, zero-upscale `aspect` (`crop`/`pad_blur`) (`common`, `media_probe`) |
| `image_video_ops.py` | 434 | `ken-burns`, `parallax-25d`, `sequence` (`xfade`), `flow-prompts` (`common`, `PIL`, `cv2`, `numpy`) |
| `graphics_ops.py` | 215 | Graphic card/lower-third RGBA plate + HarfBuzz `libass` overlays + logo (`common`, `PIL`) |
| `subtitle_ops.py` | 187 | `build` (`.srt/.vtt/.ass`, `WrapStyle: 0`) ও `burn` (`common`) |
| `audio_ops.py` | 242 | `measure`, `normalize` (2-pass `loudnorm`), `mix` (sidechain ducking), `sync` (SciPy FFT) (`common`, `numpy`, `scipy`) |
| `export_engine.py` | 188 | Profile-based final export, no-auto-upscale block, NVENC→CPU fallback, SHA-256 manifest (`common`, `media_probe`) |
| `qc_validator.py` | 242 | `create-manifest`, `verify-manifest`, `detect_defects`, `audit` (`common`, `audio_ops`, `media_probe`) |
| `studio.py` | 56 | `doctor` diagnostic CLI (`common`) |
| `verify_studio.py` | 242 | Mode A/B low-level engine verification suite (সব core script) |

*(এছাড়া প্রোজেক্ট-লোকাল `2`টি ad-hoc script আছে `01_projects/mode_c_hybrid/20261220_pookie_mart_newborn_winter_care/06_working/`-এ: `generate_vo_segments.py` ও `run_qc_and_manifest.py`।)*

---

## PART 8: AI Models and API Integration

| Model / Service | Provider | Version / ID | ব্যবহার ও Connected Agent/Skill | API Integration | Cost / Credit | Fallback | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Antigravity Session LLM** | Google Antigravity | Session-inherited (`model:` সব custom agent-এ unset) | `video-director` + ১২টি custom agent orchestration & reasoning | Antigravity Native | Included in plan | N/A | **Active** |
| **Native `image-generator`** | Google Antigravity (Nano Banana) | Built-in subagent | Storyboard pre-vis, thumbnail art, still assets | Built-in `invoke_subagent` | Included quota (HTTP 429 limit hit before) | User-provided photos / zero-upscale cards | **Active (Quota-limited)** |
| **Edge Neural TTS** | Microsoft Edge TTS (unofficial free endpoint) | `bn-BD-NabanitaNeural` (`edge-tts 7.4.2`) | বাস্তব Mode C প্রোজেক্টে বাংলা voiceover (`S01..S06`) | Python `edge_tts` (no API key) | Free (no guaranteed SLA/privacy) | User-recorded VO / silent master | **Active in project script** |
| **Google Flow** | Google AI Pro (Web UI) | Unrecorded in local manifest | ম্যানুয়ালি `1080×1920` ভিডিও ক্লিপ তৈরি (`flow_clips/`) | **কোনো API নেই** (Manual export) | Existing AI Pro credits | Local Ken Burns / basic 2.5D | **Manual Verified** |
| **Whisper / `faster-whisper`** | — | — | Speech-to-text / ASR | — | — | Locked script / manual timing | **Missing / Not Installed** |
| **Embedding / Semantic Vision Models** | — | — | Automated semantic scene matching | — | — | Keyword `scene_matcher.py` + `read_file` | **Missing / Not Installed** |
| **Paid APIs (`Gemini API`, `OpenAI`, `ElevenLabs`, `Runway`, `Kling`, `Luma`)** | — | — | নিষিদ্ধ (Cost Policy) | `0` keys / `.env` অনুপস্থিত | Prohibited | Free local tools | **Not Configured** |

*(কোনো Secret, API Key বা Password পাওয়া যায়নি এবং কোনো `.env` ফাইল নেই। `studio.py`-তে কেবল `CONDA_DEFAULT_ENV` environment variable পড়া হয়।)*

---

## PART 9: Video Production Features Inventory (২০টি ক্যাটাগরি)

| # | Feature Category | Status | বাস্তব Code / Config Evidence |
| :--- | :--- | :--- | :--- |
| 1 | Script Analysis | **Implemented and Verified** | `script_analyzer.py` (EN/BN/mixed), synthetic Mode A/B/C ও real Mode C project |
| 2 | Scene Detection | **Implemented and Verified** | `scene_detector.py` (OpenCV HSV; cuts `[2.0, 4.0]` verified) |
| 3 | Scene Matching | **Partially Implemented** | `scene_matcher.py` (keyword/hint/quality ভিত্তিক; semantic matching নেই) |
| 4 | Image Analysis | **Implemented and Verified** | `image_analyzer.py` (EXIF, sharpness, focal point, 4K headroom) |
| 5 | AI Video Generation | **Partially Implemented** | Automated API নেই; manual Google Flow handoff + 4x real 1080p clips verified |
| 6 | Video Editing | **Implemented and Verified** | `video_ops.py` + `timeline_compiler.py` (`trim`, `join`, `aspect`, `graphics`, `color`) |
| 7 | Timeline Management | **Implemented and Verified** | `timeline.schema.json` + `timeline_compiler.py` (`validate`/`compile`) |
| 8 | Audio Processing | **Implemented and Verified** | `audio_ops.py` (EQ/comp, ducking, 2-pass `loudnorm`, `ebur128`, SciPy FFT sync) |
| 9 | Background Music | **Partially Implemented** | `audio_ops.py mix_voice_and_music` verified, কিন্তু `02_shared_assets/music/` খালি |
| 10 | Voiceover | **Partially Implemented** | `edge-tts 7.4.2` বাস্তব Mode C প্রোজেক্টে সফল (`-14.0 LUFS`), কিন্তু core orchestrator-এ যুক্ত নয় |
| 11 | Bengali Subtitle | **Implemented and Verified** | `subtitle_ops.py` (`Nirmala UI`, `WrapStyle: 0`, HarfBuzz shaping) + real project |
| 12 | English Subtitle | **Implemented and Verified** | `subtitle_ops.py` (`Segoe UI`, `.srt/.vtt/.ass`) |
| 13 | Multilingual Support | **Partially Implemented** | BN, EN, mixed BN+EN verified; অন্য ভাষা বা auto-translation নেই |
| 14 | Aspect Ratio Management | **Implemented and Verified** | `16:9`, `9:16`, `1:1`, `4:5` (`platform_profiles.json`, `video_ops.py`, `timeline_compiler.py`) |
| 15 | Resolution Management | **Partially Implemented** | `1080p` ও `1080p→4K` block verified; genuine native `4K` export **Not Verified** |
| 16 | Video Rendering | **Implemented and Verified** | FFmpeg `9.1`, `h264_nvenc` + `libx264`, `bt709` VUI, `+faststart` |
| 17 | Quality Verification | **Implemented and Verified** | `qc_validator.py` + `quality-reviewer` (`PASS`/`PASS_WITH_NOTES`/`FAIL`) |
| 18 | Error Recovery / Versioning | **Partially Implemented** | `pipeline_state.json` resume + `FAILED` log আছে; auto `_v1/_v2` export নেই |
| 19 | File Management | **Implemented and Verified** | `01_input_immutable/` SHA-256 + `common.py` boundary & immutability guards |
| 20 | Workflow Automation | **Implemented and Verified** | `pipeline_orchestrator.py` ১৪-স্টেট machine + hard approval gates |

*(সঠিক হিসাব: `Implemented and Verified = 13`, `Implemented but Not Verified = 0`, `Partially Implemented = 7`, `Not Implemented = 0`, `Not Applicable = 0` — মোট `20`। তবে উল্লেখযোগ্য missing sub-capabilities যেমন `faster-whisper ASR`, `Workspace MCP`, `Remotion`, `Blender`, `automated AI I2V API` নিচে Part 11-এ আলাদাভাবে তালিকাভুক্ত।)*

---

## PART 10: Complete User Journey (ব্যবহারকারীর ধাপে ধাপে যাত্রা)

| ধাপ | User কী করবেন | Background-এ Agent কী করবে |
| :---: | :--- | :--- |
| 1 | Antigravity Chat খুলে `VIDEO PRODUCTION` workspace select করবেন | `AGENTS.md` ও `GEMINI.md` rules স্বয়ংক্রিয়ভাবে load হয় |
| 2 | Creative Director-এর সাথে বাংলায় কথা বলবেন | `video-director` + `video-production-creative-director` activate হয় |
| 3 | ভিডিওর লক্ষ্য, audience বা idea বলবেন | Idea-first হলে 2–3টি creative direction ও hook প্রস্তাব করে |
| 4 | Script / Footage / Images দেবেন (chat-এ বা `00_input/`-এ) | ফাইল detect করে `01_input_immutable/`-এ copy ও SHA-256 hash নেয় |
| 5 | Mode সম্পর্কে মতামত দেবেন | `detect_mode()` দিয়ে `MODE_A`/`MODE_B`/`MODE_C` শনাক্ত ও ব্যাখ্যা করে |
| 6 | একে একে করা ১টি করে প্রশ্নের উত্তর দেবেন | শুধু অস্পষ্ট বিষয় (যেমন VO ভাষা, platform, duration) বাংলায় জিজ্ঞেস করে |
| 7 | ১৯-পয়েন্ট বাংলা Production Plan পর্যালোচনা করবেন | `script_analyzer`, `media_probe`/`image_analyzer`, `scene_matcher` চালিয়ে plan দেখায় |
| 8 | Plan অনুমোদন করবেন (`approve`) | `pipeline_orchestrator.py approve --stage plan` চালায় |
| 9 | Production চলাকালে অপেক্ষা বা প্রয়োজনীয় Flow clip দেবেন | `timeline_compiler`, `graphics_ops`, `audio_ops`, `subtitle_ops` চালায় |
| 10 | Progress জানতে চাইবেন | `status` command ও `logs/pipeline.log` পড়ে বাংলায় আপডেট দেয় |
| 11 | কোনো error এলে নির্দেশনা দেবেন | কারণ, প্রভাব ও সমাধান বাংলায় জানিয়ে `FAILED` state থেকে resume করে |
| 12 | Preview ভিডিও ও QC রিপোর্ট দেখবেন | `qc_validator.py` + `quality-reviewer` (`read_file`) চালিয়ে বাংলায় রিপোর্ট দেয় |
| 13 | Final approval দিয়ে export নেবেন | `approve --stage final` → `export_engine.py` → `10_exports/` ও `12_manifests/` |

**বাস্তব বাংলা কথোপকথনের উদাহরণ:**
- *User:* *"আমার কাছে ৩টি প্রোডাক্ট ছবি আর একটি বাংলা স্ক্রিপ্ট আছে। Facebook Reels বানাতে চাই।"*
- *Agent:* *"আমি `00_input/`-এর ছবি ও স্ক্রিপ্ট পরীক্ষা করেছি (`image_analyzer.py`, `script_analyzer.py`)। যেহেতু ভিডিও ফুটেজ নেই, তাই **`MODE_B`** এবং `facebook_reels` Blueprint (`reels_shorts_9x16_1080p`, `crisp_commercial`, `safe_vertical_9x16`) প্রস্তাব করছি। প্রথম ২ সেকেন্ডে strong visual hook রাখা যাবে। একটি প্রশ্ন: ভিডিওর **Voiceover** কি আপনার রেকর্ড করা হবে, নাকি `edge-tts` বাংলা কণ্ঠ (`bn-BD-NabanitaNeural`) ব্যবহার করতে চান?"*

---

## PART 11: System Limitations and Missing Capabilities

| # | Problem | Evidence | Impact | Possible Solution | Priority |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 1 | **Documentation Drift (`edge-tts`)** | `edge-tts 7.4.2` Conda env-এ আছে এবং বাস্তব Mode C-তে ব্যবহৃত হয়েছে, কিন্তু `AGENTS.md`, `GEMINI.md`, `studio.py`, `requirements.txt` বলছে TTS নেই | বিভ্রান্তিকর capability reporting | Docs ও `studio.py` আপডেট করে `edge-tts` এর privacy/online সীমাবদ্ধতা উল্লেখ | **High** |
| 2 | **No Automatic Versioning (`_v1/_v2`)** | `pipeline_orchestrator.py` প্রতিবার `<id>_preview.mp4` ও `<id>_final.mp4` লেখে | পূর্বের approved export overwrite হওয়ার ঝুঁকি | `--version` flag বা `revise` command ও auto-increment naming যোগ | **High** |
| 3 | **Keyword-Only Scene Matching** | `scene_matcher.py` কেবল filename/keyword score করে; semantic visual AI নেই | বাস্তব ফুটেজ/ছবির ক্ষেত্রে low-confidence (`5/7` shot `pookie_mart`-এ) | Multimodal `read_file` tagging step বা approved local embedding/CLIP | **High** |
| 4 | **No Automated ASR (`faster-whisper`)** | Conda env-এ `faster-whisper` নেই | Voiceover থেকে auto word-level subtitle timestamp সম্ভব নয় | আলাদা approval নিয়ে local `faster-whisper` (`small`/`medium` int8) | **High** |
| 5 | **No Automated AI Video Generation API** | কোনো local I2V model নেই (6GB VRAM সীমা), paid API নিষিদ্ধ | প্রতিটি AI ক্লিপ ম্যানুয়ালি Google Flow থেকে আনতে হয় | বর্তমান manual handoff বজায় রাখা (বা future user-approved API) | **Medium** |
| 6 | **Empty Shared Asset Library (`02_shared_assets/`)** | `music/`, `sound_effects/`, `fonts/`, `brand_assets/` সব খালি (`0` ফাইল) | প্রতি প্রোজেক্টে আলাদা asset খুঁজতে হয় | Licensed music/SFX, brand logo ও custom LUTs দিয়ে পূর্ণ করা | **Medium** |
| 7 | **No Workspace MCP Server / Hooks** | `.agents/plugins/` ও `.agents/hooks/` খালি | Agent-level `PreToolUse` immutability block নেই (কেবল Python guard) | হালকা `PreToolUse` hook (`.agents/hooks.json`) যোগ করা | **Medium** |
| 8 | **Ad-Hoc Integration Outside Orchestrator** | `pookie_mart` প্রোজেক্টে `generate_vo_segments.py` ও `run_qc_and_manifest.py` আলাদাভাবে চালানো হয়েছে | Real Mode C flow পুরোপুরি repeatable নয় | Optional VO/Flow-clip ingest stage মূল `pipeline_orchestrator.py`-তে যুক্ত | **Medium** |
| 9 | **Template Folder Naming Inconsistency** | `03_templates/projects/01..05` (8-folder layout) বনাম `06_hybrid` ও `pipeline_orchestrator.py` (13-folder layout) | নতুন ব্যবহারকারীর বিভ্রান্তি | সব template-কে একক layout-এ standardize করা | **Low** |
| 10 | **No `xfade`/J-L-Cut in `timeline_compiler.py` ও Untested Native 4K** | `timeline_compiler.py` `concat` hard-cut করে; real 4K fixture টেস্ট হয়নি | Cinematic transition সীমিত ও native 4K path unverified | `xfade` chunk compiler + ১টি real 4K clip দিয়ে টেস্ট | **Medium** |

*(এছাড়াও: `Remotion`/`Blender` অনুপস্থিত, `image-generator` HTTP 429 quota limit, Conda `USER_SITE` leakage (`python-docx`/`openpyxl` ইত্যাদি), এবং `speech-pace`/`noise-floor`/`emotion` analysis অনুপস্থিত।)*

---

## PART 12: Future Improvement Roadmap (Existing vs Proposed স্পষ্টভাবে আলাদা)

| Phase | Proposed Improvement | Existing Component Reused | Required New Tool / Skill / MCP |
| :--- | :--- | :--- | :--- |
| **Phase 1: Essential Stabilization** | (1) `edge-tts` documentation drift ঠিক করা, (2) Automatic `_v1/_v2/_v3` versioning ও `revise` command, (3) `.agents/hooks.json` `PreToolUse` immutability hook, (4) `02_shared_assets/` populate ও template naming unify | `AGENTS.md`, `GEMINI.md`, `pipeline_orchestrator.py`, `studio.py`, `common.py` | নতুন কোনো paid tool নয়; শুধু existing Python ও native hooks |
| **Phase 2: Advanced AI Capabilities** | (1) Local `faster-whisper` ASR (`08_tools/models/`), (2) Multimodal scene tagging (`read_file` → JSON), (3) Audio noise-floor / speech-pace diagnostics | `subtitle_ops.py`, `audio_ops.py`, `scene_matcher.py` | User-approved `faster-whisper` + `onnxruntime` (local 6GB VRAM) |
| **Phase 3: Advanced Video Production** | (1) `timeline_compiler.py`-তে `xfade`/J-L-cut, (2) `pipeline_orchestrator.py`-তে native Flow clip ingest ও approved VO stage, (3) Genuine `4K` test verification, (4) Optional `Remotion` motion graphics | `timeline_compiler.py`, `graphics_ops.py`, `export_engine.py`, `qc_validator.py` | Optional workspace-local `Remotion` (`07_scripts/motion_graphics/`) |
| **Phase 4: Professional System** | (1) Optional read-only local MCP wrapper (`.agents/plugins/videoprod-mcp/`), (2) Automated thumbnail compositor script, (3) Reusable multi-brand campaign templates | সব `13` agent, `29` skill ও `03_templates/` | Optional local stdio MCP server (`mcp` SDK) |

---

## PART 13: Final Architecture Diagrams (Mermaid)

### 1. Overall System Architecture
```mermaid
flowchart TD
    U["User (Antigravity Chat)"] --> AG["video-director (Main Agent)"]
    R["AGENTS.md + GEMINI.md"] --> AG
    AG --> S["29 Workspace Skills (.agents/skills/)"]
    AG --> SUB["12 Specialist Sub-Agents (.agents/agents/)"]
    AG --> PO["pipeline_orchestrator.py"]
    PO --> PY["18 Python Modules (Conda: video-production 3.13.7)"]
    PY --> FF["Portable FFmpeg / FFprobe 9.1 (NVENC + libx264 + libass)"]
    PY --> CFG["03_templates/ + studio_config.json"]
    IN["01_input_immutable/ (SHA-256)"] --> PO
    FF --> OUT["09_previews/ + 10_exports/ + 11_qc/ + 12_manifests/"]
```

### 2. Agent Communication Architecture
```mermaid
flowchart LR
    VD["video-director"] -->|"invoke_subagent"| FA["footage-analysis-agent"]
    VD -->|"invoke_subagent"| IC["image-composition-agent"]
    VD -->|"invoke_subagent"| SW["script-writer"]
    FA --> VSB["visual-storyboard-agent"]
    IC --> VSB
    SW --> VSB
    VSB --> IA["image-animator-agent"]
    VSB --> VE["video-editor"]
    IA --> VE
    SW --> VO["voiceover-agent"]
    VO --> AE["audio-engineer"]
    AE --> VE
    MD["motion-designer"] --> VE
    VD --> SMA["social-media-adaptation-agent"]
    SMA --> VE
    SMA --> TD["thumbnail-designer-agent"]
    VE --> QR["quality-reviewer (Read-Only Gate)"]
    TD --> QR
    QR -->|"PASS / FAIL"| VD
```

### 3. Skills and MCP Integration
```mermaid
flowchart LR
    CD["video-production-creative-director"] --> CORE["12 Core Skills"]
    CD --> MB["7 Mode B Skills"]
    CD --> MA["4 Mode A Skills"]
    CD --> PL["5 Ref & Platform Skills"]
    CORE --> NAT["Native Tools (read_file, image-generator, browser, search_web)"]
    MB --> CLI["Workspace CLI (Python + FFmpeg)"]
    MA --> CLI
    WS_MCP["Workspace MCP (.agents/plugins/): NONE (0)"] -.->|"Not Configured"| CLI
```

### 4. Mode A Workflow (Footage + Script)
```mermaid
flowchart LR
    A1["raw_videos + script"] --> A2["init + SHA-256"]
    A2 --> A3["media_probe + scene_detector + script_analyzer"]
    A3 --> A4["scene_matcher -> storyboard.json"]
    A4 --> A5{"approve --stage plan"}
    A5 --> A6["timeline_compiler + graphics + audio + subs"]
    A6 --> A7["preview + qc_validator"]
    A7 --> A8{"approve --stage final"}
    A8 --> A9["export_engine -> MP4 + manifest"]
```

### 5. Mode B Workflow (Script + Images)
```mermaid
flowchart LR
    B1["images + script"] --> B2["init + SHA-256"]
    B2 --> B3["image_analyzer + script_analyzer"]
    B3 --> B4["scene_matcher + flow-prompts"]
    B4 --> B5{"approve --stage plan"}
    B5 --> B6["Ken Burns / 2.5D / pad_blur (+ manual Flow)"]
    B6 --> B7["audio + graphics + subs -> preview + QC"]
    B7 --> B8{"approve --stage final"}
    B8 --> B9["export_engine -> MP4 + manifest"]
```

### 6. Mode C Workflow (Hybrid Production)
```mermaid
flowchart LR
    C1["raw_videos + images + script (+ Flow clips)"] --> C2["init + SHA-256"]
    C2 --> C3["media_probe + scene_detector + image_analyzer + script_analyzer"]
    C3 --> C4["scene_matcher (Best Source Per Scene)"]
    C4 --> C5{"approve --stage plan"}
    C5 --> C6["timeline_compiler (Unified Video + Image + Graphics + Audio + Subs)"]
    C6 --> C7["preview + qc_validator + quality-reviewer"]
    C7 --> C8{"approve --stage final"}
    C8 --> C9["export_engine -> MP4 + manifest"]
```

### 7. Python Pipeline Dependency Diagram
```mermaid
flowchart TD
    PO["pipeline_orchestrator.py"] --> SA["script_analyzer.py"]
    PO --> SM["scene_matcher.py"]
    PO --> MP["media_probe.py"]
    PO --> IA["image_analyzer.py"]
    PO --> SD["scene_detector.py"]
    PO --> IVO["image_video_ops.py"]
    PO --> AO["audio_ops.py"]
    PO --> TC["timeline_compiler.py"]
    PO --> EE["export_engine.py"]
    PO --> QC["qc_validator.py"]
    TC --> GO["graphics_ops.py"]
    TC --> SO["subtitle_ops.py"]
    TC --> IVO
    TC --> MP
    QC --> AO
    QC --> MP
    EE --> MP
    SA & SM & MP & IA & SD & IVO & AO & TC & GO & SO & EE & QC & PO --> CM["common.py"]
```

### 8. Complete Video Production Lifecycle (14-State Machine)
```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> INPUT_VALIDATED
    INPUT_VALIDATED --> ANALYZED
    ANALYZED --> STORYBOARD_READY
    STORYBOARD_READY --> APPROVAL_PENDING
    APPROVAL_PENDING --> APPROVED : approve --stage plan
    APPROVED --> TIMELINE_READY
    TIMELINE_READY --> EDITING
    EDITING --> PREVIEW_READY
    PREVIEW_READY --> QC_RUNNING
    QC_RUNNING --> QC_PASSED
    QC_RUNNING --> FAILED
    QC_PASSED --> FINAL_APPROVAL_PENDING
    FINAL_APPROVAL_PENDING --> EXPORTED : approve --stage final
    EXPORTED --> [*]
```

---

## PART 14: Technical Glossary & Master Summary Table

### 14.1 Technical Glossary (ইংরেজি টার্ম → সহজ বাংলা ব্যাখ্যা)
- **Agent:** নির্দিষ্ট ভূমিকা, নির্দেশনা ও tool-সহ স্বায়ত্তশাসিত AI কর্মী।
- **API (Application Programming Interface):** একটি সফটওয়্যার থেকে অন্য সফটওয়্যার বা cloud service-এ সংযোগের মাধ্যম।
- **ASR (Automatic Speech Recognition):** মানুষের কথা শুনে স্বয়ংক্রিয়ভাবে টেক্সট/সাবটাইটেল তৈরি করা (যেমন `faster-whisper`)।
- **CFR / VFR:** `CFR` (Constant Frame Rate) = প্রতি সেকেন্ডে সমান সংখ্যক frame; `VFR` (Variable) = ওঠানামা করা frame rate (sync drift সৃষ্টি করে)।
- **EBU R128 / LUFS / dBTP:** ভিডিওর আওয়াজ মাপার আন্তর্জাতিক মান (`-14.0 LUFS` = social/YouTube target; `<= -1.0 dBTP` = clipping-মুক্ত peak)।
- **FFmpeg / FFprobe:** ভিডিও/অডিও encoding, mixing, subtitle burn-in ও metadata পরীক্ষা করার শক্তিশালী open-source CLI tool।
- **HarfBuzz / `libass`:** `.ass` সাবটাইটেল ও বাংলা যুক্তাক্ষর সঠিকভাবে আকার দিয়ে ভিডিওতে বসানোর rendering engine।
- **Immutability / SHA-256:** মূল ইনপুট ফাইল অপরিবর্তিত রাখা ও ফাইলটির ডিজিটাল fingerprint (`SHA-256` hash) মিলিয়ে তা যাচাই করা।
- **LLM (Large Language Model):** বড় ভাষার মডেল যা নির্দেশনা বুঝে লেখা, পরিকল্পনা ও যুক্তি তৈরি করে।
- **MCP (Model Context Protocol):** AI Agent-কে বাইরের tool ও ডেটার সাথে যুক্ত করার open protocol।
- **NVENC / `libx264`:** `NVENC` = NVIDIA GPU hardware encoder (দ্রুত); `libx264` = CPU software fallback encoder।
- **Pipeline / Orchestrator:** ধাপে ধাপে স্বয়ংক্রিয় কাজের শৃঙ্খল এবং তার কেন্দ্রীয় নিয়ন্ত্রক script।
- **Rendering:** Timeline, ছবি, ভিডিও, graphics, audio ও subtitle একত্র করে চূড়ান্ত MP4 ফাইল তৈরি করা।
- **Skill:** Antigravity-এর reusable নির্দেশিকা প্যাকেজ (`SKILL.md`), যা প্রয়োজনে লোড হয়।
- **TTS (Text-to-Speech):** লিখিত টেক্সট থেকে কৃত্রিম কণ্ঠস্বর (voiceover) তৈরি করা (যেমন `edge-tts`)।

### 14.2 Master Summary Table

| Component | Total Found | Verified | Partially Implemented | Missing |
| :--- | ---: | ---: | ---: | ---: |
| **Skills** (`.agents/skills/`) | **29** | 29 | 0 *(কিছু Skill-এর optional tool missing)* | 0 *(core library complete)* |
| **MCP Servers** (Workspace `.agents/plugins/`) | **0** | 0 | 0 | 1 *(optional future local MCP)* |
| **AI Agents** (`.agents/agents/`) | **13** | 13 | 0 | 0 *(core roster complete)* |
| **Tools** *(Local/Native Core + `edge-tts` + Manual Flow)* | **15** | 13 | 1 *(FFplay present, not tested)* | 5 *(`faster-whisper`, `Remotion`, `Blender`, local I2V, ONNX depth)* |
| **AI Models** *(Active Local/Included/Free)* | **4** | 3 | 1 *(Google Flow: manual web, version unrecorded)* | 7 *(`Whisper`, embeddings, local diffusion, paid APIs)* |
| **Production Features** *(Part 9: 20 categories)* | **20** | 13 | 7 | 0 *(sub-gaps listed in Part 11)* |

*(উল্লেখ্য: Session-level 2টি external global MCP (`context7_context7`, `rea`) workspace-এর অংশ নয় বলে `0` হিসেবে গণনা করা হয়েছে।)*

---

## Overall Readiness Assessment

**বর্তমান স্ট্যাটাস: `PRODUCTION READY FOR CONTROLLED 1080p MODE A / B / C PRODUCTIONS (WITH KNOWN DOCUMENTED LIMITS)`**
- Real-world Mode C Hybrid প্রোজেক্ট (`20261220_pookie_mart_newborn_winter_care`) ইতোমধ্যেই `1080×1920 @ 25fps`, `-14.0 LUFS / -1.0 dBTP`, বাংলা HarfBuzz typography, এবং `5/5` SHA-256 immutability সহ **`PASS_WITH_NOTES`** মানদণ্ডে তৈরি হয়েছে।
- পরবর্তী সর্বোচ্চ অগ্রাধিকারের কাজগুলো হলো: (১) `edge-tts` documentation drift ঠিক করা, (২) স্বয়ংক্রিয় `_v1/_v2` export versioning ও `revise` command, এবং (৩) প্রয়োজন ও অনুমোদন সাপেক্ষে local `faster-whisper` ASR ও semantic scene tagging যুক্ত করা।
