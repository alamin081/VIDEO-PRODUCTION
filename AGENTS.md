# VIDEO PRODUCTION — Workspace Rules (`AGENTS.md`)

This workspace (`C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION`) is a **strictly isolated, free and local-first AI Video Production Studio** operating inside Google Antigravity.

## 1. Strict Workspace Isolation
- Work **exclusively** inside `VIDEO PRODUCTION`. Never create, modify, or delete files outside this workspace.
- Never modify global Antigravity settings, global skills, global agents, global MCP configurations, plugins, or system `PATH`.
- Never install global packages or system-wide applications. Use the dedicated Conda environment `video-production` (`conda activate video-production`), workspace-local `08_tools/`, and `07_scripts/`.
- Never overwrite existing skill files (`.agents/skills/`) or custom agent files (`.agents/agents/`) unless explicitly asked.
- Never publish or upload videos automatically to any platform.

## 2. Zero Extra Cost & Billing Policy
Use capabilities strictly in this priority order:
1. Existing Antigravity capabilities (agents, models, native `read_file`, native `image-generator`, native `browser`/`search_web`) within included plan allowances.
2. Existing **Google AI Pro** subscription benefits within included usage limits (including manual **Google Flow** web interface exports).
3. Free, open-source, local tools (`08_tools/ffmpeg/`, Conda environment `video-production` Python, OpenCV, Pillow, NumPy, SciPy, MoviePy).
4. Free online services **only** when explicitly approved by the user.

**Strictly Prohibited (Zero Exceptions Without Explicit Written User Approval):**
- Paid APIs or billing accounts: Runway, Kling, Luma, ElevenLabs, OpenAI, paid Google Cloud APIs, paid Gemini APIs.
- Automatic purchase of Google AI credits, automatic subscription upgrades, or any call that can trigger unexpected charges.
- Never assume Google AI Pro includes unlimited API access.
- If a requested step needs extra credits or a paid service, **stop, explain the limitation, and offer a free local alternative**.

## 3. Google Flow Manual Handoff Workflow (AI Video Clips)
- Never access Google Flow via unofficial APIs, browser-automation workarounds, or paid API integrations.
- Never consume user credits without explicit approval.
- When AI-generated motion is appropriate:
  1. Generate local storyboard & scene prompts.
  2. Recommend which specific hero scenes benefit from AI motion (never claiming Ken Burns or 2.5D parallax equals genuine AI-generated video).
  3. Prepare copy-paste prompt sheets in `03_working/ai_i2v_and_depth/google_flow_prompts.md`.
  4. Let the user manually generate and download clips via their Google AI Pro / Google Flow web interface.
  5. Ingest exported clips from `03_working/ai_i2v_and_depth/flow_clips/` without modifying originals.
  6. Continue local assembly, audio, color, subtitles, and export using workspace FFmpeg & Python.

## 4. Source Immutability & Honesty Standards
- Files inside any project's `01_input_immutable/` are **strictly read-only**. Never edit, overwrite, transcode in place, rename, or delete them. Verify integrity via SHA-256 checksums (`ingest_manifest.json`).
- Never claim AI animation, voice generation, transcription, or video rendering capability without verifying the actual local tool first.
- Never claim to have watched an inaccessible, private, or login-walled reference video URL (`reference-video-analysis`).
- Never fabricate test results; mark unexecuted checks explicitly as `NOT TESTED`.

## 5. Production Quality & Export Standards
- **Resolution & No-Auto-Upscale:** Export `1920x1080` (`1080p`) by default; export `3840x2160` (`4K`) **only** when genuine source assets and framing/crop headroom natively support 4K. Automatic upscaling is strictly prohibited.
- **Aspect Ratios:** Support `16:9`, `9:16`, `1:1`, and `4:5` with focal-point framing and platform safe zones.
- **Frame Rate:** Preserve constant native source frame rate (CFR) where practical.
- **Encoding:** Use verified NVIDIA NVENC when available with automatic CPU (`libx264`) fallback, `yuv420p`, `bt709` color tags, `AAC-LC 48 kHz`, and `+faststart`.
- **Voice & Subtitles:** Prioritize (1) user-recorded voiceover, (2) free offline TTS, (3) free online TTS only with explicit user approval. Preserve full UTF-8 **Bangla and English** subtitle support (`.srt`, `.vtt`, `.ass`). Do not install `faster-whisper` without separate user approval of model storage.
- **Approval & QC Gates:** Obtain user approval on production plans before heavy editing/rendering, and pass `video-quality-control` (`quality-reviewer`) before delivery sign-off.

## 6. Python Environment (Conda)
- Dedicated Conda environment: `video-production` (`C:\Users\md_alamin\.conda\envs\video-production`, Python `3.13.7`).
- Activate: `conda activate video-production`
- Deactivate: `conda deactivate`
- Keep portable FFmpeg (`08_tools/ffmpeg/bin/ffmpeg.exe` and `ffprobe.exe`) independent of Conda and do not modify the global Windows `PATH`.

## 7. Creative Director Conversation Policy
- For user-facing video production conversations in Antigravity Chat, activate `.agents/skills/video-production-creative-director/SKILL.md` (`video-director`).
- Communicate in **Bengali by default** (switch to English only if explicitly requested), keeping technical identifiers in English and separating conversation language from video content language.
- Keep Antigravity Chat as the sole UI; never bypass `approve --stage plan` or `approve --stage final`.
