---
name: cinematic-image-sequencing
description: >-
  Use this skill to analyze, score, order, and rhythmically pace multiple still
  images against a script and voiceover so Mode B image-based videos achieve
  true editorial flow and visual storytelling continuity.
---

# Cinematic Image Sequencing

## Purpose and Responsibilities

`cinematic-image-sequencing` acts as the editorial intelligence of Mode B: deciding **which** photograph appears **when**, for **how long**, in what **scale progression**, and with what **transition** so a folder of static photos reads like a directed film rather than a random photo dump.

Responsibilities:
- Visually inspect and tag every supplied image (subject, shot scale, dominant colors, lighting temperature, energy level, orientation, focal point).
- Align images semantically and emotionally to each script beat and spoken phrase.
- Choreograph visual variety across adjacent cuts (shot-scale alternation, color/luminance bridges, opposing motion vectors, rhythmic duration curves synced to music and speech).
- Flag duplicate, blurry, off-theme, or low-resolution images before motion rendering begins.

## Supported Input Formats

- Still image folders in `01_input_immutable/images_and_photos/`.
- `03_working/analysis/image_catalog.json`, `02_storyboard/script_breakdown.json`, `02_storyboard/narrative_arc.json`.
- Optional audio/VO timestamp guide (`05_subtitles/transcript_raw.json` or music beat map).

## Required Tools

- **Verified Native Antigravity Tools:**
  - `read_file` (essential for inspecting every photograph's visual story, composition, emotion, lighting, and quality directly).
  - `write_file`, `edit_file`.
- **Workspace-Local External Tools (Optional, Verify Before Use):**
  - Conda `video-production` Python (`conda activate video-production`: `Pillow`, `opencv-python`, `numpy`) for automated blur detection (Laplacian variance), perceptual deduplication, and dominant-color histogram clustering.

## Step-by-Step Execution Workflow

1. **Visual Curation & Quality Triage**
   - Inspect all candidate images via `read_file`.
   - Score each image (`1-5`) on sharpness, composition, emotional resonance, and resolution headroom; categorize as `Hero` (opening hook / climax / key reveal), `Support` (context / narrative bridge), `Detail` (macro texture / insert), or `Reject` (blurry, duplicate, watermarked, unusable).
2. **Semantic & Emotional Beat Mapping**
   - Match each beat in `script_breakdown.json` to the strongest image(s) without relying solely on naive literal matching—use visual metaphors, establishing -> detail pairs, and human expressions where available.
3. **Editorial Rhythm & Scale Progression**
   - Apply classical film-editing visual grammar to still sequences:
     - **Scale Contrast:** Alternate Wide establishing (`WS`) -> Medium context (`MS`) -> Close-up detail (`CU`) rather than cutting between two nearly identical framings (which causes a jarring "photo jump-cut").
     - **Motion Vector Alternation:** Pair a slow push-in with a gentle lateral pan or pull-out; never repeat the exact same zoom direction 3+ times in a row.
     - **Duration Dynamics:** Match clip duration to narrative energy (`1.5-2.5 s` in hooks/montages; `3.0-5.0 s` on narrative explanation; `4.5-6.5 s` only on visually rich hero images with parallax/I2V or layered graphic reveals).
4. **Music Beat & Speech Phrase Anchoring**
   - Snap image cuts to spoken clause pauses or musical downbeats (`±100 ms`) so cuts feel intentional and kinetic.
5. **Transition Discipline & Coverage Audit**
   - Use clean hard cuts (`cut`) on rhythmic/action shifts, short cross-dissolves (`0.3-0.6 s`) on lyrical or time-passage shifts, and occasional light-leak/dip transitions strictly at chapter boundaries.
   - Output `03_working/analysis/scene_image_map.json` and flag any remaining image gaps.

## Technical Standards

- **Anti-Slideshow Rule:** No single static/slow-pan image may linger longer than `5.5 s` without a motion-graphic reveal, split comparison, or audio shift (max `3.0 s` on Reels/Shorts).
- **No Repeat Back-to-Back Identical Images:** If limited photos require reusing a hero image, reuse it at a clearly distinct crop/detail framing or stylized graphic treatment, separated by at least 3 shots.
- **Color & Brightness Continuity:** Avoid jarring dark-night -> blinding-white jumps unless intentionally motivated as a contrast hook; bridge mismatched exposures via `visual-consistency`.

## Expected Outputs

- `03_working/analysis/scene_image_map.json` (ordered sequence, assigned image IDs, exact durations, scale tags, opposing motion intents, transition types, and rejected-image log).
- `02_storyboard/sequence_review.md` (editorial rationale for producer approval).

## Quality-Control Checklist

- [ ] Every supplied photo was inspected visually via `read_file` before sequencing.
- [ ] Opening `0-3 s` uses the strongest `Hero` visual(s) with crisp hook pacing.
- [ ] Consecutive images vary meaningfully in framing scale, composition, and motion direction.
- [ ] Shot durations align cleanly with spoken narration phrases and music beats.
- [ ] Blurry, duplicate, or severely low-res images are excluded or flagged with explicit remedies.
- [ ] Total sequence runtime equals locked voiceover / target duration.

## Error Handling

- **Too Few Images for Script Duration (e.g., 5 photos for a 60-second script):** Do NOT stretch photos to boring 12-second holds; split multi-subject high-res photos into distinct macro detail + wide reveal shots (only if resolution permits without upscaling), insert clean `motion-graphics` typography/stat cards, or request additional photos/licensed stock from `02_shared_assets/licensed_stock/images/`.
- **Conflicting Visual Styles (e.g., studio white-backdrop product shots mixed with dark lifestyle photos):** Group cohesive visual chapters and bridge transitions using branded graphic bumpers (`motion-graphics`) and tonal harmonization (`visual-consistency`).

## Integration with Other Skills

- **Upstream:** `image-to-video`, `script-writing`, `cinematic-storytelling`.
- **Downstream:** `visual-storyboarding`, `ken-burns-effects`, `image-parallax-effects`, `ai-image-animation`, `visual-consistency`, `video-editing`.

## Practical Examples

### Sequence Plan Entry (`03_working/analysis/scene_image_map.json`)
```json
{
  "sequence": [
    { "order": 1, "shot_id": "SH001", "image_id": "IMG007", "role": "hero_hook", "scale": "CU", "duration_sec": 2.4, "motion_vector": "push_in", "transition_out": "cut" },
    { "order": 2, "shot_id": "SH002", "image_id": "IMG001", "role": "establish", "scale": "WS", "duration_sec": 3.8, "motion_vector": "pan_right", "transition_out": "cut" },
    { "order": 3, "shot_id": "SH003", "image_id": "IMG004", "role": "detail", "scale": "MS", "duration_sec": 3.2, "motion_vector": "pull_out", "transition_out": "crossfade_0.4s" }
  ]
}
```
