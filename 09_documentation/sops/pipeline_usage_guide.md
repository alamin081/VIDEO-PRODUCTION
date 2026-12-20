# AI Video Production Pipeline Usage Guide

Run every command from `C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION` after activating the dedicated Conda environment:

```powershell
conda activate video-production
```

## Standard End-to-End Flow (Mode A / Mode B / Mode C)

1. **Initialize project & auto-detect mode:**
   - **Mode A (Footage + Script):**
     ```powershell
     python "07_scripts\python\pipeline_orchestrator.py" init "01_projects\mode_a_footage\20261220_demo_a" --project-id "demo_a" --platform youtube_long_form --script "script.md" --videos "clip1.mp4" --voiceover "vo.wav" --music "bg.wav"
     ```
   - **Mode B (Images + Script):**
     ```powershell
     python "07_scripts\python\pipeline_orchestrator.py" init "01_projects\mode_b_image\20261220_demo_b" --project-id "demo_b" --platform youtube_shorts --script "script.md" --images "p1.jpg" "p2.jpg" --voiceover "vo.wav" --music "bg.wav"
     ```
   - **Mode C (Hybrid: Video + Images + Script):**
     ```powershell
     python "07_scripts\python\pipeline_orchestrator.py" init "01_projects\mode_c_hybrid\20261220_demo_c" --project-id "demo_c" --platform facebook_video --script "script.md" --videos "clip1.mp4" --images "p1.jpg" --voiceover "vo.wav" --music "bg.wav"
     ```

2. **Analyze inputs & generate storyboard/editing plan (stops at `APPROVAL_PENDING`):**
   ```powershell
   python "07_scripts\python\pipeline_orchestrator.py" plan "<project_root>"
   ```

3. **Review `03_storyboard\storyboard.json` and `04_editing_plan\editing_plan.json`, then approve:**
   ```powershell
   python "07_scripts\python\pipeline_orchestrator.py" approve "<project_root>" --stage plan
   ```

4. **Compile unified timeline, render preview, & run QC (stops at `FINAL_APPROVAL_PENDING`):**
   ```powershell
   python "07_scripts\python\pipeline_orchestrator.py" build "<project_root>"
   ```

5. **Review `09_previews\` and `11_qc\qc_report.md`, then approve final export:**
   ```powershell
   python "07_scripts\python\pipeline_orchestrator.py" approve "<project_root>" --stage final
   python "07_scripts\python\pipeline_orchestrator.py" export "<project_root>"
   ```

6. **Inspect state / resume anytime:**
   ```powershell
   python "07_scripts\python\pipeline_orchestrator.py" status "<project_root>"
   ```

## Supported Platform Blueprints (`03_templates/content_blueprints/platform_blueprints.json`)
- `youtube_long_form` (`16:9`)
- `youtube_shorts` (`9:16`)
- `facebook_video` (`4:5`, alt `1:1`/`16:9`)
- `facebook_reels` (`9:16`)
- `instagram_reels` (`9:16`)
- `commercial_promo` (`16:9`, alt `9:16`/`4:5`/`1:1`)
