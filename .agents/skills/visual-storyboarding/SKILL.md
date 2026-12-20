---
name: visual-storyboarding
description: >-
  Use this skill to translate a locked script and narrative arc into a
  shot-by-shot visual storyboard, shot list, camera/motion plan, and optional
  reference keyframe boards for Mode A and Mode B productions.
---

# Visual Storyboarding

## Purpose and Responsibilities

`visual-storyboarding` bridges written scripts (`script_breakdown.json`) and editorial/motion execution by specifying the exact framing, subject, camera movement, duration, transition, graphic overlay, and asset source for every shot before editing or rendering begins.

Responsibilities:
- Convert every script scene into granular shots (`SH001..SHnnn`) with exact time budgets.
- Map real assets to shots: Mode A selects candidate clips from `footage_index.json`; Mode B matches supplied photographs from `image_catalog.json`.
- Generate visual keyframe concept frames when pre-visualization is needed (using Antigravity's native `image-generator` subagent) without confusing pre-vis sketches with final production media.
- Output an actionable `storyboard.json`, `shot_list.csv`, and `edit_plan.json`.

## Supported Input Formats

- `02_storyboard/script_breakdown.json` and `02_storyboard/narrative_arc.json`.
- Mode A: `03_working/analysis/footage_index.json` and scene cut lists.
- Mode B: `03_working/analysis/image_catalog.json` and supplied images in `01_input_immutable/images_and_photos/`.
- Brand tokens (`02_shared_assets/brand_assets/`) and optional reference style blueprint.

## Required Tools

- **Verified Native Antigravity Tools:**
  - `read_file` (inspect supplied images, footage frames, and reference videos directly).
  - `write_file`, `edit_file`.
  - Built-in `image-generator` subagent (optional: ONLY for pre-vis storyboard concept frames or explicitly approved keyframe art; label outputs clearly as pre-vis).
- **Workspace-Local External Tools (Optional):**
  - Python (`Pillow`) in Conda `video-production` (`conda activate video-production`) to assemble contact-sheet storyboard PDFs/PNGs when needed.

## Step-by-Step Execution Workflow

1. **Asset-to-Script Reconciliation**
   - Load `script_breakdown.json` alongside available media (`footage_index.json` for Mode A or `image_catalog.json` for Mode B).
   - Verify whether every scene has real source coverage; tag uncovered scenes as `needs_broll`, `needs_motion_graphic`, or `needs_approved_ai_asset`.
2. **Shot Decomposition**
   - Break each scene into concrete shots (`1.5-6.0 s` typical, aligned to narrative tempo).
   - For each shot, define:
     - Shot scale (`ECU`, `CU`, `MCU`, `MS`, `WS`, `EWS`, `GFX`)
     - Camera/motion action (Mode A: static, handheld, gimbal push; Mode B: Ken Burns push-in/pull-out/pan, 2.5D parallax, or verified AI I2V candidate)
     - Subject focal point (`x`, `y` normalized `0.0-1.0`) for multi-aspect reframing
     - Lighting/color mood and continuity link to adjacent shots
     - Overlay/caption slot and safe-zone constraints
3. **Transition & Continuity Choreography**
   - Check visual variety across consecutive shots: avoid repeating identical shot scale or pan direction back-to-back (e.g., pair a wide left-to-right pan with a close-up slow push-in).
4. **Optional Keyframe Pre-Visualization**
   - For complex commercials, cinematic sequences, or motion-graphics layouts, generate labeled reference frames into `02_storyboard/frames/` via `image-generator` so the user can approve composition before expensive renders.
5. **Emit Machine-Readable Storyboard & Shot List**
   - Write `02_storyboard/storyboard.json`, `02_storyboard/shot_list.csv`, and `02_storyboard/edit_plan.json`.

## Technical Standards

- **Timecode Continuity:** Shot durations must sum exactly to scene durations (`±0.05 s`) with zero unallocated gaps.
- **Aspect-Aware Framing:** Every shot record must include `focal_point_norm` and `safe_zone_profile` (`16:9`, `9:16`, `1:1`, `4:5`) so downstream editors and Remotion compositions never clip faces or titles.
- **Resolution Honesty:** Flag any shot whose assigned source asset cannot support 4K (including crop/pan headroom in Mode B) so master resolution is accurately locked before editing begins.
- **Clear Pre-Vis Separation:** Concept storyboard images belong exclusively in `02_storyboard/frames/` and must never be mistaken for final immutable inputs.

## Expected Outputs

- `02_storyboard/storyboard.json` (complete shot-by-shot blueprint).
- `02_storyboard/shot_list.csv` (spreadsheet-friendly production tracker).
- `02_storyboard/edit_plan.json` (ordered editorial instructions for `video-editing` / `timeline-editing`).
- `02_storyboard/frames/SH###_previs.png` (optional visual boards when requested).

## Quality-Control Checklist

- [ ] Every script line in `script_breakdown.json` is visually covered by at least one shot.
- [ ] No two consecutive shots repeat identical framing scale and motion vector without deliberate stylistic reason.
- [ ] All referenced source media paths exist inside `01_input_immutable/` or `02_shared_assets/`.
- [ ] Every shot specifies focal point, duration, motion intent, transition, and overlay/caption clearance.
- [ ] Total storyboard runtime matches audio/VO duration or locked script timing.

## Error Handling

- **Insufficient Visual Assets:** List exact uncovered timecodes and propose concrete remedies (split-screen graphic, licensed stock from `02_shared_assets/licensed_stock/`, kinetic typography card, or approved generated still).
- **Low-Resolution Source Image/Clip Assigned to Key Shot:** Flag immediately in `storyboard.json` (`resolution_warning: true`), cap zoom to `1.0x` or downgrade timeline to 1080p per the no-auto-upscale policy.
- **Ambiguous Aspect Ratio Target:** Default primary composition to the primary deliverable aspect ratio while recording secondary reframe coordinates for all requested deliverables.

## Integration with Other Skills

- **Upstream:** `script-writing`, `cinematic-storytelling`, `footage-analysis`, `image-to-video`.
- **Parallel:** `scene-composition`, `visual-consistency`.
- **Downstream:** `shot-selection`, `cinematic-image-sequencing`, `ken-burns-effects`, `image-parallax-effects`, `ai-image-animation`, `motion-graphics`, `video-editing`.

## Practical Examples

### Shot Entry (`02_storyboard/storyboard.json`)
```json
{
  "shot_id": "SH004",
  "scene_id": "S02",
  "start_sec": 6.5,
  "duration_sec": 3.5,
  "shot_scale": "CU",
  "asset_mode": "mode_b_image",
  "asset_path": "01_input_immutable/images_and_photos/watch_dial_03.jpg",
  "motion": { "type": "ken_burns", "zoom_start": 1.0, "zoom_end": 1.12, "pan": "center_to_upper_right", "easing": "ease_in_out" },
  "focal_point_norm": { "x": 0.56, "y": 0.44 },
  "overlay": { "type": "callout", "text": "Sapphire Crystal", "safe_zone": "16x9_and_9x16" },
  "transition_out": "cut"
}
```
