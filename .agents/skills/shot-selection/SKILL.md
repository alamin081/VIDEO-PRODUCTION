---
name: shot-selection
description: >-
  Use this skill in Mode A footage-based productions to evaluate takes, select
  the strongest A-roll performances and B-roll coverage against the script and
  storyboard, and assemble a curated selects list before timeline editing.
---

# Shot Selection

## Purpose and Responsibilities

`shot-selection` filters hours or minutes of raw camera rolls down to only the highest-impact A-roll takes and most evocative B-roll moments—maximizing emotional truth, technical sharpness, visual continuity, and coverage efficiency before fine cutting begins.

Responsibilities:
- Compare multiple takes of each scripted line (A-roll) to select the most authentic delivery, clear diction, steady framing, and clean audio.
- Match the strongest B-roll shots to each script beat and storyboard slot (`02_storyboard/storyboard.json`), honoring visual variety (`WS -> MS -> CU`) and screen-direction continuity.
- Reject technically flawed takes (soft focus, mic rustle, awkward camera bumps, rolling-shutter jello) unless narratively irreplaceable—and explicitly log any unavoidable compromises.
- Produce a structured selects reel specification (`03_working/analysis/selects_list.json`) ready for `timeline-editing`.

## Supported Input Formats

- `03_working/analysis/footage_index.json` (from `footage-analysis`).
- `02_storyboard/script_breakdown.json` and `02_storyboard/storyboard.json`.
- Raw footage or working proxies (`01_input_immutable/raw_videos/` or `03_working/proxies/`).

## Required Tools

- **Verified Native Antigravity Tools:**
  - `read_file` (multimodal visual/audio take comparison—evaluate facial expression, energy, focus, and vocal delivery directly).
  - `write_file`, `edit_file`.
- **Workspace-Local External Tools (Optional, Verify Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` if generating a visual selects stringout preview (`04_previews/selects_stringout.mp4`).

## Step-by-Step Execution Workflow

1. **A-Roll Take Matrix (Performance First)**
   - For every scripted scene/line, group all available takes from `footage_index.json`.
   - Score each take (`1-5`) on: (1) **Performance & Energy**, (2) **Audio Clarity**, (3) **Focus & Composition**, (4) **Eye-Line & Continuity**.
   - Select one primary **Hero Take** (`rank: 1`) and one **Backup Take** (`rank: 2`) per line—supporting frankenbites (seamless audio splice covered by B-roll) only when natural cadence and tone match seamlessly.
2. **B-Roll Coverage Mapping**
   - For each storyboard visual beat, pick the strongest non-redundant B-roll clips prioritizing:
     - Sharp focus on the true subject
     - Intentional camera movement (clean pan/dolly/static hold; trim off operator start/stop shakes)
     - Visual escalation (avoid cutting two near-identical camera angles back-to-back)
     - Matching lighting temperature and frame rate
3. **Handles & Trim Margins**
   - Always select `0.5-1.0 s` of usable **handles** before `in_sec` and after `out_sec` whenever source footage allows, giving `timeline-editing` room for J-cuts, L-cuts, and clean transitions.
4. **Gap & Rescue Audit**
   - Identify any storyboard beat lacking clean footage coverage (`coverage_gap: true`) and recommend an immediate concrete remedy: licensed stock (`02_shared_assets/licensed_stock/footage/`), Mode B image motion (`ken-burns-effects` / `image-parallax-effects`), or an explanatory `motion-graphics` sequence.
5. **Emit Curated Selects List**
   - Write `03_working/analysis/selects_list.json` and `03_working/analysis/selects_notes.md`.

## Technical Standards

- **Trim Cleanliness:** Never include camera-operator start/stop bumps, focus hunting, or slate/countdown tails inside selected `in_sec..out_sec` ranges.
- **No Unnecessary Repetition:** Do not reuse the same B-roll segment twice in one video unless used deliberately as a thematic visual callback.
- **Resolution Parity:** Prefer native 4K takes over 1080p takes whenever a 4K master is eligible; flag any 1080p B-roll pick immediately so the no-auto-upscaling policy is never silently violated.
- **Action Continuity:** Respect the 180-degree rule and match motion direction across adjacent cuts (e.g., left-to-right movement continuing left-to-right).

## Expected Outputs

- `03_working/analysis/selects_list.json` (ranked primary & backup picks per scene/shot with exact `in_sec`, `out_sec`, handles, and quality scores).
- `03_working/analysis/selects_notes.md` (take rationale, coverage gaps, and rescue recommendations).

## Quality-Control Checklist

- [ ] Every scene in `script_breakdown.json` has a verified primary pick (or an explicitly flagged coverage gap).
- [ ] Primary A-roll takes were audited visually and aurally via `read_file` for focus, emotion, and clean diction.
- [ ] Handles (`>= 0.5 s` where available) are documented for smooth transitions and J/L-cuts.
- [ ] Zero camera shake starts/stops, focus-hunting tails, or unusable frames remain inside selected ranges.
- [ ] All selected clips comply with the project's resolution and FPS policy.

## Error Handling

- **Best Performance Has Minor Audio Flaw, Backup Has Clean Audio:** Log both takes in `selects_list.json` and note an audio-replacement/B-roll-cover strategy for `timeline-editing` and `audio-video-synchronization`.
- **Single-Camera Jump Cuts Required After Removing Stumbles:** Mark exact splice points to cover with B-roll or a subtle `1.08x-1.15x` punch-in ONLY if source resolution has verified headroom without upscaling (e.g., 4K A-roll in a 1080p timeline).

## Integration with Other Skills

- **Upstream:** `footage-analysis`, `script-writing`, `visual-storyboarding`, `cinematic-storytelling`.
- **Downstream:** `timeline-editing`, `video-editing`, `audio-video-synchronization`, `visual-consistency`.

## Practical Examples

### Curated Selects Entry (`03_working/analysis/selects_list.json`)
```json
{
  "shot_id": "SH005",
  "scene_id": "S02",
  "primary_pick": {
    "clip_id": "RAW_014",
    "source": "01_input_immutable/raw_videos/B002_broll_hands.mov",
    "in_sec": 8.40,
    "out_sec": 12.10,
    "handle_before_sec": 0.75,
    "handle_after_sec": 0.80,
    "scale": "CU",
    "reason": "Crisp manual focus pull onto circuit board; smooth gimbal glide"
  },
  "backup_pick": {
    "clip_id": "RAW_015",
    "source": "01_input_immutable/raw_videos/B003_broll_wide.mov",
    "in_sec": 2.00,
    "out_sec": 6.00
  }
}
```
