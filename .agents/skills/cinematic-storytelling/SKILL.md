---
name: cinematic-storytelling
description: >-
  Use this skill to design narrative structure, emotional pacing, tension arcs,
  visual motifs, and audience retention mechanics across both footage-based and
  image-based video productions.
---

# Cinematic Storytelling

## Purpose and Responsibilities

`cinematic-storytelling` translates a raw topic, script, or creative brief into an emotionally resonant visual narrative. It ensures every cut, camera move, lighting mood, sound swell, and pause serves a clear dramatic or persuasive arc rather than reading like a slideshow or disconnected clip montage.

Responsibilities:
- Architect story arcs (three-act, problem-agitate-solve, hero's journey, tension-and-release, or documentary inquiry) tailored to the target duration and content category.
- Design the opening hook (`0-3 s` short-form, `0-15 s` long-form), midpoint pattern interrupts, emotional peaks, and payoff/CTA resolution.
- Define visual motifs, pacing curves (shot length acceleration/deceleration), and audio-visual contrast points for both Mode A and Mode B.
- Extract narrative structure and pacing signatures from optional reference videos.

## Supported Input Formats

- Creative briefs, raw scripts, outlines, or transcripts (`.md`, `.txt`, `.docx`, `.json`) in `01_input_immutable/scripts/`.
- Optional reference videos (`.mp4`, `.mov`, `.webm`) in `01_input_immutable/reference_media/`.
- Footage inventories (`footage_index.json`) or image catalogs (`image_catalog.json`) in `03_working/analysis/`.
- Brand voice guidelines in `02_shared_assets/brand_assets/`.

## Required Tools

- **Verified Native Antigravity Tools:** `read_file` (text reading + multimodal inspection of reference videos, raw footage, and still images), `write_file`, `edit_file`, `search_web`.
- **Workspace-Local External Tools (Optional, Verify Before Use):**
  - `08_tools/ffmpeg/bin/ffprobe.exe` / `ffmpeg.exe` if extracting quantitative shot-duration statistics from a reference video.
  - **No external generative tools are required** for narrative design.

## Step-by-Step Execution Workflow

1. **Audience, Category & Objective Alignment**
   - Identify the content category (YouTube long-form, Shorts/Reels, Facebook, commercial ad, product promo, cinematic storytelling, educational, technical tutorial, or social marketing).
   - Define the single core takeaway, desired emotional shift (e.g., curiosity -> tension -> clarity -> conviction), and target runtime.
2. **Optional Reference Video Deconstruction**
   - If a reference video exists in `01_input_immutable/reference_media/`, inspect it via `read_file` (frames + transcript) to map hook structure, average shot length (ASL), music/silence shifts, and visual rhythm.
3. **Narrative Arc & Beat Sheet Construction**
   - Divide the production into numbered narrative beats (`B01..Bn`) with explicit function: `hook`, `setup`, `inciting_question`, `escalation`, `pattern_interrupt`, `climax_or_proof`, `resolution`, `cta`.
   - Assign target duration, emotional intensity (`1-10`), pacing tempo (`slow`, `medium`, `fast`, `staccato`), and primary sensory driver (`visual`, `dialogue`, `sound_design`, `typography`) to each beat.
4. **Show-Don't-Tell Visual Translation**
   - Audit every narration line: replace literal, redundant visuals with evocative, complementary visuals (metaphor, reaction, detail close-up, contrast cut).
   - For **Mode B (Image-Based)**, establish motion intent per beat (slow push-in for intimacy/tension, wide pull-out for scale/reveal, parallax drift for depth, rhythmic rapid montage for energy) so still images feel alive and intentional.
   - For **Mode A (Footage-Based)**, specify camera scale progression (Wide establishing -> Medium context -> Close-up emotion/detail) and sound-bridge transitions.
5. **Retention & Pacing Audit**
   - Ensure no static visual stretch exceeds category tolerance without a meaningful shift (new shot, motion change, graphic reveal, or audio shift).
   - Write the finalized narrative blueprint to `02_storyboard/narrative_arc.json` and `02_storyboard/director_treatment.md`.

## Technical Standards

- **Hook Windows:**
  - Reels / Shorts / Paid Ads: visual + conceptual hook within `0.0-2.5 s`.
  - YouTube Long-Form / Tutorials: curiosity loop + proof/stakes within `0.0-15.0 s`.
  - Cinematic Storytelling: atmospheric hook or visual intrigue within `0.0-5.0 s`.
- **Pacing Curve Discipline:** Vary shot lengths intentionally (e.g., compress ASL by 30-50% approaching a climax; expand ASL on emotional reveals or key instructional takeaways).
- **Audio-Visual Hierarchy:** Never force the viewer to read dense on-screen text, parse complex visuals, and listen to rapid narration simultaneously — stagger cognitive load across beats.
- **Mode Parity:** Mode B stories must never feel like an automated slideshow; every image transition must have a narrative motivation.

## Expected Outputs

- `02_storyboard/director_treatment.md` (creative direction, tone, visual motifs, pacing strategy, audio mood).
- `02_storyboard/narrative_arc.json` (structured beat sheet with timestamps, intensity curve, pacing tempo, and visual/audio cues).
- `03_working/analysis/reference_style_blueprint.json` (if a reference video was supplied).

## Quality-Control Checklist

- [ ] Core premise and target emotional arc are explicit and measurable.
- [ ] Opening hook establishes immediate stakes or visual curiosity within the category window.
- [ ] Every beat has a clear narrative purpose; zero filler beats remain.
- [ ] Pacing curve shows deliberate contrast (tension, breathing room, payoff) rather than flat uniform timing.
- [ ] Visual motifs, color mood, and sound design cues reinforce the story consistently.
- [ ] Treatment respects actual available source footage/images without inventing unobtainable shots.

## Error Handling

- **Flat or Lecture-Style Input Script:** Propose a structured rewrite plan via `script-writing` introducing curiosity loops, concrete stakes, and visual metaphors while preserving factual accuracy.
- **Insufficient Source Visuals for Planned Beats:** Flag exact beat gaps immediately so `visual-storyboarding`, `shot-selection`, or `image-to-video` can source licensed B-roll (`02_shared_assets/licensed_stock/`), design motion-graphics explanations, or generate approved keyframes.
- **Conflicting Reference Style vs. Brand Guidelines:** Document the conflict in `director_treatment.md`, prioritize brand identity rules from `02_shared_assets/brand_assets/`, and note compromises for producer sign-off.

## Integration with Other Skills

- **Upstream:** `script-writing` (or co-iterated with it), `footage-analysis` (to know available emotional moments).
- **Downstream:** `visual-storyboarding`, `scene-composition`, `cinematic-image-sequencing`, `shot-selection`, `video-editing`, `professional-color-grading`, `professional-audio-design`.

## Practical Examples

### Beat Sheet Structure (`02_storyboard/narrative_arc.json`)
```json
{
  "title": "Behind the Craft — Artisan Espresso",
  "category": "cinematic-storytelling",
  "target_duration_sec": 60,
  "arc_model": "sensory_escalation",
  "beats": [
    {
      "beat_id": "B01",
      "function": "hook",
      "time_range_sec": [0, 4],
      "intensity": 7,
      "tempo": "staccato",
      "visual_intent": "Macro steam burst + dark crema pour; zero talking",
      "audio_intent": "Hyper-detailed foley hiss + low sub-bass swell"
    },
    {
      "beat_id": "B02",
      "function": "setup",
      "time_range_sec": [4, 18],
      "intensity": 4,
      "tempo": "slow",
      "visual_intent": "Wide morning light in roastery -> slow push-in on hands",
      "audio_intent": "Warm acoustic bed enters softly (-22 dB); VO begins at 5.0 s"
    }
  ]
}
```
