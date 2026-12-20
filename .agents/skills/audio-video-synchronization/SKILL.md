---
name: audio-video-synchronization
description: >-
  Use this skill to synchronize dual-system audio (external mic/recorder to
  camera video), fix VFR audio drift, lock Mode B visual cuts to voiceover and
  music beats, and verify lip-sync accuracy within ±15 ms.
---

# Audio-Video Synchronization

## Purpose and Responsibilities

`audio-video-synchronization` guarantees rock-solid temporal alignment between picture and sound across both Mode A (dual-system camera + external recorder sync, multi-cam alignment, VFR drift repair) and Mode B (locking image transitions, motion peaks, and SFX hits to voiceover words and musical beats).

Responsibilities:
- Align external high-quality microphone recordings (`.wav`) to camera scratch audio using waveform cross-correlation or slate/clap transients, replacing noisy camera audio cleanly.
- Detect and eliminate progressive A/V sync drift caused by Variable Frame Rate (VFR) capture or `44.1 kHz` vs. `48 kHz` clock mismatch.
- Verify lip-sync tolerance (`<= ±15 ms` ideal; `<= ±40 ms` hard ceiling) across the start, middle, and end of every dialogue timeline.
- Align Mode B cuts, graphic reveals, and SFX hits tightly to voiceover timestamps and music tempo grids.

## Supported Input Formats

- Camera raw footage with scratch audio (`.mp4`, `.mov`, `.mkv`) in `01_input_immutable/raw_videos/`.
- External recorder audio or voiceover tracks (`.wav`, `.flac`, `.mp3`, `.m4a`) in `01_input_immutable/voiceovers/` or `03_working/audio/`.
- Word-level timestamps (`05_subtitles/transcript_raw.json`) and timeline specs (`03_working/timelines/timeline.json`).

## Required Tools

Verify tool availability before executing automated waveform sync or drift repair.

- **Verified Native Antigravity Tools:**
  - `read_file` (multimodal video+audio playback inspection of start/mid/end sync check segments).
  - `write_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` (audio extraction, `itsoffset`, `adelay`, `aresample=async=1`, CFR conversion, muxing).
  - Conda `video-production` Python (`conda activate video-production`: `numpy`, `scipy.signal.correlate`) for millisecond-accurate FFT cross-correlation between scratch camera audio and external WAV audio.
  - **If FFmpeg/Python audio tools are missing:** Log required sync diagnostics and stop before muxing; never claim sync verification without inspecting or measuring the stream.

## Step-by-Step Execution Workflow

1. **Drift & Stream Telemetry Audit**
   - Probe video and audio stream durations, `start_time` offsets, frame-rate constancy (CFR vs. VFR), and audio sample rate (`48 kHz` standard for video).
   - Flag any clip where `|video_duration - audio_duration| > 0.05 s` or where `r_frame_rate != avg_frame_rate`.
2. **VFR Repair (Before Any Sync or Cutting)**
   - If source footage is VFR (phones, screen captures), conform a working CFR copy into `03_working/proxies/<clip>_cfr.mov` using `-vsync cfr -r <target_fps> -af aresample=async=1:first_pts=0 -ar 48000` so timestamps lock permanently before editing.
3. **Dual-System External Audio Alignment (Mode A)**
   - Extract mono `16 kHz` scratch audio from the camera clip and the external mic WAV.
   - Compute exact lag offset (`delta_ms`) using FFT cross-correlation (`scipy.signal.fftconvolve` / `correlate`) or inspect visible clap/slate spike waveforms.
   - Verify offset at **both** the beginning and end of long clips (`> 10 min`) to catch clock-drift (e.g., `0.01%` crystal drift over 30 minutes = `180 ms` drift, fixable with subtle `asetrate`/`aresample` or micro-edits during pauses).
   - Mux clean external `48 kHz / 24-bit WAV` onto the video with exact `-itsoffset` / `adelay` into `03_working/timelines/<clip>_synced.mov` (leaving `01_input_immutable/` untouched).
4. **Voiceover & Music Beat Alignment (Mode B & Motion Graphics)**
   - Map spoken clause timestamps (`vo_timing_map.json` / `transcript_raw.json`) and music downbeats to visual cut points in `timeline.json`.
   - Land visual cuts slightly early (`1-2 frames` / `33-66 ms` before a strong vocal/drum transient), which human perception reads as tighter and punchier than late cuts.
5. **Three-Point Lip-Sync Verification (`read_file`)**
   - Inspect `5-second` test windows at the **start**, **midpoint**, and **end** of the rendered timeline using `read_file` (video frames + audio) on hard plosive consonants (`P`, `B`, `T`, `K`) or clap/SFX hits to confirm locked sync end-to-end.

## Technical Standards

- **Lip-Sync Target:** `<= ±15 ms` (`±0.5 frame` at `30 fps`); hard QC fail beyond `±40 ms`.
- **Audio Sample Rate:** Strictly `48,000 Hz` across all synced video timelines (`44.1 kHz` audio must be cleanly resampled to `48 kHz`).
- **Stream Duration Match:** Final muxed video and audio streams must match duration within `<= 50 ms` (`±1-2 frames`).
- **Zero Destructive Source Edits:** Always write synced masters to `03_working/`, never overwriting `01_input_immutable/`.

## Expected Outputs

- `03_working/analysis/sync_report.json` (measured offsets in ms, VFR flags, clock-drift checks, and verification results).
- `03_working/timelines/<clip>_synced.mov` (synced working clips when FFmpeg is verified).

## Quality-Control Checklist

- [ ] All VFR sources were conformed to CFR prior to timeline editing.
- [ ] External recorder audio is aligned within `±15 ms` at start, middle, and end of long recordings.
- [ ] All audio tracks are resampled cleanly to `48 kHz`.
- [ ] Camera scratch audio is muted once external mic sync is confirmed (preventing hollow phase/echo doubling).
- [ ] Three-point multimodal check via `read_file` verified crisp lip-sync and SFX timing.

## Error Handling

- **Progressive Drift Over Long Interviews (>15 min):** Measure offset at start (`t0`) and end (`t1`); compute exact drift ratio `r = 1 + (offset_end - offset_start) / duration` and resample audio cleanly or nudge sync invisibly during natural speech silences.
- **Cross-Correlation Fails (Too Much Camera Wind Noise / No Scratch Audio):** Fall back to visual slate/clap frame alignment or first-plosive syllable alignment, verify visually via `read_file`, and log manual offset in `sync_report.json`.
- **Echo/Phase Doubling After Mux:** Ensure `-map 0:v:0 -map 1:a:0` explicitly drops the original camera scratch audio stream (`0:a`).

## Integration with Other Skills

- **Upstream:** `footage-analysis`, `ai-voiceover`, `shot-selection`.
- **Parallel:** `timeline-editing`, `professional-audio-design`.
- **Downstream:** `subtitle-generation`, `video-optimization`, `video-quality-control`.

## Practical Examples

### FFmpeg Dual-System Sync Mux With Exact Delay (`+142 ms` Audio Offset)
```powershell
# Replaces camera scratch audio (0:a) with external mic WAV (1:a) delayed by 142 ms
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "01_input_immutable\raw_videos\camA.mov" -i "01_input_immutable\voiceovers\ext_mic.wav" -map 0:v:0 -map 1:a:0 -c:v copy -af "adelay=142|142,aresample=48000" -c:a pcm_s24le -shortest "03_working\timelines\camA_synced.mov"
```
