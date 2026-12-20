# Free & Local-First Cost Policy + Google Flow Handoff SOP

## 1. Cost & Billing Guardrails
- **Allowed by default:** Existing Antigravity capabilities, existing Google AI Pro benefits within included usage limits, and free open-source local tools inside `VIDEO PRODUCTION`.
- **Prohibited without explicit user permission:** Runway, Kling, Luma, ElevenLabs, OpenAI, paid Google Cloud APIs, paid Gemini APIs, automatic credit purchases, or subscription upgrades.
- **No paid API keys:** Never configure paid billing accounts or paid API keys in `.env`.

## 2. Google Flow Manual-Export Workflow (AI Video Generation)
Because Google Flow is accessed through your existing **Google AI Pro** web interface (never via unofficial APIs or browser automation):

1. **Local Planning:** Generate the locked script (`02_storyboard/script_breakdown.json`) and storyboard (`02_storyboard/storyboard.json`) locally.
2. **Hero Scene Selection:** Identify only the specific hero scenes where genuine AI video motion adds clear value (keep standard photography cuts on local Ken Burns or basic 2.5D parallax to conserve included Google AI Pro credits).
3. **Prompt Sheet Generation:** Run the local prompt generator (`07_scripts/python/image_video_ops.py flow-prompts`) to create `03_working/ai_i2v_and_depth/google_flow_prompts.md` with exact aspect ratio, input image path, duration, and copy-paste motion prompts.
4. **Manual Generation by User:** Open Google Flow through the official web interface using your existing Google AI Pro subscription, review credit usage yourself, and generate only approved scenes.
5. **Local Clip Drop-In:** Place exported `.mp4` clips into the project's `03_working/ai_i2v_and_depth/flow_clips/` named by shot ID (e.g., `SH003.mp4`).
6. **Local Finishing:** Continue all probing, CFR normalization, timeline editing, audio mixing, Bangla/English subtitling, export, and QC locally via FFmpeg and Python.

> **Honesty Note:** Local Ken Burns pan/zoom and basic 2.5D parallax provide smooth, crisp, zero-cost camera motion from still photographs, but they are **not** equivalent to genuine AI-generated video motion (such as natural fluid/hair/character movement).
