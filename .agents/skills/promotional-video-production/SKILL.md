---
name: promotional-video-production
description: >-
  Use this skill to architect, direct, and deliver high-converting product
  promotional videos, commercial advertisements, and social media marketing
  campaigns across 16:9, 9:16, 4:5, and 1:1 placements with modular hook/CTA
  variants and strict brand fidelity.
---

# Promotional Video Production

## Purpose and Responsibilities

`promotional-video-production` orchestrates **product promotional videos**, **commercial advertisements**, and **social media marketing campaigns** across both Mode A (product/brand shoot footage) and Mode B (studio product photography + motion graphics + parallax/Ken Burns/verified I2V). It prioritizes conversion psychology, crystal-clear value proposition, unmistakable brand identity, and multi-aspect ad-placement deliverables.

Responsibilities:
- Structure persuasive direct-response or brand-commercial frameworks (**Hook -> Problem/Desire -> Product Reveal -> Proof/Benefits -> Offer & CTA**) fitted tightly to `15 s`, `30 s`, or `60 s` runtimes.
- Protect **100% brand and product fidelity** (exact brand hex colors, official logos, sharp legible product labels—never allowing AI distortion on product packaging).
- Engineer modular **A/B Hook Variants** (e.g., 2-3 alternate `0-3 s` openings sharing one core body + CTA end card) for paid social ad testing.
- Deliver complete multi-aspect campaign kits (`16:9` YouTube/Web/Hero, `9:16` Reels/Shorts/Stories, `4:5` Meta Feed, `1:1` Universal Social) from a unified master plan.

## Supported Input Formats

- Product videos (`01_input_immutable/raw_videos/`), product photography / transparent PNG cutouts (`01_input_immutable/product_images/`), scripts/briefs (`01_input_immutable/scripts/`), voiceover, reference ads, and brand kits (`02_shared_assets/brand_assets/` + `brand_overrides/`).
- Project template `03_templates/projects/03_promotional_video/`.

## Required Tools

- **Verified Native Antigravity Tools:** `read_file` (brand accuracy, product clarity, and ad pacing review), `write_file`, `edit_file`, `image-generator` (only for non-product background plates/concept boards—never distorting real product SKUs).
- **Workspace-Local External Tools (Verify Before Use):**
  - Delegated through core/mode skills using verified workspace FFmpeg, Conda `video-production` (`conda activate video-production`), and Remotion (`motion-graphics` is especially central for crisp pricing/benefit callouts, logo reveals, and CTA end cards).

## Step-by-Step Execution Workflow

1. **Conversion Brief & Brand Lock**
   - Extract target audience, single primary pain point/desire, top `3` product benefits (not raw jargon), social proof/offer terms, mandatory legal disclaimers, and exact CTA (`Shop Now`, `Book a Demo`, `Learn More`, URL).
   - Lock exact brand assets (vector/transparent PNG logo, brand fonts, primary/accent hex palette) from `02_shared_assets/brand_assets/`.
2. **Commercial Timing Architecture**
   - **`15 s` Bumper / Ad:** `0-2.5 s` Hook -> `2.5-9.5 s` Product Hero + 2 visual benefits -> `9.5-12.5 s` Proof/Offer -> `12.5-15.0 s` Brand + CTA End Card.
   - **`30 s` Standard Commercial / Paid Social:** `0-3 s` Hook -> `3-8 s` Problem/Context -> `8-18 s` Product Demo/Showcase (3 crisp benefit callouts) -> `18-24 s` Social Proof/Transformation -> `24-30 s` Offer + Brand Logo + CTA End Card.
   - **`60 s` Product Launch / Brand Promo:** Expanded storytelling + full feature showcase + dual CTA beats (soft mid-CTA + strong closing CTA).
3. **Mode A / Mode B / Hybrid Execution**
   - **Mode A:** Lead with dynamic product/lifestyle hero footage (`shot-selection`, `timeline-editing`), tightening cuts to `1.2-2.5 s` average shot length for commercial energy.
   - **Mode B (Product Photo Commercial):** Pair crisp studio photography with `image-parallax-effects` (especially multi-layer transparent product cutouts over branded motion backdrops!), `ken-burns-effects`, and `motion-graphics` feature callouts—avoiding `ai-image-animation` on shots containing fine product label text unless verified distortion-free.
   - **Audio Punch:** Pair crisp energetic narration (`ai-voiceover` or human VO) with rhythmic upbeat licensed music + tactile SFX (`whoosh`, `pop`, `click`, `riser`) mastered to `-14.0 LUFS` (`professional-audio-design`).
4. **Modular Multi-Aspect & Hook-Variant Rendering**
   - Build aspect-tailored layouts (never sloppy crops cutting off product edges or CTA buttons) for every requested placement: `16:9`, `9:16`, `4:5`, and `1:1`.
   - When A/B testing is requested, export cleanly labeled variants (`_hookA`, `_hookB`, `_hookC`) without duplicating downstream work.
5. **Commercial Compliance & QC Gate**
   - Verify exact pricing, promo codes, URLs, disclaimers, brand color accuracy, sound-off readability, and zero upscaling through `video-quality-control`.

## Technical Standards

- **Brand Visibility:** Product or brand cue visible within the first `3-5 seconds` (critical for paid social recall) and anchored clearly for `>= 2.5-3.5 s` on the closing CTA end card.
- **Product Color & Label Integrity:** Product colors must remain true-to-life under `professional-color-grading`; labels and typography must remain razor-sharp (`zero AI warping`).
- **Resolution & Aspect:** `1080p` standard (`1920x1080`, `1080x1920`, `1080x1350`, `1080x1080`); `4K` (`3840x2160`) strictly when genuine 4K assets & workflow support it (zero automatic upscaling).
- **Audio & Sound-Off Resilience:** `-14.0 LUFS` (`True Peak <= -1.0 dBTP`) for digital/social ads (`-24.0 LUFS` only if broadcast TV delivery is explicitly specified); key benefit callouts and CTA readable with sound off.
- **Safe Zones:** Full compliance with YouTube/Meta/IG ad overlays (note Meta/YouTube paid-ad CTA banners occupy the bottom zone of `9:16` placements—keep bottom `420 px` clear).

## Expected Outputs

- `07_final_exports/16x9_landscape/` (YouTube In-Stream / Website Hero)
- `07_final_exports/9x16_vertical/` (Reels / Shorts / Stories Ad)
- `07_final_exports/4x5_feed/` (Meta / Facebook / IG Feed Ad)
- `07_final_exports/1x1_square/` (Universal Social / Carousel Ad)
- `07_final_exports/master/` (clean high-bitrate master archive)
- `06_thumbnails/` (cover stills per aspect)
- `08_reports/qc_report.md` (including explicit copy/price/brand verification)

## Quality-Control Checklist

- [ ] Hook grabs attention within `0-3 s` and works cleanly with audio muted.
- [ ] Product packaging, brand logo, brand hex colors, pricing, URLs, and disclaimers are 100% accurate and legible.
- [ ] CTA end card holds for `>= 2.5 s` inside every platform's safe zone (clear of paid-ad CTA overlay bars).
- [ ] All requested aspect ratios (`16:9`, `9:16`, `4:5`, `1:1`) are cleanly composed with zero clipping and zero automatic upscaling.
- [ ] Music and SFX are commercial-license verified (`02_shared_assets/` license registry—crucial for paid ad whitelisting).
- [ ] Final exports passed full `video-quality-control` audit.

## Error Handling

- **Commercial Music Track Lacks Paid-Ad Rights:** Reject track immediately (many "free for organic YouTube" tracks forbid paid ad spend); swap for a verified commercial-cleared track and log in `06_reports/license_audits/`.
- **Too Many Product Features Crammed Into 15-30 Seconds:** Enforce a maximum of `3 core benefits` per 30-second ad (1-2 per 15-second ad) and propose a 2nd cutdown ad for secondary features rather than rushing copy past human reading speed.

## Integration with Other Skills

- **Upstream / Core:** `script-writing`, `cinematic-storytelling`, `visual-storyboarding`, `scene-composition`, `motion-graphics`.
- **Mode A / Mode B:** Full Mode A (`footage-analysis`..`audio-video-synchronization`) or Mode B (`image-to-video`..`visual-consistency`).
- **Platform & Finishing:** `reels-and-shorts-production`, `facebook-video-production`, `youtube-production`, `professional-color-grading`, `professional-audio-design`, `subtitle-generation`, `thumbnail-design`, `video-optimization`, `video-quality-control`.

## Practical Examples

### 30-Second Multi-Aspect Product Promo Beat Map
```json
{
  "campaign": "AeroBrew_Launch_30s",
  "variants": ["hookA_problem", "hookB_visual_pour"],
  "placements": ["16:9", "9:16", "4:5", "1:1"],
  "structure": [
    { "sec": "0.0-3.0",  "role": "hook", "visual": "Hero pour macro + bold headline", "audio": "Crisp SFX + opening punchline" },
    { "sec": "3.0-8.0",  "role": "problem", "visual": "Fast contrast cut of messy stale coffee", "audio": "Relatable pain point VO" },
    { "sec": "8.0-19.0", "role": "product_benefits", "visual": "3 crisp shots + Remotion benefit callouts (60s Brew / Zero Plastic / Barista Crema)", "audio": "Upbeat groove drop + tight SFX pops" },
    { "sec": "19.0-25.0","role": "proof", "visual": "Lifestyle enjoyment + verified customer rating badge", "audio": "Warm confidence VO" },
    { "sec": "25.0-30.0","role": "cta_end_card", "visual": "Product hero + Brand Logo + 'Shop Now — 20% Off' inside safe zone", "audio": "Clear spoken CTA + musical button resolve" }
  ]
}
```
