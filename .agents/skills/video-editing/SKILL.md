---
name: video-editing
description: >-
  Use this skill to plan and execute end-to-end editorial assembly across both
  footage-based (Mode A) and image-based (Mode B) video projects, including
  pacing, transitions, multi-aspect reframing, and rough-to-fine cut workflows.
---

# Video Editing

## Purpose and Responsibilities

`video-editing` is the master editorial skill that governs narrative assembly, pacing, cut rhythm, transition selection, aspect-ratio reframing, and rough-cut to picture-lock progression across both Mode A (footage-based) and Mode B (image-based) productions.

Responsibilities:
- Convert an approved storyboard and edit plan into a coherent rough cut, fine cut, and picture-locked timeline (`03_working/timelines/timeline.json`).
- Enforce non-destructive editing: never alter or overwrite source files inside `01_input_immutable/`.
- Coordinate pacing, J-cuts/L-cuts, B-roll/image coverage, motion-graphics insertion points, and audio cue alignment.
- Enforce workspace resolution and frame-rate governance (4K only when genuine assets and pipeline support it; otherwise 1080p; zero automatic upscaling).

## Supported Input Formats

- **Video clips (Mode A / hybrid):** `.mp4`, `.mov`, `.mkv`, `.mxf`, `.webm` (H.264, H.265/HEVC, ProRes, DNxHR) from `01_input_immutable/raw_videos/` or `03_working/proxies/`.
- **Synthesized motion clips (Mode B):** Rendered lossless/high-bitrate intermediate clips (`.mov`, `.mp4`) from `03_working/motion_clips/` and `03_working/ai_i2v_and_depth/`.
- **Editorial specifications:** `02_storyboard/storyboard.json`, `02_storyboard/edit_plan.json`, `03_working/analysis/footage_index.json`, or `03_working/analysis/scene_image_map.json`.
- **Audio guides:** Scratch or mastered voiceover (`.wav`, `.flac`, `.mp3`) from `01_input_immutable/voiceovers/` or `03_working/audio/`.

## Required Tools

Verify tool availability before executing any render or edit command. Do not claim rendering capability if tools are missing.

- **Verified Native Antigravity Tools:** `read_file` (multimodal video/audio preview review), `write_file`, `edit_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` and `ffprobe.exe` (or verified workspace-local FFmpeg): required for proxy generation, clip trimming, concatenation, crossfades, reframing, and preview renders.
  - Conda `video-production` Python environment (`conda activate video-production`) with timeline compiler scripts in `07_scripts/python/`: required for programmatic compilation of `timeline.json` into FFmpeg filtergraphs.
  - **If missing:** Produce the complete, machine-readable `timeline.json` and FFmpeg command plan, report the exact missing binary/script dependency, and stop before rendering.

## Step-by-Step Execution Workflow

1. **Preflight & Policy Lock**
   - Read `01_input_immutable/ingest_manifest.json` (or probe inputs via `footage-analysis` / `image-to-video`).
   - Lock master canvas (`3840x2160` / `2160x3840` ONLY if genuine source resolution and framing headroom qualify; otherwise `1920x1080` / `1080x1920` / `1080x1080` / `1080x1350`) and target CFR frame rate.
2. **A-Roll / Primary Track Assembly (Radio Cut)**
   - Align primary dialogue or voiceover beats first so pacing is driven by narrative rhythm and natural pauses.
   - Remove dead air, verbal stumbles, and duplicate takes without clipping consonant tails (leave `40-80 ms` breathing room on speech edits).
3. **Visual Coverage & B-Roll / Image Layering**
   - Layer Mode A B-roll (from `shot-selection`) or Mode B animated image clips (from `cinematic-image-sequencing` / `ken-burns-effects` / `image-parallax-effects` / `ai-image-animation`) onto video tracks `V2`/`V3`.
   - Apply J-cuts (audio leads picture by `0.3-1.0 s`) and L-cuts (audio trails picture by `0.3-1.0 s`) on conversational transitions to eliminate mechanical jump cuts.
4. **Transitions & Pacing Calibration**
   - Default to hard cuts (`cut`) for 85%+ of edits; reserve `crossfade` (`0.25-0.6 s`), `dip_to_black` (`0.5-1.0 s`), or whip/mask transitions strictly for chapter shifts, time passage, or matched motion.
   - Match cut duration cadence to the target platform blueprint (e.g., `1.5-3.5 s` average shot length for Shorts/Reels/Ads; `4.0-10.0 s` for tutorials/documentaries).
5. **Aspect-Ratio Reframing & Safe-Zone Check**
   - Apply focal-point crop coordinates when adapting `16:9` masters to `9:16`, `1:1`, or `4:5`, verifying crop scale does not exceed `1.05x` (no upscaling).
6. **Preview Render & Picture Lock**
   - Render a timecoded review proxy to `04_previews/<project>_rough_cut_v1.mp4` (if FFmpeg is verified).
   - Inspect visually and aurally with `read_file`, log revision notes, iterate to fine cut, and freeze `03_working/timelines/timeline_locked.json`.

## Technical Standards

- **Resolution Governance:** Native 4K only with verified 4K source assets and `<= 1.05x` crop factor; otherwise 1080p. Automatic upscaling is strictly prohibited.
- **Frame Rate:** Preserve native source CFR in Mode A (`23.976`, `24`, `25`, `29.97`, `30`, `50`, `59.94`, `60 fps`). Use `24 fps` (cinematic) or `30 fps` (educational/commercial/social) in Mode B.
- **Working Codec:** Prefer intra-frame or visually lossless intermediates (`ProRes 422 HQ` or `H.264 CRF 14 -pix_fmt yuv420p`) for multi-pass compositing; avoid repeated lossy re-encodes.
- **Audio/Video Drift Tolerance:** `<= ±15 ms` across entire timeline duration.
- **Source Immutability:** Zero writes, renames, or deletes inside `01_input_immutable/`.

## Expected Outputs

- `03_working/timelines/timeline.json` (canonical multi-track edit contract).
- `03_working/timelines/timeline_locked.json` (picture-locked master timeline).
- `04_previews/<project>_rough_cut_v<N>.mp4` and `<project>_fine_cut_v<N>.mp4` (when FFmpeg is available).
- `03_working/timelines/edit_decision_log.md` (cut rationale, revision history, and timing notes).

## Quality-Control Checklist

- [ ] No source file inside `01_input_immutable/` was modified or overwritten.
- [ ] Master resolution strictly obeys the 4K-only-when-genuine / no-auto-upscale rule.
- [ ] Target frame rate is constant (CFR) with no duplicate-frame stutter or VFR drift.
- [ ] Zero single-frame flash cuts, accidental black gaps, or abrupt un-faded audio pops.
- [ ] J-cuts/L-cuts and transitions serve the narrative rather than distracting from it.
- [ ] Subject faces and key focal points stay inside platform safe zones for every target aspect ratio.
- [ ] Preview cut reviewed with multimodal `read_file` before advancing to color, audio mastering, and final export.

## Error Handling

- **Missing FFmpeg / Renderer:** Do not fabricate rendered outputs. Emit the complete validated `timeline.json` and exact FFmpeg filtergraph script, flag `BLOCKED: missing workspace FFmpeg at 08_tools/ffmpeg/bin/ffmpeg.exe`, and halt render execution.
- **Mixed Frame Rates or VFR Footage:** Flag affected clips in `edit_decision_log.md` and normalize to constant target FPS via `footage-analysis` / `timeline-editing` before final assembly.
- **Insufficient Resolution for Reframe:** If vertical `9:16` cropping from a `1080p 16:9` source would force upscaling, either switch to a split-screen/letterbox-with-branded-canvas layout or downgrade the delivery resolution rather than silently upscaling.
- **Broken Asset Path:** Abort render immediately; verify relative path against `01_input_immutable/`, `02_shared_assets/`, or `03_working/`.

## Integration with Other Skills

- **Upstream:** `script-writing`, `visual-storyboarding`, `cinematic-storytelling`, `footage-analysis`, `shot-selection`, `cinematic-image-sequencing`.
- **Parallel / Specialized:** `timeline-editing` (precision track/cut mechanics), `audio-video-synchronization`, `motion-graphics`, `ken-burns-effects`, `image-parallax-effects`, `ai-image-animation`.
- **Downstream:** `professional-color-grading`, `professional-audio-design`, `subtitle-generation`, `video-optimization`, `video-quality-control`.

## Practical Examples

### Canonical Timeline Segment Entry (`03_working/timelines/timeline.json`)
```json
{
  "project_id": "20261220_product_launch",
  "mode": "mode_a_footage",
  "canvas": { "width": 1920, "height": 1080, "fps": 30, "aspect": "16:9", "upscaling_allowed": false },
  "tracks": {
    "video": [
      {
        "clip_id": "V001",
        "source": "01_input_immutable/raw_videos/camA_001.mp4",
        "in_sec": 12.40,
        "out_sec": 18.80,
        "timeline_start_sec": 0.00,
        "transition_in": { "type": "cut", "duration_sec": 0.0 },
        "transition_out": { "type": "crossfade", "duration_sec": 0.35 },
        "focal_point_norm": { "x": 0.50, "y": 0.42 }
      }
    ]
  }
}
```

### Safe FFmpeg Segment Trim + Constant Frame Rate Normalization
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -ss 12.40 -to 18.80 -i "01_input_immutable\raw_videos\camA_001.mp4" -vf "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -c:a pcm_s24le "03_working\timelines\V001.mov"
```
