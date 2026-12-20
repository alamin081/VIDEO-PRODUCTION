---
name: ai-image-animation
description: >-
  Use this skill to plan, prompt, invoke (only when a verified AI Image-to-Video
  tool or API is configured), and quality-check AI-animated video clips from
  source still images in Mode B or hybrid productions.
---

# AI Image Animation

## Purpose and Responsibilities

`ai-image-animation` transforms selected hero still images into natural, cinema-grade animated video shots (subtle camera dolly, environmental motion like wind/water/steam/light drift, gentle subject motion) using **strictly verified** AI Image-to-Video (I2V) providers—while preserving subject fidelity, resolution honesty, and visual continuity.

Responsibilities:
- Verify whether an actual AI I2V provider/API (e.g., Gemini/Veo, Runway, Kling, Luma) is configured and reachable in the workspace before promising or executing any AI animation.
- Author disciplined, physics-grounded motion prompts that preserve source composition, faces, products, and typography without warping or hallucinating artifacts.
- Log every generation prompt, seed, provider, model version, resolution, and cost metric in `03_working/ai_i2v_and_depth/prompts_and_seeds.json` and `10_logs/ai_usage/`.
- Enforce strict quality rejection and fallback to `image-parallax-effects` or `ken-burns-effects` whenever an AI clip distorts faces, logos, hands, or geometry.

## Supported Input Formats

- High-resolution keyframe stills (`.png`, `.jpg`, `.webp`) from `01_input_immutable/images_and_photos/` (or pre-cropped aspect-matched stills in `03_working/ai_i2v_and_depth/input_crops/`).
- Motion intent & duration specs from `02_storyboard/motion_plan.json`.

## Required Tools

**Strict Verification Rule:** Do **NOT** claim AI video animation capability unless a real provider tool/script AND valid credentials are verified in the workspace.

- **Verified Native Antigravity Tools:**
  - `read_file` (mandatory frame-by-frame multimodal inspection of generated `.mp4` clips to catch warping/morphing artifacts).
  - `write_file`, `run_command`.
- **Workspace-Local External Tools & Providers (Must Be Verified Before Execution):**
  - Workspace Python adapter (`07_scripts/python/` or future workspace MCP bridge) + configured API key in workspace `.env` (e.g., `GEMINI_API_KEY` / Vertex Veo, `RUNWAY_API_KEY`, `KLING_API_KEY`, `LUMA_API_KEY`).
  - `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` to probe native output resolution/FPS and conform CFR into `03_working/motion_clips/`.
  - **Note on Local Hardware:** The verified host GPU (NVIDIA RTX 4050, 6 GB VRAM) is insufficient for production-grade local 1080p/4K video diffusion models; cloud APIs are required for production AI I2V.
  - **If no verified I2V tool/API is configured:** Do NOT simulate or claim AI animation. Output complete, ready-to-run I2V prompt specs (`prompts_and_seeds.json`), state clearly `AI I2V provider not configured`, and route the shot to `image-parallax-effects` or `ken-burns-effects`.

## Step-by-Step Execution Workflow

1. **Provider & Capability Preflight**
   - Check whether a workspace I2V adapter script/MCP tool exists and whether the required API key is set in workspace `.env` (never print secret values).
   - Confirm the provider's native output resolution (typically `720p` or `1080p`, rarely native `4K`). If native output is `<= 1080p`, enforce the workspace **no-auto-upscale** rule (project master cannot claim 4K if fed 720p/1080p AI clips).
2. **Pre-Crop Input Still to Exact Target Aspect**
   - Crop a working copy of the source still to the exact target aspect ratio (`16:9`, `9:16`, `1:1`, `4:5`) before sending to the I2V API so the model does not hallucinate borders or distort framing.
3. **Disciplined Motion Prompt Engineering**
   - Specify **only motion and physics** (the image already defines the subject/style):
     - Camera motion: single clean move (`slow smooth dolly-in`, `gentle subtle tripod pan left`, `locked-off tripod`).
     - Environmental motion: restrained, plausible secondary physics (`soft steam rising`, `subtle breeze moving leaves`, `slow light shift`).
     - Explicit negative constraints: `no text distortion, no extra limbs, preserve exact product label and facial geometry, no sudden morphing, natural lighting`.
4. **Generation, Logging & Technical Probe**
   - Invoke the verified provider adapter, saving raw outputs to `03_working/ai_i2v_and_depth/raw_i2v/SH###_take<N>.mp4`.
   - Record full metadata (model, prompt, seed, duration, native width/height, FPS) in `prompts_and_seeds.json` and append usage entry to `10_logs/ai_usage/`.
   - Probe with `ffprobe` to verify native resolution and FPS.
5. **Multimodal Artifact Inspection & Take Selection**
   - Inspect every candidate clip using `read_file` (sampled frames at `2 FPS` or higher) checking specifically for: melting faces/hands, garbled product logos/labels, shimmering backgrounds, unnatural speed, or trailing morphs at the last 0.5 seconds.
   - Trim cleanly to the artifact-free window (often trimming the final `0.3-0.5 s` where diffusion drift occurs), conform exact CFR via FFmpeg, and export to `03_working/motion_clips/SH###.mov`.

## Technical Standards

- **Clip Length Sweet Spot:** Target `3-5 seconds` per I2V generation; longer single-shot generations significantly raise morphing risk.
- **Product & Brand Protection:** Never allow AI I2V to warp readable product labels, logos, or UI text—use locked camera or composite real crisp product overlays on top, or use `image-parallax-effects` instead.
- **Resolution Honesty:** Reject any clip below `720p` for `1080p` delivery; never silently upscale `720p/1080p` AI clips into a `4K` deliverable.
- **Reproducibility:** Every accepted clip must have its exact prompt, input crop, provider, model ID, and seed recorded in `prompts_and_seeds.json`.

## Expected Outputs

- `03_working/ai_i2v_and_depth/prompts_and_seeds.json` (prompt log, seeds, take verdicts, resolution telemetry).
- `03_working/ai_i2v_and_depth/raw_i2v/SH###_take<N>.mp4` (when a verified I2V provider is configured and invoked).
- `03_working/motion_clips/SH###.mov` (trimmed, CFR-conformed accepted clip ready for `timeline.json`).

## Quality-Control Checklist

- [ ] Provider/tool availability was verified before invoking; zero fabricated outputs.
- [ ] Source image inside `01_input_immutable/` was never modified.
- [ ] Multimodal `read_file` check confirmed zero face/hand distortion, label garbling, or background melting.
- [ ] Native output resolution satisfies project resolution policy (no unapproved upscaling).
- [ ] Clip duration, FPS, and color tone match adjacent Mode B shots (`visual-consistency`).
- [ ] Prompt, provider, and cost metadata logged without exposing API secrets.

## Error Handling

- **No Verified AI I2V Provider Configured:** Explicitly report the gap and fall back cleanly to `image-parallax-effects` or `ken-burns-effects` (do not stall the entire production unless the user explicitly requires cloud AI I2V).
- **Repeated Warping / Hallucination After 2 Takes:** Do not burn endless API credits—switch that shot to `image-parallax-effects` or `ken-burns-effects` and note the reason in `prompts_and_seeds.json`.
- **Output Resolution Below Target (e.g., 720p Clip in 1080p Timeline):** Do not silently upscale; either switch to a verified 1080p-capable provider, use picture-in-picture/split layout, or replace the shot with a crisp native 1080p Ken Burns/parallax render.

## Integration with Other Skills

- **Upstream:** `image-to-video`, `visual-storyboarding`, `cinematic-image-sequencing`.
- **Fallback Peers:** `image-parallax-effects`, `ken-burns-effects`.
- **Downstream:** `visual-consistency`, `video-editing`, `professional-color-grading`, `video-quality-control`.

## Practical Examples

### Prompt & Seed Record (`03_working/ai_i2v_and_depth/prompts_and_seeds.json`)
```json
{
  "shot_id": "SH003",
  "input_crop": "03_working/ai_i2v_and_depth/input_crops/SH003_16x9.png",
  "provider": "unconfigured_pending_setup",
  "motion_prompt": "Very slow smooth dolly-in toward the espresso cup on the wooden counter. Gentle natural steam rises lazily from the cup. Warm morning sunlight remains steady. Preserve exact cup geometry and saucer position; no morphing, no camera shake.",
  "duration_sec": 4.0,
  "fallback_skill": "image-parallax-effects",
  "status": "awaiting_verified_provider_or_fallback_approval"
}
```
