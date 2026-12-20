---
name: script-writing
description: >-
  Use this skill to write, adapt, time-lock, or break down production scripts
  for narration, dialogue, tutorials, ads, and social videos into spoken-word
  scripts and dual-column AV script breakdowns.
---

# Script Writing

## Purpose and Responsibilities

`script-writing` produces spoken-word, rhythm-tested video scripts and structured audio-visual (AV) breakdowns optimized for human voiceover, AI TTS pacing, on-camera delivery, and visual editing.

Responsibilities:
- Write new scripts from briefs or restructure user-provided raw scripts (`01_input_immutable/scripts/`) without losing factual meaning or brand voice.
- Convert written prose into natural spoken cadence (short breath groups, active verbs, zero tongue-twisters, phonetic notes for brand/technical terms).
- Time-lock scripts to target duration using realistic speaking rates (`135-155 WPM` educational/cinematic; `155-175 WPM` energetic social/ads).
- Produce a structured scene-by-scene AV breakdown (`02_storyboard/script_breakdown.json`) linking each spoken line to visual cues, B-roll/image slots, on-screen text, and SFX cues.

## Supported Input Formats

- User scripts, outlines, briefs, product specs, or transcripts (`.md`, `.txt`, `.docx`, `.pdf`, `.json`) in `01_input_immutable/scripts/`.
- Brand messaging and tone guides in `02_shared_assets/brand_assets/`.
- Narrative arc plans (`02_storyboard/narrative_arc.json`).

## Required Tools

- **Verified Native Antigravity Tools:** `read_file` (supports `.md`, `.txt`, `.pdf`, `.docx`), `write_file`, `edit_file`, `search_web` (fact-checking technical/product details).
- **Workspace-Local External Tools:** None strictly required; optional Python word-count/timing check via `run_command`.

## Step-by-Step Execution Workflow

1. **Source Ingest & Fact Lock**
   - Read the raw script or brief from `01_input_immutable/scripts/` (never modify the original file).
   - Extract mandatory facts, claims, product features, legal disclaimers, pronunciation guides, and required CTAs.
2. **Format & Duration Calibration**
   - Calculate exact word budget from target runtime and category WPM (accounting for intentional non-spoken visual pauses, intro/outro bumpers, and breaths):
     - `30 s` ad/short: `65-80 words`
     - `60 s` Reel/Short: `135-160 words`
     - `8 min` YouTube long-form: `1,100-1,250 words`
3. **Spoken-Word Drafting & Rhythm Pass**
   - Write the opening hook (`1-2 punchy sentences`, `< 12 words` each for short-form).
   - Eliminate written-essay artifacts (parentheticals, long nested clauses, passive voice, "as mentioned above").
   - Insert explicit delivery cues (`[PAUSE 0.5s]`, `[EMPHASIS]`, `[WARM]`, `[FAST]`) for human voice talent or `ai-voiceover`.
4. **Dual-Column AV Script Breakdown**
   - Segment the locked script into numbered scenes (`S01..Sn`), mapping each segment to:
     - `narration_text` (exact spoken words)
     - `estimated_duration_sec`
     - `visual_direction` (Mode A shot type or Mode B image subject + motion intent)
     - `on_screen_text` (concise headline/callout — max 6-8 words, never duplicating the whole script)
     - `audio_cue` (music shift, SFX accent)
5. **Lock & Handoff**
   - Save clean narration-only script (`02_storyboard/script_locked.md`), TTS-ready text (`02_storyboard/script_vo_clean.txt`), and structured JSON (`02_storyboard/script_breakdown.json`).

## Technical Standards

- **Speaking Rate Benchmarks:**
  - Cinematic / Documentary: `125-145 WPM`
  - Educational / Technical Tutorial: `140-155 WPM`
  - YouTube Long-Form / General: `145-165 WPM`
  - Shorts / Reels / Commercial Ads: `155-175 WPM`
- **Breath & Sentence Length:** Keep spoken sentences under `18 words` on average; separate major ideas with explicit pauses (`0.3-0.8 s`) so editors have clean cut points.
- **TTS Cleanliness (`script_vo_clean.txt`):** Expand ambiguous symbols (`$100` -> `one hundred dollars`, `4K/60fps` -> `4K at 60 frames per second`) and strip markdown/stage directions so TTS engines never speak formatting aloud.
- **Claim Integrity:** Never invent product specifications, statistics, or testimonials not verified in the brief or source documents.

## Expected Outputs

- `02_storyboard/script_locked.md` (human-readable dual-column AV script with stage directions).
- `02_storyboard/script_vo_clean.txt` (clean spoken text ready for human VO or `ai-voiceover`).
- `02_storyboard/script_breakdown.json` (machine-readable scene-by-scene timing and cue manifest).

## Quality-Control Checklist

- [ ] Original script in `01_input_immutable/scripts/` remains untouched.
- [ ] Word count and pause budget match target video duration within `±5%`.
- [ ] Opening hook grabs attention within the category's hook window.
- [ ] Every technical acronym, brand name, and number has unambiguous spoken phrasing in `script_vo_clean.txt`.
- [ ] On-screen text cues complement rather than repeat narration verbatim.
- [ ] Every scene maps cleanly to visual assets (footage or images) and a clear CTA/ending.

## Error Handling

- **Script Exceeds Target Runtime by >15%:** Do not speed up voiceover artificially; present a tightened cut with preserved key messages and log cut lines in `02_storyboard/script_revisions.md`.
- **Missing Product/Factual Details:** Mark gaps explicitly as `[VERIFY: ...]` and request confirmation rather than fabricating specs.
- **Pre-Recorded Voiceover Already Provided:** Lock script text strictly to the actual spoken transcript (via `subtitle-generation` / `footage-analysis`) so storyboard timings match real audio durations rather than estimates.

## Integration with Other Skills

- **Upstream:** `cinematic-storytelling`, `youtube-production`, `reels-and-shorts-production`, `facebook-video-production`, `promotional-video-production`.
- **Downstream:** `visual-storyboarding`, `ai-voiceover`, `cinematic-image-sequencing`, `shot-selection`, `subtitle-generation`.

## Practical Examples

### Structured AV Script Breakdown (`02_storyboard/script_breakdown.json`)
```json
{
  "script_version": "1.0-locked",
  "target_wpm": 155,
  "estimated_total_sec": 30.0,
  "scenes": [
    {
      "scene_id": "S01",
      "beat": "hook",
      "est_start_sec": 0.0,
      "est_duration_sec": 3.2,
      "narration": "Most travel photos sit forgotten on a hard drive.",
      "delivery_note": "Conversational, slight pause after 'forgotten'",
      "visual_cue": "Rapid 3-image montage of travel stills with subtle push-in",
      "on_screen_text": "STOP HIDING YOUR PHOTOS",
      "sfx_cue": "Camera shutter clicks synced to cuts"
    }
  ]
}
```
