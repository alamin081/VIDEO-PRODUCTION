---
name: subtitle-generation
description: >-
  Use this skill to transcribe speech with word-level timestamps, proofread
  against locked scripts, export standard .srt/.vtt closed captions, and build
  safe-zone-compliant styled .ass or animated captions for every platform.
---

# Subtitle Generation

## Purpose and Responsibilities

`subtitle-generation` generates accurate, readable, properly timed closed captions (`.srt`, `.vtt`) and platform-styled burned-in captions (`.ass` or Remotion kinetic captions) for Mode A dialogue/interviews and Mode B voiceovers.

Responsibilities:
- Extract exact word-level speech timestamps from mastered dialogue/VO audio.
- Reconcile ASR output against `02_storyboard/script_locked.md` to eliminate brand-name, technical-term, and punctuation errors.
- Format subtitles to strict reading-speed (CPS) and line-length standards for long-form accessibility and short-form mobile retention.
- Position burned-in captions strictly inside verified platform safe zones (`16:9`, `9:16`, `1:1`, `4:5`) without colliding with lower thirds or UI icons.

## Supported Input Formats

- Mastered voiceover stem (`03_working/audio/stems/stem_vo.wav`) or audio track from `03_working/audio/master_mix.wav` / raw footage.
- Locked reference script (`02_storyboard/script_locked.md`) for orthographic proofreading.
- Brand typography & color rules (`02_shared_assets/brand_assets/`, `02_shared_assets/fonts/`).
- Subtitle style templates (`03_templates/subtitle_styles/`).

## Required Tools

Verify tool availability before running transcription or subtitle burn-in.

- **Verified Native Antigravity Tools:** `read_file` (audio/video transcript inspection and rendered caption visual review), `write_file`, `edit_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - Conda `video-production` Python (`conda activate video-production`) with `faster-whisper` (uses local NVIDIA RTX 4050 GPU/int8) + `srt` / `pysubs2` for word-level transcription and `.srt`/`.vtt`/`.ass` formatting.
  - `08_tools/ffmpeg/bin/ffmpeg.exe` (`subtitles` / `ass` filter with `libass`) for burned-in caption rendering.
  - Optional: Workspace Remotion (`motion-graphics`) for word-by-word kinetic social captions.
  - **If `faster-whisper` is not installed yet:** Report `BLOCKED: local faster-whisper not installed in Conda video-production` (do not fabricate fake timestamps unless manually aligning short audio inspected via `read_file`, and explicitly label manual timing estimates).

## Step-by-Step Execution Workflow

1. **Clean Speech Stem Selection**
   - Always transcribe from the isolated dialogue/VO stem (`stem_vo.wav`) rather than a music-heavy master mix to maximize timestamp accuracy.
2. **Word-Level Transcription**
   - Run `faster-whisper` (e.g., `medium` or `small` int8 on CUDA) with `word_timestamps=True` and save raw output to `05_subtitles/transcript_raw.json`.
3. **Script Reconciliation & Copy Proofing**
   - Compare `transcript_raw.json` against `02_storyboard/script_locked.md`.
   - Correct proper nouns, product names, technical terms, numbers, and punctuation while preserving the exact spoken word timestamps (never insert unspoken words).
4. **Caption Segmentation by Format**
   - **Closed Captions (`.srt` / `.vtt` — YouTube Long-Form, Facebook, Web):**
     - Max `42 characters per line`, max `2 lines`, balanced line breaks at natural grammatical clauses (never split a preposition or article at line end).
     - Reading speed `<= 17-20 characters/second (CPS)`, minimum display duration `1.0 s`, maximum `6.0 s`.
   - **Short-Form Burned-In Captions (`.ass` / Kinetic — Reels, Shorts, Ads):**
     - `2-4 words` per rhythmic phrase (`1-2 short lines`), word-level highlight emphasis synced to speech onset.
     - Positioned inside the `9:16` safe zone (above bottom `380 px`, below top `220 px`, clear of right `160 px` icon column).
5. **Collision Audit & Visual Render Check**
   - Cross-check caption timecodes against `03_working/motion_graphics/graphics_cue_sheet.json`: shift caption vertical margin temporarily when a lower third is active.
   - Render a preview frame/clip and verify legibility and sync using `read_file`.

## Technical Standards

- **Encoding:** Strictly `UTF-8` (no broken smart-quote mojibake).
- **Timestamp Precision:** Millisecond format (`HH:MM:SS,mmm` for `.srt`; `HH:MM:SS.mmm` for `.vtt`; `H:MM:SS.cc` for `.ass`).
- **Sync Tolerance:** Word/phrase onset within `±50 ms` of actual acoustic speech onset.
- **Legibility Styling (Burned-In):**
  - Clean sans-serif licensed font from `02_shared_assets/fonts/`.
  - High contrast: crisp white/off-white text (`#FFFFFF`) with dark outline (`2-3 px`) + subtle soft shadow or semi-transparent box (`rgba(0,0,0,0.65)`), plus optional brand accent color on emphasized keywords.
- **Deliverable Separation:** Always deliver a **clean (textless-caption) master** alongside any burned-in version, plus separate `.srt` and `.vtt` sidecar files.

## Expected Outputs

- `05_subtitles/transcript_raw.json` (word-level ASR timestamps).
- `05_subtitles/<project>.srt` (platform closed-caption upload file).
- `05_subtitles/<project>.vtt` (web/player caption file).
- `05_subtitles/<project>_styled.ass` (styled burn-in script with safe-zone margins).
- `04_previews/<project>_subtitled_check.mp4` (when FFmpeg is verified).

## Quality-Control Checklist

- [ ] 100% spelling accuracy on brand names, technical terms, and numbers.
- [ ] Zero subtitle timing overlaps, negative durations, or drift > `±50 ms`.
- [ ] Closed captions stay `<= 42 chars/line`, `<= 2 lines`, and comfortable CPS (`<= 20 CPS`).
- [ ] Burned-in captions stay strictly inside `16:9` / `9:16` / `1:1` / `4:5` safe zones and never overlap lower thirds.
- [ ] Clean master without burned-in captions is preserved alongside the burned-in deliverable.

## Error Handling

- **Missing Local ASR Tool:** Report exact missing dependency (`faster-whisper` in Conda `video-production`), do not invent fake word-level timings, and pause until provisioned.
- **Heavy Background Music Causing Missed Words:** Switch input to `03_working/audio/stems/stem_vo.wav`; if only mixed audio exists, flag low-confidence segments (`avg_logprob < -0.7`) for manual review.
- **Font Fallback During FFmpeg `ass` Burn-In:** Explicitly pass `fontsdir='02_shared_assets/fonts'` to FFmpeg's `ass` filter so `libass` loads the exact licensed brand font.

## Integration with Other Skills

- **Upstream:** `script-writing`, `ai-voiceover`, `professional-audio-design`, `audio-video-synchronization`.
- **Parallel:** `motion-graphics`, `scene-composition`.
- **Downstream:** `youtube-production`, `reels-and-shorts-production`, `facebook-video-production`, `promotional-video-production`, `video-optimization`, `video-quality-control`.

## Practical Examples

### FFmpeg Styled `.ass` Burn-In Using Workspace Fonts (When FFmpeg Is Verified)
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "03_working\color\graded_master.mov" -vf "ass='05_subtitles/project_styled.ass':fontsdir='02_shared_assets/fonts'" -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a copy "04_previews\subtitled_check.mp4"
```

### Example `.srt` Block (Clean 2-Line Grammatical Break)
```srt
1
00:00:00,120 --> 00:00:02,840
Every great edit starts long before
you drop the first clip on a timeline.
```
