# Verified Modes, Blueprints, Presets & Real Tool Capabilities

All recommendations MUST come strictly from these actual workspace definitions. Never invent unavailable Modes, Blueprints, or Presets.

## 1. Existing Production Modes (`pipeline_orchestrator.py`)

| Mode | Triggered By (Deterministic) | Real Capabilities | Key Limitations |
| :--- | :--- | :--- | :--- |
| **`MODE_A`** *(Footage-Based)* | Raw video + script | `media_probe.py` metadata/VFR/4K check, OpenCV `scene_detector.py`, `script_analyzer.py`, `scene_matcher.py`, trimming/joining/reframing, Rec.709 color preset, `graphics_ops.py`, `audio_ops.py` mix/sync/LUFS, `subtitle_ops.py`, `qc_validator.py`. | `scene_matcher.py` is keyword-based (review low-confidence flags). No ASR (`faster-whisper`). |
| **`MODE_B`** *(Image-Based)* | Images + script | `image_analyzer.py` (EXIF, sharpness, focal point, 4K headroom), `image_video_ops.py` Ken Burns & basic 2.5D parallax, zero-upscale `pad_blur` fallback, manual Google Flow prompt sheet (`google_flow_prompts.md`), graphics/audio/subtitles/QC. | No automated AI I2V API; Ken Burns & basic 2.5D parallax are NOT equal to genuine AI-generated motion. |
| **`MODE_C`** *(Hybrid)* | Raw video + images + script | Dual footage + image analysis, unified best-source scoring per scene in `scene_matcher.py`, single canonical `timeline.json` in `timeline_compiler.py`, logo/graphics/audio/subtitles/QC. | Same keyword-matching & manual-Google-Flow limits; real-world 4K noisy footage not yet tested. |

*(Project template dirs: `03_templates/projects/01_footage_based/`, `02_image_based/`, `03_promotional_video/`, `04_youtube_long_form/`, `05_reels_and_shorts/`, `06_hybrid/`. Active project dirs: `01_projects/mode_a_footage/`, `mode_b_image/`, `mode_c_hybrid/`.)*

## 2. Actual Platform Blueprints (`03_templates/content_blueprints/platform_blueprints.json`)

| Blueprint ID | Primary Profile Ref | Aspect | Hook Window | Burned-In Subs | Default Color Preset | Default Subtitle Style |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `youtube_long_form` | `youtube_long_16x9_1080p` *(alt 4K: `youtube_long_16x9_4k`)* | `16:9` | `0–15 s` | `false` *(sidecar `.srt`/`.vtt`)* | `neutral_clean` | `clean_16x9` |
| `youtube_shorts` | `reels_shorts_9x16_1080p` | `9:16` | `0–2 s` | `true` *(+ sidecar)* | `crisp_commercial` | `safe_vertical_9x16` |
| `facebook_video` | `facebook_feed_4x5_1080p` *(alt: `social_square_1x1_1080p`, `youtube_long_16x9_1080p`)* | `4:5` | `0–3 s` *(sound-off first)* | `true` *(+ sidecar)* | `neutral_clean` | `feed_4x5_1x1` |
| `facebook_reels` | `reels_shorts_9x16_1080p` | `9:16` | `0–2 s` *(sound-off first)* | `true` *(+ sidecar)* | `crisp_commercial` | `safe_vertical_9x16` |
| `instagram_reels` | `reels_shorts_9x16_1080p` | `9:16` | `0–2 s` | `true` *(+ sidecar)* | `warm_cinematic` | `safe_vertical_9x16` |
| `commercial_promo` | `youtube_long_16x9_1080p` *(alt: `9x16`, `4x5`, `1x1`)* | `16:9` | `0–3 s` *(CTA >= 2.5 s)* | `false` *(+ sidecar)* | `crisp_commercial` | `clean_16x9` |

## 3. Actual Export Profiles (`03_templates/export_profiles/platform_profiles.json`)

- `youtube_long_16x9_1080p` (`1920x1080`, `16:9`, `CRF 17` / `NVENC CQ 19`, `maxrate 16M`, `AAC 320k`, `-14 LUFS`)
- `youtube_long_16x9_4k` (`3840x2160`, `16:9`, **`requires_genuine_4k: true`**, `maxrate 45M`, `AAC 320k`, `-14 LUFS`)
- `reels_shorts_9x16_1080p` (`1080x1920`, `9:16`, `CRF 18` / `CQ 20`, `maxrate 12M`, `AAC 256k`, safe zone `top 220 / bottom 420 / left 60 / right 180`)
- `facebook_feed_4x5_1080p` (`1080x1350`, `4:5`, `CRF 18` / `CQ 20`, `maxrate 10M`, `AAC 192k`, safe zone `top/bottom 108 / left/right 86`)
- `social_square_1x1_1080p` (`1080x1080`, `1:1`, `CRF 18` / `CQ 20`, `maxrate 10M`, `AAC 192k`, safe zone `86 px` all sides)

## 4. Actual Color Presets (`03_templates/color_presets/color_presets.json`)

- `neutral_clean` — Balanced Rec.709 broadcast baseline (`contrast=1.03, saturation=1.02`)
- `warm_cinematic` — Subtle warm highlight / cool shadow roll-off
- `crisp_commercial` — Punchy product/brand-faithful commercial look
- `documentary_soft` — Restrained natural documentary tone

## 5. Actual Subtitle Styles (`03_templates/subtitle_styles/subtitle_styles.json`)

- `clean_16x9` — `Segoe UI` (EN) / `Nirmala UI` (BN), `52 px`, `wrap_style: 0`, `margins 192/192/96`
- `safe_vertical_9x16` — `Segoe UI` (EN) / `Nirmala UI` (BN), `52 px`, `wrap_style: 0`, `margins 70/190/440`
- `feed_4x5_1x1` — `Segoe UI` (EN) / `Nirmala UI` (BN), `48 px`, `wrap_style: 0`, `margins 90/90/130`

## 6. Verified Capabilities vs. Unavailable Features

| Capability | Actual Status | What to Tell User (in Bengali) |
| :--- | :--- | :--- |
| Script parsing (EN & BN) | **Available** (`script_analyzer.py`) | বাংলা ও ইংরেজি স্ক্রিপ্ট বিশ্লেষণ, scene split ও আনুমানিক সময় বের করা যাবে। |
| Image dimensions/sharpness/focal/4K headroom | **Available** (`image_analyzer.py` + `read_file`) | Resolution, sharpness, focal point ও 4K headroom যাচাই করা যাবে। |
| Video metadata, VFR, cuts | **Available** (`media_probe.py`, `scene_detector.py`, `ffprobe`) | Resolution, FPS, VFR, color tags ও scene cut পাওয়া যাবে। |
| Audio loudness & FFT sync | **Available** (`audio_ops.py`, `ebur128`, `loudnorm`) | Loudness (`LUFS`), True Peak ও dual-system audio sync মাপা/ঠিক করা যাবে। |
| `faster-whisper` / Auto ASR | **Not Installed** | স্বয়ংক্রিয় speech-to-text এখনো install নেই; স্ক্রিপ্ট/ম্যানুয়াল টাইমিং ব্যবহার করতে হবে। |
| Speech-pace, noise-floor, emotion analysis | **Not Implemented** | ভয়েসের আবেগ, speaking pace বা স্বয়ংক্রিয় noise-floor classification এখনো নেই। |
| Semantic visual understanding (automated matching) | **Limited** | `scene_matcher.py` keyword-ভিত্তিক; তবে `read_file` দিয়ে সীমিত visual inspection করা যায়। |
| TTS / `Remotion` / `Blender` / MCP | **Not Installed / Deferred** | User-recorded VO এবং Pillow+FFmpeg/`libass` ব্যবহার করা হবে; paid API নিষিদ্ধ। |
