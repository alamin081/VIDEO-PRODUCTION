---
name: professional-color-grading
description: >-
  Use this skill to perform color space verification, primary shot matching,
  skin-tone preservation, creative LUT grading, and Rec.709 color-pipeline
  standardization for Mode A footage and Mode B image sequences.
---

# Professional Color Grading

## Purpose and Responsibilities

`professional-color-grading` ensures visual polish, tonal consistency, natural skin tones, and broadcast-accurate Rec.709 color delivery across mixed cameras (Mode A) or heterogeneous still photography sets (Mode B).

Responsibilities:
- Audit source color spaces, transfer characteristics, and bit depths (`Rec.709`, `sRGB`, camera `Log` profiles like S-Log3/C-Log/V-Log, HDR/HLG/PQ) before grading.
- Separate **Primary Color Correction** (exposure, contrast, white balance, saturation matching across shots) from **Secondary / Creative Look** (brand LUT, filmic roll-off, subtle mood).
- Preserve natural skin tones and accurate brand/product colors (critical for product promos and commercials).
- Tag exported video streams accurately (`bt709`) so players on Windows, macOS, YouTube, Instagram, and mobile render identical contrast without gamma washout.

## Supported Input Formats

- Locked timeline clips or rendered pre-grade master (`.mov`, `.mp4`, `.mxf`) from `03_working/timelines/`.
- Still images (`.jpg`, `.png`, `.tiff`, `.webp`) in Mode B projects prior to or after motion synthesis.
- Creative and technical `.cube` 3D LUTs from `02_shared_assets/brand_assets/luts/` or `03_templates/color_presets/`.
- Optional reference video stills from `01_input_immutable/reference_media/`.

## Required Tools

Verify tool availability before executing color transforms or renders.

- **Verified Native Antigravity Tools:** `read_file` (visual inspection of before/after contact sheets and reference frames), `write_file`, `edit_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - `08_tools/ffmpeg/bin/ffmpeg.exe` & `ffprobe.exe` (color metadata inspection, `lut3d`, `eq`, `colorbalance`, `curves`, `zscale`, `colorspace`, `signalstats`, `waveform` scope generation).
  - Conda `video-production` Python (`conda activate video-production`: `opencv-python`, `numpy`, `pillow`) for per-shot luminance/white-balance diagnostics and side-by-side contact sheet generation.
  - **If FFmpeg is missing:** Produce the complete `color_plan.json` and FFmpeg filtergraph specs, flag `BLOCKED: workspace FFmpeg unavailable`, and stop before rendering.

## Step-by-Step Execution Workflow

1. **Color Space & Source Audit**
   - Inspect every active clip with `ffprobe` (`color_space`, `color_transfer`, `color_primaries`, `pix_fmt`, `color_range`).
   - Identify any `Log`, `HLG`, `PQ/HDR10`, or untagged clips and assign explicit technical input transforms (IDT) to bring all shots onto a uniform Rec.709 SDR working baseline.
2. **Hero Shot Selection & Primary Balance**
   - Pick one well-exposed hero frame per scene/location.
   - Normalize black point (no crushed shadow clipping below `0%` IRE unless deliberate silhouette), highlight roll-off (no hard clipping above `100%` IRE), white balance (neutral grays), and skin-tone hue.
3. **Shot-to-Shot Matching**
   - Match every adjacent clip in Mode A—or every photograph in a Mode B sequence—to the scene's hero shot so cuts never jump in brightness, warmth, or saturation.
4. **Creative Look & Brand LUT Application**
   - Apply subtle creative LUTs (`02_shared_assets/brand_assets/luts/` or `03_templates/color_presets/`) blended cleanly (`30-75%` intensity rather than crushing detail at `100%`).
   - For product commercials, verify product packaging/logo colors stay faithful to `brand_tokens.json`.
5. **Scope & Visual Verification**
   - Generate before/after split frames and waveform/vectorscope inspection stills into `03_working/color/scopes/`.
   - Inspect visually using `read_file` before committing the graded render.

## Technical Standards

- **Delivery Color Space:** Standard SDR `Rec.709` (`-colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv`).
- **Working Bit Depth:** Process filter chains in 10-bit or high-precision intermediate formats where supported to prevent sky/gradient banding before final 8-bit `yuv420p` delivery encode.
- **Skin-Tone Integrity:** Keep human skin hues anchored near the Rec.709 skin-tone line; avoid green/magenta casts or orange oversaturation.
- **Legal Signal Range:** Keep luminance within broadcast/web SDR bounds (`16-235` limited / `0-100 IRE`) with smooth highlight compression.
- **No Destructive Overwrites:** Never grade over files inside `01_input_immutable/`.

## Expected Outputs

- `03_working/color/color_plan.json` (per-shot correction parameters, LUT paths, blend strength, IDT/ODT tags).
- `03_working/color/scopes/<shot_id>_before_after.png` (visual QA comparison strips).
- `03_working/color/graded_master.mov` (or graded clip intermediates when FFmpeg is verified).

## Quality-Control Checklist

- [ ] All source color spaces (Log, HDR, SDR, sRGB) are explicitly handled with zero milky/washed-out or neon-clipped shots.
- [ ] Exposure, contrast, and white balance match smoothly across consecutive cuts.
- [ ] Skin tones look natural and consistent across lighting setups.
- [ ] Product and brand colors accurately match `02_shared_assets/brand_assets/`.
- [ ] Zero visible color banding in gradients/skies or excessive shadow noise amplification.
- [ ] Output stream metadata carries explicit `bt709` primaries, transfer, and matrix tags.

## Error Handling

- **Unlabeled Log or HDR Footage:** Inspect frames visually via `read_file` and check camera metadata in `ffprobe`; do not guess a destructive LUT—test a Rec.709 conversion on a single frame and confirm before batch grading.
- **Banding After Heavy Grade on 8-Bit Source:** Reduce LUT intensity, avoid aggressive shadow lifting, and add subtle fine film grain/dither (`noise=alls=3:allf=t`) during the final render pass.
- **Missing `.cube` LUT File:** Halt grading and report the exact missing path in `02_shared_assets/brand_assets/luts/` or `03_templates/color_presets/`.

## Integration with Other Skills

- **Upstream:** `video-editing`, `timeline-editing`, `visual-consistency`, `footage-analysis`, `cinematic-storytelling`.
- **Parallel:** `motion-graphics` (ensure crisp graphic brand colors are composited *after* creative footage grading so brand hex codes stay exact).
- **Downstream:** `video-optimization`, `thumbnail-design`, `video-quality-control`.

## Practical Examples

### FFmpeg Primary Correction + Rec.709 Tagging (When FFmpeg Is Verified)
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -i "03_working\timelines\picture_lock.mov" -vf "eq=contrast=1.06:brightness=0.01:saturation=1.08,colorbalance=rs=0.02:gs=0.00:bs=-0.02,lut3d=file='02_shared_assets/brand_assets/luts/filmic_soft.cube':interp=tetrahedral,format=yuv420p" -colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv -c:v libx264 -crf 15 -c:a copy "03_working\color\graded_master.mov"
```

### Generate Waveform Scope Inspection Image
```powershell
& "08_tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -ss 00:00:10 -i "03_working\color\graded_master.mov" -vframes 1 -vf "split=2[a][b];[b]waveform=filter=lowpass:scale=ire:graticule=green[w];[a][w]hstack" "03_working\color\scopes\check_010s.png"
```
