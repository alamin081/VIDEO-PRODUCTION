---
name: ai-voiceover
description: >-
  Use this skill to generate, pace, verify, and prepare natural-sounding AI
  voiceover narration from locked scripts using strictly verified workspace TTS
  tools or configured cloud voice APIs when no human voiceover is supplied.
---

# AI Voiceover

## Purpose and Responsibilities

`ai-voiceover` produces clear, natural, properly paced voiceover tracks (`48 kHz / 24-bit WAV`) for Mode B (and optional Mode A narration) whenever the user has not provided a recorded human voiceover—strictly using verified local or API TTS engines and never claiming generation without an active tool.

Responsibilities:
- Check first whether a human voiceover already exists in `01_input_immutable/voiceovers/` (human recordings take priority unless the user explicitly requests AI replacement).
- Verify available TTS backends (e.g., `edge-tts` in Conda environment `video-production`, or configured cloud API keys in `.env` for ElevenLabs, OpenAI TTS, Google Cloud / Gemini TTS).
- Prepare pronunciation-safe text chunks with controlled pacing and intentional breath pauses between scenes.
- Audit generated audio via `read_file` for mispronunciations, robotic cadence, clipped syllables, or unnatural pauses before handing off to `professional-audio-design`.

## Supported Input Formats

- Clean narration script (`02_storyboard/script_vo_clean.txt`) and scene timing breakdown (`02_storyboard/script_breakdown.json`).
- Pronunciation dictionary (`02_shared_assets/brand_assets/pronunciation_glossary.json` if present).
- Voice persona & pacing directives (`02_storyboard/director_treatment.md`).

## Required Tools

**Strict Verification Rule:** Never claim TTS generation capability without verifying that a real TTS package or API adapter is installed and runnable inside the workspace.

- **Verified Native Antigravity Tools:**
  - `read_file` (mandatory listening review of generated `.wav`/`.mp3` files to verify pronunciation, emotion, and natural cadence).
  - `write_file`, `run_command`.
- **Workspace-Local External Tools & Providers (Must Be Verified Before Use):**
  - **Baseline Local/Free Adapter:** Conda environment `video-production` (`conda activate video-production`) Python with `edge-tts` (requires network access when invoked) + `08_tools/ffmpeg/bin/ffmpeg.exe` to transcode into `48 kHz / 24-bit WAV`.
  - **Premium Cloud TTS Adapters (Optional):** Workspace Python adapter + valid key in `.env` (`ELEVENLABS_API_KEY`, `OPENAI_API_KEY`, or Google Cloud/Gemini TTS).
  - **If no TTS engine is installed/configured:** Produce `02_storyboard/script_vo_clean.txt` and `03_working/audio/vo_generation_plan.json`, report `BLOCKED: no verified TTS engine installed in Conda video-production or configured in .env`, and wait for tool setup or human VO upload.

## Step-by-Step Execution Workflow

1. **Human VO Check & Tool Preflight**
   - Inspect `01_input_immutable/voiceovers/`. If a clean human VO is already provided, skip generation and route directly to `professional-audio-design`.
   - Verify which TTS backend is installed/configured inside Conda `video-production` / `.env` and confirm network permission if cloud/edge TTS is used.
2. **Pronunciation & Phrasing Pre-Pass**
   - Load `02_storyboard/script_vo_clean.txt`.
   - Verify brand names, acronyms (`API`, `4K`, `HDR`), currency, URLs, and numbers are spelled phonetically or formatted cleanly for the target TTS engine.
   - Split script into logical scene segments (`S01..Sn`) so individual lines can be regenerated cleanly if one word mispronounces—and so exact inter-scene pauses (`0.35-0.80 s`) can be assembled deterministically.
3. **Voice Casting & Parameter Lock**
   - Match voice tone, gender, accent, and speaking rate (`-10%` to `+10%`) to content category (e.g., warm/unhurried for cinematic storytelling; crisp/energetic for Shorts/Reels/ads; calm/articulate for technical tutorials).
   - Lock one consistent voice ID and stability settings across the entire project.
4. **Segment Generation & WAV Normalization**
   - Generate scene audio clips into `03_working/audio/vo_generated/S##_raw.<ext>`.
   - Convert every segment to uncompressed `48 kHz / 24-bit mono/dual-mono WAV` via FFmpeg, trim awkward leading/trailing silence (`leaving 60 ms pad`), and stitch scene segments with scripted pause durations into `03_working/audio/vo_generated/vo_assembled.wav` plus a scene timestamp map (`vo_timing_map.json`).
5. **Perceptual Listening Review (`read_file`)**
   - Listen to `vo_assembled.wav` via `read_file` to verify zero mispronunciations, robotic artifacts, swallowed endings, or rushed clauses; re-generate only flawed scenes if needed.

## Technical Standards

- **Output Format:** `48,000 Hz`, `24-bit` WAV (`pcm_s24le`), clean centered signal (`-18 to -14 dBFS` nominal pre-mastering peaks, zero clipping).
- **Natural Pacing:** Avoid extreme speed-ups (`> 1.15x`) that produce pitch/formant artifacts; tighten the script instead via `script-writing`.
- **Scene-Segmented Assembly:** Always retain per-scene WAV files (`S01.wav..Snn.wav`) alongside the full stitched track so timeline timing adjustments never require full re-generation.
- **Transparency & Logging:** Record voice engine, voice ID, text hash, and character count in `03_working/audio/vo_generation_log.json` and `10_logs/ai_usage/` (never logging API keys).

## Expected Outputs

- `03_working/audio/vo_generated/S##.wav` (individual clean scene takes).
- `03_working/audio/vo_generated/vo_assembled.wav` (full narration track ready for `professional-audio-design`).
- `03_working/audio/vo_timing_map.json` (exact start/end seconds of every scene for storyboard & timeline locking).

## Quality-Control Checklist

- [ ] Verified whether human VO was supplied before invoking TTS.
- [ ] Active TTS backend/API was verified before execution (zero fabricated outputs).
- [ ] Every brand name, technical term, and number is pronounced accurately (confirmed via `read_file` audio review).
- [ ] Natural breath spacing between sentences and scenes—no rushed run-ons or awkward multi-second dead gaps.
- [ ] Consistent vocal timbre and loudness across all scenes.
- [ ] Exported as `48 kHz / 24-bit WAV` with exact scene timing map saved.

## Error Handling

- **No TTS Backend Available:** Report the exact missing tool (`edge-tts` in Conda `video-production` or cloud API key in `.env`), deliver clean `script_vo_clean.txt`, and pause cleanly.
- **Mispronounced Brand Name or Acronym:** Apply phonetic respelling (e.g., `Antigravity` / `Kling` / `OAuth -> Oh-Auth`) in a working TTS copy (never altering `script_locked.md` used for subtitles!) and regenerate only that scene segment.
- **Voice Quality Drift Across Long Scripts:** Keep individual synthesis chunks under `800-1,200 characters` and normalize RMS loudness per segment before stitching.

## Integration with Other Skills

- **Upstream:** `script-writing`, `cinematic-storytelling`.
- **Downstream:** `professional-audio-design`, `image-to-video` (locks real Mode B visual timings), `subtitle-generation`, `audio-video-synchronization`, `video-quality-control`.

## Practical Examples

### Scene Timing Map Output (`03_working/audio/vo_timing_map.json`)
```json
{
  "engine": "verified_provider_id",
  "voice_id": "en-US-AndrewMultilingualNeural",
  "sample_rate_hz": 48000,
  "total_duration_sec": 31.42,
  "segments": [
    { "scene_id": "S01", "file": "03_working/audio/vo_generated/S01.wav", "start_sec": 0.25, "end_sec": 3.65, "pause_after_sec": 0.45 },
    { "scene_id": "S02", "file": "03_working/audio/vo_generated/S02.wav", "start_sec": 4.10, "end_sec": 9.80, "pause_after_sec": 0.50 }
  ]
}
```
