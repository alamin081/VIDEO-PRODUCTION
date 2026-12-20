---
name: video-quality-control
description: >-
  Use this skill as the mandatory final verification gate to audit technical
  compliance, no-auto-upscaling, source immutability, loudness, A/V sync,
  subtitles, safe zones, and visual/audio quality before delivery sign-off.
---

# Video Quality Control

## Purpose and Responsibilities

`video-quality-control` is the independent, non-negotiable final verification gate before any Mode A or Mode B video is marked delivery-ready. It combines objective automated telemetry (`ffprobe`, EBU R128 loudness, black/freeze/silence detection, SHA-256 verification) with human-like multimodal visual and audio inspection via Antigravity's native `read_file`.

Responsibilities:
- Verify zero modification or corruption of original source media in `01_input_immutable/`.
- Verify strict compliance with resolution (4K-only-when-genuine / 1080p fallback, zero automatic upscaling) and frame-rate preservation rules.
- Audit video integrity (black frames, frozen frames, flash cuts, compression artifacts, Rec.709 color tags), audio quality (LUFS, True Peak, clipping, sync, intelligibility), subtitles, safe zones, and thumbnails.
- Issue an explicit `PASS`, `PASS_WITH_NOTES`, or `FAIL` verdict with exact timestamps and remediation actions in `08_reports/qc_report.md` and `08_reports/qc_report.json`.

## Supported Input Formats

- All final exports in `07_final_exports/` and `07_final_exports/export_manifest.json`.
- Original intake manifest (`01_input_immutable/ingest_manifest.json`) for source SHA-256 and native resolution comparison.
- Sidecar subtitles (`05_subtitles/*.srt`, `*.vtt`), thumbnails (`06_thumbnails/*`), and locked script (`02_storyboard/script_locked.md`).

## Required Tools

- **Verified Native Antigravity Tools:**
  - `read_file` — **mandatory multimodal inspection** of rendered `.mp4`/`.webm` video (frames + audio + speech transcript), `.wav`/`.mp3` audio masters, and `.jpg`/`.png` thumbnails.
  - `write_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffprobe.exe` & `ffmpeg.exe` (`blackdetect`, `freezedetect`, `silencedetect`, `ebur128`, stream integrity decode check `-f null -`).
  - Conda `video-production` Python (`conda activate video-production`) for SHA-256 immutability verification and JSON report assembly.
  - **If FFmpeg is missing:** Perform multimodal inspection via `read_file` and SHA-256 verification via Python, and explicitly mark FFprobe/EBU R128/automated defect checks as `UNVERIFIED_TOOL_MISSING` (never mark a video `PASS` when mandatory technical checks could not run).

## Step-by-Step Execution Workflow

1. **Source Immutability Audit**
   - Re-compute SHA-256 hashes of every file in `01_input_immutable/` and verify 100% match against `ingest_manifest.json`. Any mismatch is an immediate `FAIL`.
2. **Stream & Policy Telemetry Check (`ffprobe`)**
   - Verify for every deliverable in `07_final_exports/`:
     - Exact pixel dimensions `<=` verified native source eligibility (hard `FAIL` on unauthorized upscaling).
     - Exact CFR (`r_frame_rate == avg_frame_rate`, zero VFR drift).
     - Video codec, `yuv420p`, `bt709` color primaries/transfer/matrix, and `faststart` presence.
     - Audio codec (`AAC-LC`), `48 kHz`, stereo channels, and A/V stream duration delta `<= 0.1 s`.
3. **Automated Defect Scan (`ffmpeg`)**
   - Run full stream decode integrity (`-v error -f null -`), `blackdetect` (flag accidental black gaps `>= 0.2 s`), `freezedetect` (flag accidental frozen video `>= 1.5 s`), `silencedetect` (flag dead audio gaps `>= 2.0 s`), and `ebur128` (`Integrated LUFS` within `±1.0 LU`, `True Peak <= -1.0 dBTP`).
4. **Multimodal Perceptual Inspection (`read_file`)**
   - Inspect each final export video with `read_file` (sampled frames + audio/transcript):
     - Check opening `0-5 s` hook, key transitions, graphic legibility, subtitle spelling & timing, lip/VO sync, skin tones, and ending CTA/fade-out.
     - Verify `9:16` / `16:9` / `1:1` / `4:5` safe zones (no UI overlap or edge clipping).
   - Inspect final thumbnails in `06_thumbnails/` with `read_file` for visual quality, spelling, and `< 2 MB` compliance.
5. **Verdict & Report Generation**
   - Write `08_reports/qc_report.json` and `08_reports/qc_report.md` (and log verdict summary to `06_reports/qc_reports/` and `10_logs/qc/`).
   - If `FAIL`, list exact blocking issues by timecode and route back to the responsible skill (`video-editing`, `professional-audio-design`, `professional-color-grading`, `subtitle-generation`, or `video-optimization`).

## Technical Standards

- **Zero-Tolerance Hard Fail Triggers:**
  - Any modification/loss of `01_input_immutable/` source files.
  - Any unapproved automatic upscaling (e.g., 1080p source exported at 4K).
  - Audio clipping (`True Peak > -0.5 dBTP`) or loudness outside `±2.0 LU` of target.
  - A/V sync drift `> ±40 ms` on on-camera dialogue.
  - Accidental black frames, corrupt packets, missing audio channels, or misspelled on-screen titles/captions.
  - Unlicensed/watermarked stock or music assets.

## Expected Outputs

- `08_reports/qc_report.md` (human-readable executive QC report with pass/fail matrix and timestamped notes).
- `08_reports/qc_report.json` (structured technical metrics + automated scan results).
- `08_reports/frame_audit_strips/` (optional contact sheets of sampled frames & safe-zone checks).

## Quality-Control Checklist

- [ ] Source immutability SHA-256 check passed (`100%` match).
- [ ] Resolution, no-auto-upscale, and CFR frame-rate checks passed.
- [ ] Stream decode check produced zero corrupt frames or decoder errors.
- [ ] `blackdetect`, `freezedetect`, and `silencedetect` found zero unintended gaps.
- [ ] `ebur128` confirms platform LUFS (`±1.0 LU`) and True Peak (`<= -1.0 dBTP`).
- [ ] Multimodal `read_file` review confirmed clean visuals, color, audio clarity, sync, captions, safe zones, and thumbnails.
- [ ] License compliance confirmed for all music, SFX, fonts, and stock assets.

## Error Handling

- **Tool Unavailable for Automated Check:** Mark specific check as `UNVERIFIED` and block final `PASS` verdict until verified tool runs or the user explicitly waives the check in writing.
- **Defect Detected in Final Export:** Never patch a compressed delivery MP4 by re-encoding it; fix at the earliest upstream working stage (timeline, audio stem, subtitle file, or color grade) and re-export cleanly from master.

## Integration with Other Skills

- **Upstream:** Every production skill in the workspace—immediately follows `video-optimization`, `subtitle-generation`, `thumbnail-design`, and platform production skills.
- **Feedback Loop:** Routes `FAIL` items directly back to the exact owning skill (`timeline-editing`, `audio-video-synchronization`, `professional-audio-design`, `professional-color-grading`, `motion-graphics`, `subtitle-generation`, `thumbnail-design`).

## Practical Examples

### Automated FFmpeg Defect & Loudness Audit Command (When FFmpeg Is Verified)
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "07_final_exports\16x9\final.mp4" -vf "blackdetect=d=0.2:pix_th=0.10,freezedetect=n=-60dB:d=1.5" -af "silencedetect=n=-50dB:d=2.0,ebur128=peak=true" -f null -
```

### Structured QC Verdict Snippet (`08_reports/qc_report.json`)
```json
{
  "project_id": "20261220_product_launch",
  "verdict": "PASS",
  "checks": {
    "source_immutability_sha256": "PASS",
    "no_auto_upscale": "PASS",
    "cfr_frame_rate": "PASS",
    "color_bt709_tags": "PASS",
    "audio_lufs": { "status": "PASS", "integrated_lufs": -14.1, "true_peak_dbtp": -1.2 },
    "multimodal_visual_review": "PASS"
  },
  "blocking_issues": []
}
```
