---
name: footage-analysis
description: >-
  Use this skill in Mode A footage-based productions to inspect raw video
  files, run FFprobe technical diagnostics, detect shot boundaries, audit
  VFR/FPS/color spaces, generate proxies, and build a searchable footage index.
---

# Footage Analysis

## Purpose and Responsibilities

`footage-analysis` is the mandatory first engineering step of Mode A (footage-based production). Before any cutting begins, it inventories, hashes, probes, transcribes, and visually logs every raw clip inside `01_input_immutable/raw_videos/` so downstream editorial decisions are grounded in exact technical and creative facts.

Responsibilities:
- Compute SHA-256 checksums for every raw video file to lock source immutability (`01_input_immutable/ingest_manifest.json`).
- Extract full technical stream telemetry via `ffprobe` (resolution, aspect ratio, CFR vs. VFR, exact FPS, codec, pixel format, color space/transfer/primaries, audio sample rate/channels/bit depth, duration, timecode).
- Determine **master resolution eligibility** (genuine 4K vs. 1080p) and **dominant native FPS** without automatic upscaling.
- Detect scene/shot cut boundaries, speech transcripts, unusable technical defects (severe blur, blown exposure, camera shake, clipped audio), and optionally generate lightweight editing proxies into `03_working/proxies/`.

## Supported Input Formats

- Camera & screen-capture video files: `.mp4`, `.mov`, `.mkv`, `.mxf`, `.avi`, `.webm`, `.mts` inside `01_input_immutable/raw_videos/` and `01_input_immutable/screen_recordings/`.
- Optional reference video inside `01_input_immutable/reference_media/`.

## Required Tools

Verify tool availability before running technical probes or proxy generation.

- **Verified Native Antigravity Tools:**
  - `read_file` (multimodal video inspection of frames, audio track, and speech transcript for creative logging).
  - `write_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffprobe.exe` & `ffmpeg.exe` (mandatory for exact stream metadata, VFR detection, scene-cut detection, and proxy creation).
  - Conda `video-production` Python (`conda activate video-production`: `scenedetect`, `opencv-python`, `faster-whisper`) for automated scene segmentation, blur/exposure diagnostics, and dialogue logging.
  - **If FFprobe/FFmpeg is missing:** Perform SHA-256 inventory via Python and creative content logging via `read_file`, mark technical codec/VFR/4K telemetry as `BLOCKED: workspace ffprobe missing`, and do not guess stream specifications.

## Step-by-Step Execution Workflow

1. **Immutable Checksum & File Inventory**
   - Scan `01_input_immutable/raw_videos/` (and `screen_recordings/` if present). Never rename, transcode in place, or modify files inside `01_input_immutable/`.
   - Record filename, byte size, and SHA-256 hash into `01_input_immutable/ingest_manifest.json`.
2. **Technical Stream Probe (`ffprobe`)**
   - Extract per-clip video/audio metadata (`width`, `height`, `r_frame_rate`, `avg_frame_rate`, `codec_name`, `pix_fmt`, `color_space`, `color_transfer`, `color_primaries`, `sample_rate`, `channels`, `duration`).
   - Flag **Variable Frame Rate (VFR)** clips (common in smartphones and OBS screen recordings where `r_frame_rate != avg_frame_rate` or frame intervals fluctuate) so they are conformed to exact CFR in `03_working/proxies/` before editing.
   - Flag **mixed resolutions / mixed frame rates / Log or HDR profiles**.
3. **4K vs. 1080p & Master FPS Determination**
   - Mark `eligible_for_4k: true` ONLY if primary narrative clips are genuine `>= 3840x2160` (or `2160x3840` vertical) and no core scene requires upscaling; otherwise lock `master_resolution` to `1080p`.
   - Select `master_fps` from the dominant primary A-roll camera (preserving source FPS where practical).
4. **Scene Boundary Detection & Content Logging**
   - Run scene detection (`scenedetect` or FFmpeg `select='gt(scene,0.35)'`) to identify natural shot boundaries inside long camera rolls.
   - Inspect clips with `read_file` (and transcribe A-roll dialogue via `faster-whisper` when available) to tag each clip/segment with: `role` (`A-roll`, `B-roll`, `screen_rec`, `interview`, `establishing`), `shot_scale`, `subject`, `action`, `lighting_mood`, `audio_quality`, and `technical_flags` (`sharp`, `shaky`, `out_of_focus`, `clipped_audio`).
5. **Optional Editing Proxy Generation**
   - For heavy 4K/Log/VFR camera originals, generate fast working proxies in `03_working/proxies/` (`1280x720` or `1920x1080` CFR, matching original timecode/duration exactly) while always conforming final renders back to the immutable high-res originals.

## Technical Standards

- **Zero Modification of Originals:** Every file in `01_input_immutable/` must remain byte-for-byte identical.
- **VFR Tolerance:** Any clip with `|r_frame_rate - avg_frame_rate| > 0.1 fps` must be flagged `vfr_warning: true` and conformed to CFR before final timeline assembly to prevent A/V drift.
- **Audio Sanity Check:** Flag clips with missing audio tracks, mono-on-one-channel lavalier recordings, `44.1 kHz` sample rates (requiring `48 kHz` resampling), or clipping peaks (`> -0.3 dBFS`).
- **Timecode Accuracy:** Log all usable sub-clips to `0.01 s` precision (`in_sec`, `out_sec`).

## Expected Outputs

- `01_input_immutable/ingest_manifest.json` (hashes, exact `ffprobe` telemetry, `eligible_for_4k`, `master_fps`).
- `03_working/analysis/footage_index.json` (searchable catalog of all clips, sub-clips, scene boundaries, dialogue snippets, quality scores, and technical warnings).
- `03_working/analysis/footage_summary.md` (human-readable ingest audit & risk summary).
- `03_working/proxies/*.mp4` (optional CFR working proxies when needed).

## Quality-Control Checklist

- [ ] Every video file in `01_input_immutable/raw_videos/` is hashed and indexed.
- [ ] VFR, mixed FPS, Log/HDR color profiles, and audio anomalies are explicitly flagged.
- [ ] Master resolution eligibility (4K vs. 1080p) and target FPS are formally locked before editing.
- [ ] Scene boundaries and dialogue content are mapped accurately for `shot-selection`.
- [ ] Zero raw source files were modified, moved, or overwritten.

## Error Handling

- **Corrupt / Unreadable Source Clip:** Log exact FFprobe error in `footage_summary.md`, quarantine clip from active selection (`status: corrupt`), and notify the user to supply a clean copy.
- **VFR Smartphone Recording:** Conform a working CFR copy into `03_working/proxies/<clip>_cfr.mov` (keeping original untouched) and route through `audio-video-synchronization`.
- **Missing FFprobe:** Halt technical eligibility lock and report `BLOCKED: workspace ffprobe missing at 08_tools/ffmpeg/bin/ffprobe.exe`.

## Integration with Other Skills

- **Upstream:** None (entry point for Mode A).
- **Downstream:** `shot-selection`, `cinematic-storytelling`, `visual-storyboarding`, `timeline-editing`, `audio-video-synchronization`, `professional-color-grading`, `video-quality-control`.

## Practical Examples

### FFprobe JSON Telemetry Extraction (When FFprobe Is Verified)
```powershell
& "08_tools\ffmpeg\bin\ffprobe.exe" -v quiet -print_format json -show_format -show_streams "01_input_immutable\raw_videos\A001_C004.mov" > "03_working\analysis\A001_C004_probe.json"
```

### Footage Index Entry (`03_working/analysis/footage_index.json`)
```json
{
  "clip_id": "RAW_001",
  "path": "01_input_immutable/raw_videos/A001_C004.mov",
  "width": 3840,
  "height": 2160,
  "fps": 23.976,
  "is_vfr": false,
  "color_profile": "bt709",
  "role": "A-roll",
  "usable_segments": [
    { "seg_id": "RAW_001_S1", "in_sec": 4.20, "out_sec": 19.60, "scale": "MCU", "quality_score": 5, "summary": "Clean opening hook take, steady eye contact, crisp lav audio" }
  ]
}
```
