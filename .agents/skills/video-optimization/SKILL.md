---
name: video-optimization
description: >-
  Use this skill to encode, transcode, and package platform-specific final
  exports (16:9, 9:16, 1:1, 4:5) with optimal codecs, bitrates, Rec.709 color
  tags, web faststart, and strict no-auto-upscaling enforcement.
---

# Video Optimization

## Purpose and Responsibilities

`video-optimization` handles final technical encoding and delivery packaging from the graded, mastered timeline into clean master archives and platform-optimized deliverables for YouTube, Facebook, Instagram, commercial ads, and web distribution.

Responsibilities:
- Enforce the workspace resolution invariant: **4K only when genuine source assets and production workflow qualify; otherwise 1080p; zero automatic upscaling**.
- Preserve constant native frame rate (CFR) without frame blending or judder.
- Configure codec profiles (`H.264 High` / `H.265 Main`, `AAC-LC 48 kHz`), bitrate/CRF targets, GOP/keyframe cadence, Rec.709 metadata, and MP4 `faststart` atom placement per target platform.
- Produce complete machine-readable `export_manifest.json` records with SHA-256 hashes and verified `ffprobe` telemetry for every output file.

## Supported Input Formats

- Graded visual master (`03_working/color/graded_master.mov`) or locked timeline render.
- Mastered stereo audio (`03_working/audio/master_mix.wav`, `48 kHz / 24-bit`).
- Subtitle files (`05_subtitles/*.srt`, `*.vtt`, `*.ass`).
- Export profile presets (`03_templates/export_profiles/`) and intake eligibility report (`01_input_immutable/ingest_manifest.json`).

## Required Tools

Verify tool availability before executing any encode.

- **Verified Native Antigravity Tools:** `read_file`, `write_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` (supports `libx264`, `libx265`, and optional NVIDIA RTX 4050 `h264_nvenc`/`hevc_nvenc`).
  - **If FFmpeg is missing:** Emit the exact encoding specification (`export_plan.json`) and command list, report `BLOCKED: workspace FFmpeg unavailable`, and do not claim rendered exports.

## Step-by-Step Execution Workflow

1. **Pre-Export Resolution & FPS Gate**
   - Read `01_input_immutable/ingest_manifest.json` (`eligible_for_4k`, `master_fps`).
   - Hard-reject any requested export resolution larger than the verified native master resolution (no automatic upscaling).
2. **Master Archive Render**
   - Produce a clean (no burned-in captions), high-quality archive master in `07_final_exports/master/` (`H.264 CRF 14` or `ProRes 422 HQ` + `PCM 24-bit` or `AAC 320 kbps`) so future platform re-encodes never re-compress a low-bitrate social file.
3. **Platform-Specific Encoding**
   - Encode each required deliverable (using `libx264` CRF/2-pass for maximum quality-per-bit on final web delivery, or `h264_nvenc -cq 18 -preset p7` when speed is prioritized and verified):
     - **YouTube Long-Form (`16:9`):** `1920x1080` (`12-18 Mbps` / `CRF 17`) or genuine `3840x2160` (`35-50 Mbps` / `CRF 17`), `AAC-LC 320 kbps 48 kHz`.
     - **YouTube Shorts / IG Reels / FB Reels (`9:16`):** `1080x1920` (`8-14 Mbps` / `CRF 18`, max `<= 25 Mbps` to minimize harsh platform re-compression), `AAC-LC 192-256 kbps 48 kHz`.
     - **Facebook Feed (`16:9`, `4:5`, `1:1`):** `1920x1080` / `1080x1350` / `1080x1080` (`8-12 Mbps` / `CRF 18`), `AAC-LC 192 kbps 48 kHz`.
     - **Commercial / Client Delivery:** Exact client spec or `1080p`/`4K` high-bitrate MP4 + ProRes mezzanine.
4. **Metadata, Faststart & Container Hygiene**
   - Always pass `-movflags +faststart` (moves `moov` atom to front for instant streaming playback), `-pix_fmt yuv420p` (universal playback compatibility), `-g <2*fps>` (2-second closed GOP keyframe interval), and explicit Rec.709 color tags.
5. **Post-Encode Probe & Manifest Generation**
   - Run `ffprobe` on every output file to verify actual resolution, CFR frame rate, bitrate, duration, audio sample rate, and color metadata; write `07_final_exports/export_manifest.json` (and copy summary to `06_reports/export_manifests/`).

## Technical Standards

- **Container:** `.mp4` (H.264 High Profile Level 4.2 for 1080p / Level 5.1-5.2 for 4K) for universal social/web compatibility.
- **Pixel Format:** `yuv420p` (8-bit) for web delivery; `yuv422p10le` only for mezzanine master archives.
- **Keyframe Cadence:** Keyframe every `2 seconds` (`-g <2*fps> -keyint_min <fps> -sc_threshold 0` for streaming stability).
- **Audio Stream:** Stereo `AAC-LC`, `48 kHz`, `192-320 kbps`, mastered to target LUFS.
- **Color Signaling:** `-colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv`.
- **Naming Convention:** `<YYYYMMDD>_<project_slug>_<platform>_<aspect>_<res>_<fps>fps_v<N>.mp4`.

## Expected Outputs

- Platform-specific exports inside project `07_final_exports/` (and optionally mirrored/indexed in workspace `05_final_exports/`).
- `07_final_exports/export_manifest.json` (full technical telemetry + SHA-256 hashes per file).

## Quality-Control Checklist

- [ ] Output dimensions never exceed verified native source/master resolution (zero automatic upscaling).
- [ ] Frame rate is exact CFR matching master timeline (`r_frame_rate == avg_frame_rate`).
- [ ] `faststart` is enabled and `pix_fmt` is `yuv420p` for all web/social MP4 files.
- [ ] `bt709` color primaries, transfer, and matrix tags are verified by `ffprobe`.
- [ ] File size and duration stay within target platform upload limits (e.g., Shorts/Reels duration caps, IG/FB file-size caps).
- [ ] Master archive is cleanly preserved alongside compressed platform deliverables.

## Error Handling

- **Requested 4K Export on 1080p-Only Sources:** Refuse silent upscaling; downgrade export target to `1080p` and record the exact reason in `export_manifest.json`.
- **NVENC Encoder Unavailable or Unsupported Pixel Format:** Automatically fall back to software `libx264 -preset slow -crf 17` and log the fallback in `10_logs/renders/`.
- **Audio/Video Duration Mismatch (`> 0.1 s`):** Halt packaging and route back to `audio-video-synchronization` / `timeline-editing` to trim or pad clean silence explicitly.

## Integration with Other Skills

- **Upstream:** `professional-color-grading`, `professional-audio-design`, `subtitle-generation`, `youtube-production`, `reels-and-shorts-production`, `facebook-video-production`, `promotional-video-production`.
- **Downstream:** `video-quality-control`.

## Practical Examples

### Production 1080p30 YouTube / Social MP4 Encode (When FFmpeg Is Verified)
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "03_working\color\graded_master.mov" -i "03_working\audio\master_mix.wav" -map 0:v:0 -map 1:a:0 -c:v libx264 -profile:v high -level 4.2 -preset slow -crf 17 -maxrate 16M -bufsize 32M -pix_fmt yuv420p -g 60 -keyint_min 30 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart "07_final_exports\16x9\20261220_launch_yt_16x9_1080p_30fps_v1.mp4"
```
