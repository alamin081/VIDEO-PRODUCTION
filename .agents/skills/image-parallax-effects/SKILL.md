---
name: image-parallax-effects
description: >-
  Use this skill to create cinematic 2.5D parallax depth motion from still
  photographs using foreground/background layer separation or verified depth-map
  displacement, adding realistic 3D camera drift without AI morphing artifacts.
---

# Image Parallax Effects

## Purpose and Responsibilities

`image-parallax-effects` elevates high-impact still photographs (portraits, products, landscapes, architecture, storytelling hero frames) beyond flat 2D pan/zoom by introducing realistic **2.5D depth parallax**—where foreground subjects move subtly faster across the frame than midground and background planes, mimicking an authentic cinema dolly/slider move while keeping faces and product logos 100% faithful.

Responsibilities:
- Identify photographs with clear foreground/background depth separation suitable for 2.5D parallax.
- Execute either (A) **Depth-Map 2.5D Displacement** (using a verified local depth estimator in Conda `video-production`) OR (B) **Clean Multi-Layer Cutout Parallax** (using verified foreground segmentation + background inpaint/fill + differential camera pan/scale).
- Control displacement amplitude conservatively to eliminate edge tearing, stretching, or halo artifacts.

## Supported Input Formats

- High-resolution still photographs (`.jpg`, `.png`, `.webp`, `.tif`) in `01_input_immutable/images_and_photos/`.
- Optional pre-separated transparent PNG foreground layers + clean background plates (`.png` RGBA) in `03_working/ai_i2v_and_depth/parallax_layers/`.
- Shot specifications from `02_storyboard/motion_plan.json`.

## Required Tools

Verify tool availability before claiming or executing 2.5D parallax rendering.

- **Verified Native Antigravity Tools:** `read_file` (critical visual audit for haloing, edge stretching, or background tearing), `write_file`, `run_command`.
- **Workspace-Local External Tools (Must Be Verified Before Use):**
  - Conda `video-production` Python (`conda activate video-production`: `opencv-python`, `numpy`, `Pillow`, `scipy`) + `08_tools/ffmpeg/bin/ffmpeg.exe`.
  - **For Depth-Map Mode:** Verified local depth estimation model inside Conda `video-production` (e.g., `onnxruntime` + Depth Anything V2 Small ONNX weights stored locally inside `08_tools/` — fits comfortably within 6 GB RTX 4050 VRAM) OR pre-supplied 16-bit depth maps.
  - **For Multi-Layer Cutout Mode:** Verified subject mask/alpha PNG (e.g., product PNG with alpha or local segmentation tool in Conda `video-production`) + background plate.
  - **If neither depth model nor alpha layers are available:** Do NOT fabricate fake 3D parallax; report the missing local depth/segmentation tool clearly and route the shot to `ken-burns-effects`.

## Step-by-Step Execution Workflow

1. **Suitability & Tool Preflight**
   - Inspect candidate still via `read_file`: verify distinct foreground/background depth planes (avoid busy fine hair/mesh against complex patterns unless clean alpha exists).
   - Verify whether local depth-map inference (`onnxruntime`/depth model) or multi-layer RGBA assets exist in the workspace.
2. **Depth Map or Layer Generation**
   - **Path A (Depth-Map 2.5D):** Generate a normalized float depth map (`0.0 = far background`, `1.0 = near foreground`), save to `03_working/ai_i2v_and_depth/depth_maps/SH###_depth.png`, and apply mild edge-preserving smoothing (`bilateralFilter` / `guidedFilter`) to avoid jagged depth discontinuities.
   - **Path B (Multi-Layer Parallax):** Separate foreground (`fg.png` with soft 1-2 px anti-aliased edge) and clean background (`bg.png`, dilated/inpainted behind the foreground silhouette so lateral drift reveals clean background rather than black gaps).
3. **Subtle Camera Trajectory Design**
   - Choose one natural physical slider/dolly motion:
     - **Arc / Horizontal Slider:** Foreground shifts `±1.5-3.0%` width while background shifts `±0.5-1.0%` width.
     - **Dolly Push-In With Depth:** Foreground scales `1.00 -> 1.09` while background scales `1.00 -> 1.03` (creating strong cinematic "vertigo/dolly" separation).
     - **Subtle Orbital Drift:** Micro sinusoidal X/Y camera float (`<= 1.5%` max displacement).
4. **Edge-Safe Rendering & Framing Crop**
   - Crop outer `3-5%` overscan border (respecting the no-auto-upscale pixel budget!) so edge pixels shifted by depth displacement never reveal blank margins.
   - Pipe rendered float-precision frames into FFmpeg (`03_working/motion_clips/SH###.mov`, exact target CFR, `bt709`).
5. **Artifact Audit (`read_file`)**
   - Inspect first, middle, and last frames via `read_file` at high resolution to check subject edges (hair, shoulders, product corners) for background smearing or rubbery warping.

## Technical Standards

- **Displacement Restraint:** Keep maximum pixel parallax shift conservative (`<= 2.5%` of frame width for depth-map warping; `<= 5%` for clean multi-layer RGBA cutouts) to prevent visible occlusion tearing.
- **No-Auto-Upscale Rule:** Account for the `3-5%` parallax overscan margin when validating 4K vs. 1080p resolution eligibility.
- **Photoreal Fidelity:** Faces, eyes, hands, and readable product labels must remain razor-sharp and completely undistorted (zero rubbery bending).
- **CFR & Color Match:** Exact project frame rate and `Rec.709` color tagging matching adjacent `ken-burns-effects` clips.

## Expected Outputs

- `03_working/ai_i2v_and_depth/depth_maps/SH###_depth.png` (or `parallax_layers/SH###_fg.png` + `_bg.png`).
- `03_working/motion_clips/SH###.mov` (rendered 2.5D parallax intermediate clip when tools are verified).
- Logged displacement settings in `02_storyboard/motion_plan.json`.

## Quality-Control Checklist

- [ ] Depth-estimation or layer-separation tooling was verified prior to execution.
- [ ] Zero background stretching, halos, or silhouette tearing around foreground subject edges.
- [ ] Parallax motion feels physically natural (foreground moves faster/larger than background, never inverted).
- [ ] Overscan crop leaves zero black edges and obeys no-auto-upscale limits.
- [ ] Clip integrates seamlessly in tone and motion speed with adjacent shots.

## Error Handling

- **Noticeable Rubber-Sheet Stretching Around Subject Edges:** Cut displacement amplitude by 40-50%, smooth depth boundaries slightly, or switch to clean 2-layer cutout parallax / `ken-burns-effects`.
- **Missing Depth Model / Segmentation Tool:** Log `FALLBACK: local depth model not installed` and execute `ken-burns-effects` smoothly so delivery is never blocked.
- **Inverted Depth Map (Background Closer Than Foreground):** Inspect `SH###_depth.png` via `read_file`; invert normalized depth (`1.0 - depth`) before warping.

## Integration with Other Skills

- **Upstream:** `image-to-video`, `cinematic-image-sequencing`, `scene-composition`, `visual-storyboarding`.
- **Peers:** `ken-burns-effects`, `ai-image-animation`.
- **Downstream:** `visual-consistency`, `video-editing`, `professional-color-grading`, `video-quality-control`.

## Practical Examples

### Multi-Layer Parallax Motion Spec (`02_storyboard/motion_plan.json`)
```json
{
  "shot_id": "SH002",
  "motion_type": "parallax_25d_layers",
  "duration_sec": 4.0,
  "fps": 30,
  "layers": [
    { "name": "background", "asset": "03_working/ai_i2v_and_depth/parallax_layers/SH002_bg.png", "scale": [1.02, 1.05], "pan_x_pct": [-0.5, 0.5] },
    { "name": "foreground", "asset": "03_working/ai_i2v_and_depth/parallax_layers/SH002_fg.png", "scale": [1.00, 1.09], "pan_x_pct": [1.2, -1.2] }
  ],
  "easing": "cosine_ease_in_out"
}
```
