---
name: professional-audio-design
description: >-
  Use this skill to clean dialogue/voiceover, layer licensed music and sound
  effects, configure sidechain ducking, balance stems, and master audio to
  broadcast/platform EBU R128 loudness standards.
---

# Professional Audio Design

## Purpose and Responsibilities

`professional-audio-design` engineers clean, intelligible, emotionally dynamic soundtracks across dialogue/voiceover, music beds, ambience, and sound effects (SFX) for both Mode A and Mode B productions.

Responsibilities:
- Clean raw dialogue or voiceovers (high-pass rumble removal, de-noise, gentle EQ presence, compression, de-essing, and breath/click control).
- Spot and layer licensed music (`02_shared_assets/music/`) and SFX (`02_shared_assets/sound_effects/`) to reinforce visual transitions, graphic pops, and emotional beats.
- Mix cleanly using dynamic music ducking under speech so narration is always effortlessly intelligible on both headphones and smartphone speakers.
- Master final stereo mix to exact platform integrated loudness (`LUFS`) and True Peak (`dBTP`) limits, outputting discrete stems alongside the master mix.

## Supported Input Formats

- Voiceover / dialogue tracks (`.wav`, `.flac`, `.aiff`, `.mp3`, `.m4a`) from `01_input_immutable/voiceovers/`, raw footage audio streams, or `03_working/audio/vo_generated/`.
- Licensed music & SFX (`.wav`, `.flac`, `.mp3`) from `02_shared_assets/music/`, `02_shared_assets/sound_effects/`, or `01_input_immutable/music/`.
- Storyboard/edit timing cues (`02_storyboard/storyboard.json`, `03_working/timelines/timeline_locked.json`).

## Required Tools

Verify tool availability before executing audio processing or claiming mastering completion.

- **Verified Native Antigravity Tools:** `read_file` (multimodal audio playback/listening review for `.wav`, `.mp3`, `.m4a`, `.flac`, `.ogg`), `write_file`, `edit_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` (`highpass`, `afftdn`, `equalizer`, `acompressor`, `sidechaincompress`, `alimiter`, `loudnorm`, `ebur128`, `amix`).
  - Conda `video-production` Python (`conda activate video-production`: `numpy`, `scipy`) for envelope automation, silence analysis, FFT sync, and stem assembly (using SciPy + FFmpeg rather than legacy `pydub`, which relies on `audioop` removed in Python 3.13).
  - **If FFmpeg is missing:** Output `audio_mix_plan.json` and exact FFmpeg filtergraph commands, report `BLOCKED: workspace FFmpeg unavailable`, and halt processing.

## Step-by-Step Execution Workflow

1. **Audio Inventory & Licensing Check**
   - Inspect all voice, dialogue, music, and SFX assets via `ffprobe` (sample rate, bit depth, channels, clipping check).
   - Confirm every music/SFX track is cleared for monetization in `02_shared_assets/` or `01_input_immutable/` before mixing.
2. **Sample-Rate & Format Normalization**
   - Convert all working audio assets to uncompressed `48 kHz / 24-bit PCM WAV` (`pcm_s24le`) inside `03_working/audio/stems/` so zero sync drift or generational MP3 artifacts occur during mixing.
3. **Dialogue / Voiceover Cleanup Chain**
   - Apply vocal polish chain cleanly (adjusting conservatively to avoid robotic artifacts):
     - High-pass filter at `75-90 Hz` (removes mic rumble/handling noise)
     - Mild broadband noise reduction only if noise floor exceeds `-48 dBFS`
     - Gentle EQ: slight cut around `250-350 Hz` (`-1.5 to -2.5 dB`) for mud reduction; subtle presence boost around `3-5 kHz` (`+1.5 to +2.5 dB`)
     - Vocal compression (`ratio 3:1`, `attack 10 ms`, `release 100 ms`, `3-6 dB` gain reduction)
     - Output clean vocal stem: `03_working/audio/stems/stem_vo.wav`.
4. **Music & SFX Spotting + Dynamic Ducking**
   - Cut music cleanly on musical bar/beat boundaries (fade outs `0.8-2.0 s`; never chop mid-phrase).
   - Place subtle SFX risers, whooshes, camera clicks, or UI ticks synced to graphic entrances and key cuts (`-18 to -12 dB` relative to dialogue).
   - Apply sidechain ducking so music sits at `-22 to -18 dB` under speech and rises naturally to `-10 to -8 dB` during non-spoken visual intros, montages, or end cards.
5. **Two-Pass Loudness Mastering & Verification**
   - Run FFmpeg two-pass `loudnorm` targeting platform loudness standards, then measure with `ebur128` to confirm exact `Integrated LUFS`, `LRA`, and `True Peak`.
   - Listen to `03_working/audio/master_mix.wav` via `read_file` to verify clarity, balance, zero distortion, and smooth fades.

## Technical Standards

- **Working Master Format:** `48,000 Hz`, `24-bit` stereo WAV (`pcm_s24le`).
- **Delivery Loudness Targets (EBU R128 / ITU-R BS.1770-4):**
  - **YouTube Long-Form / Shorts / Instagram Reels / Facebook:** `-14.0 LUFS` (`±1.0 LU`), True Peak `<= -1.0 dBTP`.
  - **Podcast-Style Tutorials / Voice-Heavy Educational:** `-16.0 LUFS` (`±1.0 LU`), True Peak `<= -1.0 dBTP`.
  - **Commercial Broadcast (if requested):** `-24.0 LUFS` (`±0.5 LU`), True Peak `<= -2.0 dBTP`.
- **Loudness Range (LRA):** `4-9 LU` for social/commercial/educational; up to `12 LU` for cinematic storytelling.
- **Zero Clipping & Pops:** Apply `15-30 ms` micro-fades on every audio edit boundary; zero digital overs (`0 dBFS`).
- **Mono Compatibility:** Verify stereo mix collapses cleanly to mono (smartphone speakers) with no phase cancellation.

## Expected Outputs

- `03_working/audio/audio_mix_plan.json` (stem timings, gain targets, ducking parameters, license references).
- `03_working/audio/stems/stem_vo.wav`, `stem_music.wav`, `stem_sfx.wav` (isolated mix stems for rapid revisions).
- `03_working/audio/master_mix.wav` (final mastered 48 kHz / 24-bit stereo WAV).
- `03_working/audio/loudness_report.json` (measured Integrated LUFS, LRA, and True Peak).

## Quality-Control Checklist

- [ ] Dialogue/VO is crisp, centered, and completely intelligible over music on phone speakers.
- [ ] Integrated loudness is within `±1.0 LU` of target and True Peak is `<= -1.0 dBTP`.
- [ ] Zero audible clicks, pops, harsh sibilance, pumping artifacts, or abrupt music cuts.
- [ ] Audio sample rate is locked at `48 kHz` with zero drift against picture.
- [ ] Every music and SFX file is license-verified (no watermarked preview tracks).
- [ ] Separate stems (`vo`, `music`, `sfx`) are preserved for future localization or revision.

## Error Handling

- **Severely Clipped or Distorted Source Audio:** Flag unrecoverable distortion in `audio_mix_plan.json` immediately; apply conservative limiting and recommend re-recording or `ai-voiceover` replacement rather than over-processing into metallic artifacts.
- **Unlicensed or Watermarked Music Detected:** Reject track immediately and select a cleared track from `02_shared_assets/music/`.
- **Mono Voice Track Mixed Into Stereo Bed:** Explicitly pan/upmix mono VO to dual-mono center (`pan=stereo|c0=c0|c1=c0`) so voice never plays out of only the left speaker.

## Integration with Other Skills

- **Upstream:** `ai-voiceover`, `footage-analysis`, `video-editing`, `cinematic-storytelling`.
- **Parallel:** `audio-video-synchronization`, `motion-graphics` (syncing SFX to graphic animations).
- **Downstream:** `subtitle-generation`, `video-optimization`, `video-quality-control`.

## Practical Examples

### FFmpeg Vocal Cleanup + Sidechain Music Ducking + Loudness Measurement
```powershell
# 1. Clean VO to 48kHz stereo centered WAV
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "01_input_immutable\voiceovers\narration.wav" -af "highpass=f=80,equalizer=f=280:t=q:w=1.2:g=-2,equalizer=f=4000:t=q:w=1.5:g=2,acompressor=threshold=-18dB:ratio=3:attack=10:release=100:makeup=3,pan=stereo|c0=c0|c1=c0" -ar 48000 -c:a pcm_s24le "03_working\audio\stems\stem_vo.wav"

# 2. Measure EBU R128 loudness on master mix
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "03_working\audio\master_mix.wav" -af "ebur128=peak=true" -f null -
```
