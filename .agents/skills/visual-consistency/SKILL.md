---
name: visual-consistency
description: >-
  Use this skill to harmonize color palette, lighting tone, contrast, grain,
  sharpness, framing style, and typography across heterogeneous still images,
  AI-generated media, motion graphics, and multi-camera footage.
---

# Visual Consistency

## Purpose and Responsibilities

`visual-consistency` eliminates the "patchwork / Frankenstein" look common when combining photographs from different shoots, mixing AI-animated clips with real stills, blending stock B-roll with A-roll cameras, or layering motion graphics over footage.

Responsibilities:
- Establish a single **Visual Style Bible** per project (`03_working/analysis/visual_style_bible.json`) defining color palette, exposure/contrast floor, color temperature, film grain texture, sharpness, typography, and border/framing rules.
- Audit all visual assets side-by-side before final assembly to catch mismatched color temperatures, mixed aspect-ratio treatments, overly sharp vs. soft images, or clashing AI styles.
- Specify harmonizing pre-grade / texture / framing recipes executed by `professional-color-grading`, `motion-graphics`, and `video-editing`.

## Supported Input Formats

- Mode B photo sets (`01_input_immutable/images_and_photos/`) and AI-generated clips (`03_working/ai_i2v_and_depth/`).
- Mode A multi-camera footage or mixed B-roll (`01_input_immutable/raw_videos/`, `02_shared_assets/licensed_stock/`).
- Brand guidelines & color tokens (`02_shared_assets/brand_assets/`).
- Optional reference video stills (`01_input_immutable/reference_media/`).

## Required Tools

- **Verified Native Antigravity Tools:**
  - `read_file` (essential for inspecting side-by-side asset frames, thumbnails, and preview clips).
  - `write_file`, `edit_file`.
- **Workspace-Local External Tools (Verify Before Use):**
  - Conda `video-production` Python (`conda activate video-production`: `Pillow`, `opencv-python`, `numpy`) to generate multi-shot visual contact sheets and compute per-shot luminance/saturation/color-temperature variance.
  - `08_tools/ffmpeg/bin/ffmpeg.exe` to apply unifying grain, subtle vignette, and matching color/sharpness filters.

## Step-by-Step Execution Workflow

1. **Define the Anchor Style Bible**
   - Pick 1-2 hero reference frames (from user's best source asset, brand kit, or reference video).
   - Record concrete targets in `03_working/analysis/visual_style_bible.json`:
     - Dominant & accent colors (hex codes from `02_shared_assets/brand_assets/`)
     - White-balance bias (neutral, warm golden, cool crisp)
     - Contrast & shadow floor (deep punchy blacks vs. lifted filmic shadows)
     - Sharpness & subtle unified grain level
     - Graphic styling (corner radius, stroke weight, font pairing, animation speed)
2. **Cross-Asset Continuity Audit**
   - Review all active images, B-roll clips, and AI renders via `read_file` (or generated contact sheet).
   - Flag outliers across 5 consistency axes:
     1. **Color Temperature & Saturation** (e.g., hyper-saturated phone shot next to muted DSLR still)
     2. **Exposure & Black Level** (washed-out shadows next to crushed shadows)
     3. **Sharpness & Texture** (crisp 4K camera vs. softer AI I2V clip)
     4. **Aspect Ratio / Framing Treatment** (consistent full-bleed vs. consistent branded frame)
     5. **Subject / Character Continuity** (clothing, lighting direction, product finish across Mode B / AI shots)
3. **Harmonization Prescriptions**
   - Assign per-shot normalization deltas (exposure, saturation, warmth) fed directly into `professional-color-grading`.
   - Apply a light, unified finishing texture pass (subtle matching grain + mild vignette + shared creative LUT) across all live/image/AI clips so every cut inhabits the same visual world.
   - Keep motion graphics and captions strictly anchored to a single brand design system (`motion-graphics`, `subtitle-generation`).
4. **Cut-Boundary Review**
   - Inspect key scene transitions on the rendered preview cut using `read_file` to verify seamless visual flow.

## Technical Standards

- **Palette Discipline:** Limit non-photographic graphic accents to `1 primary + 1 secondary + 1 neutral` brand color per project.
- **Typography Discipline:** Maximum `2 font families` per video (1 display/headline, 1 clean body/caption) sourced from `02_shared_assets/fonts/`.
- **Texture Unification:** When mixing crisp photography with slightly softer AI I2V clips, apply subtle sharpening only conservatively (`unsharp` gentle) and unify with fine organic grain (`noise=alls=2:allf=t`) rather than aggressive sharpening halos.
- **Consistent Framing Treatment:** Never mix arbitrary black pillarboxes on one shot and blurred side-fills on the next—pick ONE framing strategy for out-of-aspect assets across the entire video.

## Expected Outputs

- `03_working/analysis/visual_style_bible.json` (project visual continuity contract).
- `03_working/analysis/consistency_audit.md` (flagged outlier assets + per-shot harmonization adjustments).
- Optional contact-sheet comparison strips in `03_working/color/scopes/`.

## Quality-Control Checklist

- [ ] All source images, footage clips, and AI renders share cohesive exposure, contrast, and color temperature after harmonization.
- [ ] Aspect-ratio adaptation strategy is uniform across the whole video.
- [ ] Fonts, lower thirds, callouts, captions, and thumbnail share one cohesive brand visual language.
- [ ] AI-animated or AI-generated inserts do not look noticeably softer, oversaturated, or stylistically foreign next to real photos/footage.
- [ ] Contact sheet / preview cut passed visual inspection via `read_file`.

## Error Handling

- **Severe Outlier Asset Cannot Be Matched (e.g., heavily filtered social screenshot next to cinema RAW):** Replace with a better matched asset, or frame it intentionally inside a stylized device/UI card (`motion-graphics`) so the visual shift is diegetically motivated.
- **Inconsistent Character/Product Across AI Takes:** Reject inconsistent AI takes (`ai-image-animation`) and anchor back to real source photography via `image-parallax-effects` or `ken-burns-effects`.

## Integration with Other Skills

- **Upstream:** `image-to-video`, `cinematic-image-sequencing`, `footage-analysis`, `visual-storyboarding`.
- **Parallel:** `scene-composition`, `motion-graphics`, `ai-image-animation`.
- **Downstream:** `professional-color-grading`, `thumbnail-design`, `video-quality-control`.

## Practical Examples

### Project Visual Style Bible (`03_working/analysis/visual_style_bible.json`)
```json
{
  "project_id": "20261220_espresso_story",
  "color_mood": { "white_balance": "warm_neutral", "contrast": "filmic_medium", "saturation_target": 0.96, "lut": "02_shared_assets/brand_assets/luts/warm_film_35.cube", "lut_strength": 0.45 },
  "texture": { "unified_grain_strength": 2, "vignette_subtle": true },
  "framing_rule_for_mismatched_aspect": "clean_full_bleed_crop_with_focal_point",
  "typography": { "headline_font": "Montserrat-Bold.ttf", "caption_font": "Inter-SemiBold.ttf" },
  "brand_colors": { "primary": "#F4F1EA", "accent": "#C86D2D", "dark": "#141210" }
}
```
