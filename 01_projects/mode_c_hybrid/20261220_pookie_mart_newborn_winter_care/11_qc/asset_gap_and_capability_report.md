# Asset Gap & Local Capability Audit Report

- **Project ID:** `20261220_pookie_mart_newborn_winter_care`
- **Audit Date:** `2026-12-20`
- **Current Pipeline State:** `APPROVED` (Plan approved; `MODE_B` detected because no `.mp4` exists in `01_input_immutable/raw_videos/`)

## 1. Existing Verified Assets
| Asset | Location | Native Spec | Status |
| :--- | :--- | :--- | :--- |
| `pookie_mart_bd_logo.jpg` | `01_input_immutable/brand_overrides/` | `1254×1254`, `1:1`, RGB, Sharpness `396.89` | `READY` (Circular alpha PNG created) |
| `SH001_opening.jpg` | `01_input_immutable/images_and_photos/` | `756×1344`, `9:16`, RGB, Sharpness `285.78` | `READY` (720p no-upscale safe) |
| `SH001_alt_upright.jpg` | `01_input_immutable/images_and_photos/` | `756×1344`, `9:16`, RGB, Sharpness `289.19` | `READY` (720p no-upscale safe) |
| `SH002A_clothing_layers.jpg` | `01_input_immutable/images_and_photos/` | `756×1344`, `9:16`, RGB, Sharpness `178.46` | `READY` (720p no-upscale safe) |
| `SH006B_end_card.png` / `_720p.png` | `06_working/graphics/` | `1080×1920` & `720×1280` (FFmpeg `libass`/HarfBuzz) | `READY` |
| `newborn_winter_care_bn.{srt,vtt,ass}` | `08_subtitles/` | UTF-8 Bengali full 75s storytelling script | `READY` |
| `script_locked.md` / `script_vo_clean.txt` | `01_input_immutable/scripts/` & `00_input/scripts/` | Full Bengali awareness script | `READY` |

## 2. Missing Assets (Cannot Be Fabricated)
### Missing Still Images (8 shots — blocked by `image-generator` HTTP 429 quota)
- `SH002B_neck_check.jpg` (Scene 2: Checking warmth at neck/chest, indoor cap removed)
- `SH003A_safe_sleep.jpg` (Scene 3: Safe sleep flat on back in wooden crib)
- `SH003B_clear_crib.jpg` (Scene 3: Overhead clear crib free of pillows/toys/loose blankets)
- `SH004A_bath_elbow_test.jpg` (Scene 4: Lukewarm water elbow test, no fire/heater)
- `SH004B_dry_skincare.jpg` (Scene 4: Towel drying & gentle unbranded moisturizer)
- `SH005A_thermometer_check.jpg` (Scene 5: Calm axillary digital thermometer check)
- `SH005B_doctor_call.jpg` (Scene 5: Father speaking calmly with doctor)
- `SH006A_parents_ending.jpg` (Scene 6: Mother & father cradling newborn together)

### Missing Hero Video Clips (3 clips — no local AI I2V model & user declined Google Flow)
- `SH001.mp4`, `SH003A.mp4`, `SH006A.mp4`

## 3. Verified Local Tool & Model Capabilities
- **Available Locally:** Conda `video-production` (Python `3.13.7`), `pillow==11.3.0` (`raqm: False`), `numpy==2.5.5`, `opencv-python-headless==5.1.0.95`, `scipy==1.18.1`, `moviepy==2.2.1`, portable `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` (`9.1`), NVIDIA RTX 4050 `h264_nvenc` + `libx264` CPU fallback, `libass`/HarfBuzz (`Nirmala UI` Bengali shaping), `image_video_ops.py` (sub-pixel Ken Burns & basic 2.5D parallax).
- **Unavailable Locally (Honestly Reported):**
  - Local AI image-generation models (Stable Diffusion / FLUX / ComfyUI) — **NOT INSTALLED**
  - Local AI image-to-video / text-to-video models (SVD / Wan / AnimateDiff / CogVideo) — **NOT INSTALLED**
  - Antigravity native `image-generator` — **TEMPORARILY QUOTA EXHAUSTED** (`RESOURCE_EXHAUSTED`, HTTP 429; reset reported as **~4h 45m**)
  - TTS engines / `faster-whisper` ASR / `Remotion` / `Blender` — **NOT INSTALLED**

## 4. What Was Delivered Without Fake/Placeholder Clips
- Partial Silent Master Preview (`09_previews/20261220_pookie_mart_newborn_winter_care_partial_preview_v1.mp4`, `720×1280`, `30 fps CFR`, `~24.8s`, `bt709`, `48 kHz` silent stereo AAC) using **strictly real verified assets only** (`SH001_opening.jpg`, `SH002A_clothing_layers.jpg`, `SH001_alt_upright.jpg`, `SH006B_end_card_720p.png`).
- Full 75s `MODE_C` / `MODE_B` final assembly is **HOLD / BLOCKED** until the 8 missing stills are generated after `image-generator` quota reset.
