---
name: timeline-editing
description: >-
  Use this skill to construct, refine, and validate multi-track frame-accurate
  timelines (timeline.json), executing precise cuts, J/L-cuts, speed ramps,
  transitions, track layering, and FFmpeg assembly compilation.
---

# Timeline Editing

## Purpose and Responsibilities

`timeline-editing` is the precision engineering layer underneath `video-editing`. While `video-editing` governs holistic editorial intent across modes, `timeline-editing` manages exact frame-accurate track architecture (`V1` primary picture, `V2` B-roll/inserts, `V3` motion graphics/alpha overlays, `A1` dialogue/VO, `A2` music, `A3` SFX), cut-point math, J/L-cut overlaps, speed changes, and deterministic compilation into renderable FFmpeg filtergraphs.

Responsibilities:
- Build and validate the canonical multi-track `03_working/timelines/timeline.json` schema with frame-exact `in_sec`, `out_sec`, and `timeline_start_sec` math.
- Execute surgical trim adjustments (ripple, roll, slip, slide), J-cuts, L-cuts, match-on-action cuts, and clean crossfades/xfades without introducing A/V drift or orphaned black frames.
- Handle safe speed changes (slow motion only when source FPS exceeds timeline FPS—e.g., `60 fps` source at `0.5x` on a `30 fps` timeline; never choppy frame-duplicating slow-mo).
- Compile `timeline.json` into reproducible, logged render scripts for `04_previews/` and pre-grade master outputs.

## Supported Input Formats

- `03_working/analysis/selects_list.json` (Mode A) or `03_working/motion_clips/` + `02_storyboard/motion_plan.json` (Mode B).
- `02_storyboard/edit_plan.json` and `03_working/motion_graphics/graphics_cue_sheet.json`.
- `03_working/audio/audio_mix_plan.json` or raw/mastered audio tracks.

## Required Tools

Verify tool availability before compiling or executing FFmpeg timeline renders.

- **Verified Native Antigravity Tools:** `read_file`, `write_file`, `edit_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` (`trim`, `atrim`, `setpts`, `asetpts`, `xfade`, `acrossfade`, `overlay`, `concat`, `fps`).
  - Conda `video-production` Python (`conda activate video-production`) timeline validator/compiler script in `07_scripts/python/`.
  - **If FFmpeg is missing:** Validate and write `timeline.json` + exact FFmpeg render command script, report `BLOCKED: workspace FFmpeg required`, and do not claim a rendered file.

## Step-by-Step Execution Workflow

1. **Track Architecture Setup**
   - Initialize `03_working/timelines/timeline.json` with locked `canvas` (`width`, `height`, `fps`, `aspect`, `upscaling_allowed: false`) and standardized tracks:
     - `V1`: Primary picture / A-roll / base Mode B sequence
     - `V2`: B-roll / cutaways / picture-in-picture inserts
     - `V3`: Transparent motion graphics overlays (`motion-graphics`)
     - `A1`: Dialogue / voiceover (primary timing spine)
     - `A2`: Music beds
     - `A3`: Sound effects & room tone / ambience
2. **Frame-Grid Snapping**
   - Snap every `in_sec`, `out_sec`, and `timeline_start_sec` to exact integer frame boundaries (`round(sec * fps) / fps`) to guarantee zero 1-frame gaps or flash frames between clips.
3. **J-Cut / L-Cut & Transition Offset Math**
   - For J-cuts/L-cuts, decouple `V1` and `A1` cut timestamps cleanly (`0.3-1.0 s` overlap) while preserving exact cumulative sync on every downstream dialogue clip.
   - For video crossfades (`xfade`), verify both adjacent clips have sufficient handles and shorten total timeline duration by the exact `xfade` overlap duration (`offset = clip1_dur - xfade_dur`).
4. **Speed & Frame-Rate Rules**
   - Allow smooth slow motion ONLY when `source_fps / speed_factor >= timeline_fps` (e.g., `60 fps` played at `0.5x` on `30 fps` or `0.4x` on `24 fps`).
   - Always mute or pitch-correct/replace audio on sped-up or slowed-down clips so chipmunk/slurred voices never enter the mix.
5. **Pre-Render Schema Validation & Compilation**
   - Validate `timeline.json` before invoking FFmpeg: verify every source file exists, `out_sec > in_sec`, zero unintentional gaps on `V1`, zero upscaling violations, and total video duration == total audio duration (`±1 frame`).
   - Render review preview (`04_previews/`) or pre-grade picture-lock master (`03_working/timelines/picture_lock.mov`) and log exact FFmpeg command to `10_logs/renders/`.

## Technical Standards

- **Frame Boundary Precision:** All cuts aligned to `1 / fps` precision (e.g., `0.033333 s` steps at `30 fps`; `0.041667 s` steps at `24 fps`).
- **Zero Single-Frame Flash Cuts:** Reject any visual clip shorter than `0.25 s` (`>= 6-8 frames`) unless intentionally designed as a rhythmic strobe montage.
- **Audio Crossfade Hygiene:** Apply `15-30 ms` `acrossfade` or micro-fade on every `A1` dialogue splice to eliminate digital clicks/pops.
- **Reproducibility:** Every rendered timeline must be reproducible purely from `timeline.json` + immutable/working assets with zero manual unlogged tweaks.

## Expected Outputs

- `03_working/timelines/timeline.json` (validated frame-accurate multi-track edit contract).
- `03_working/timelines/render_timeline.ps1` (or Python build command log in `10_logs/renders/`).
- `03_working/timelines/picture_lock.mov` (visually lossless pre-grade master when FFmpeg is verified).

## Quality-Control Checklist

- [ ] Every clip boundary is snapped to the exact project CFR frame grid.
- [ ] Zero unintentional black gaps, flash frames, or overlapping `V1` collisions exist.
- [ ] Every `xfade` offset accounts for exact clip duration and valid source handles.
- [ ] Speed ramps respect source FPS ratios without choppy frame duplication.
- [ ] Video track duration matches audio spine duration within `±1 frame`.
- [ ] All asset paths resolve cleanly without touching `01_input_immutable/`.

## Error Handling

- **FFmpeg `xfade` Error Due to Mismatched Timebase / Pixel Format / FPS:** Normalize every input segment through identical `fps=<target>,format=yuv420p,settb=AVTB` filters before chaining `xfade`.
- **Huge Filtergraph Complexity (>30 Clips in One Command):** Render scene-level chunks (`03_working/timelines/chunks/S##.mov`) first, then concatenate chunks cleanly using the FFmpeg `concat` demuxer (`-c copy`) to stay fast, stable, and memory-safe.
- **Audio/Video Drift Detected After Concat:** Switch from stream-copy concat on mixed inputs to frame-accurate PCM audio + CFR video re-encode via `audio-video-synchronization`.

## Integration with Other Skills

- **Upstream:** `video-editing`, `shot-selection`, `footage-analysis`, `image-to-video`, `motion-graphics`.
- **Parallel:** `audio-video-synchronization`.
- **Downstream:** `professional-color-grading`, `professional-audio-design`, `subtitle-generation`, `video-optimization`, `video-quality-control`.

## Practical Examples

### Chunk-Safe FFmpeg `xfade` + `acrossfade` Between Two Normalized Clips
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "03_working\timelines\V001.mov" -i "03_working\timelines\V002.mov" -filter_complex "[0:v]fps=30,format=yuv420p,settb=AVTB[v0];[1:v]fps=30,format=yuv420p,settb=AVTB[v1];[v0][v1]xfade=transition=fade:duration=0.4:offset=5.6[vout];[0:a][1:a]acrossfade=d=0.4:c1=tri:c2=tri[aout]" -map "[vout]" -map "[aout]" -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a pcm_s24le "03_working\timelines\chunks\S01.mov"
```
