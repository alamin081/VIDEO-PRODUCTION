# Production Planning, Pipeline Execution, QC & Versioning Guide

## 1. Mandatory 19-Point Production Plan Template (Present in Bengali)

Do not invent missing facts; explicitly mark unresolved items as `[অনির্ধারিত / আপনার সিদ্ধান্ত প্রয়োজন]`.

1. **Project Overview:** প্রোজেক্টের নাম, সংক্ষিপ্ত ধারণা, ধাপ ও লক্ষ্য।
2. **Creative Objective:** মূল মেসেজ ও দর্শকের প্রত্যাশিত প্রতিক্রিয়া।
3. **Target Audience:** কাদের জন্য ভিডিওটি।
4. **Target Platform:** YouTube / Shorts / Facebook / Reels / Promo ইত্যাদি।
5. **Input Assets:** প্রাপ্ত ফাইলগুলোর তালিকা (`01_input_immutable/` বা `00_input/`)।
6. **Input Analysis Summary:** বাস্তব tool output (`media_probe.py`, `image_analyzer.py`, `scene_detector.py`, `script_analyzer.py`, `read_file`)।
7. **Creative Direction:** ভিজ্যুয়াল টোন, স্টাইল, ও মূল hook।
8. **Story Structure:** Hook → Setup → Body/Proof → Resolution/CTA।
9. **Script / Voiceover Plan:** স্ক্রিপ্টের অবস্থা ও **ভিডিওর কনটেন্ট ভাষা** (VO, subtitle, on-screen text আলাদাভাবে)।
10. **Storyboard / Scene Breakdown:** প্রতিটি শটের সময়, উৎস, গতি/transition ও টেক্সট।
11. **Recommended Production Mode:** `MODE_A` / `MODE_B` / `MODE_C` এবং কেন।
12. **Recommended Blueprint:** প্রকৃত ID (`platform_blueprints.json`)।
13. **Recommended Presets:** Export Profile, Color Preset ও Subtitle Style (প্রকৃত ID)।
14. **Audio and Subtitle Plan:** User VO / music / SFX, `-14 LUFS`, sidecar `.srt`/`.vtt` বনাম burned-in `.ass`।
15. **Graphics and Visual Effects:** Titles, lower thirds, logo, Ken Burns / basic 2.5D parallax / manual Google Flow প্রস্তাব।
16. **Export Configuration:** Resolution (`1080p` default; `4K` genuine-only), aspect, CFR FPS, `bt709`, `h264_nvenc` / `libx264`।
17. **Quality Control Requirements:** `qc_validator.py` + `quality-reviewer` checks।
18. **Known Limitations:** `faster-whisper`, TTS, semantic matching, noise-floor/emotion ইত্যাদির প্রকৃত সীমাবদ্ধতা।
19. **Expected Output:** `09_previews/`, `10_exports/`, `08_subtitles/`, `11_qc/`, `12_manifests/` এবং thumbnail।

## 2. Exact Existing Pipeline Execution Commands (`conda activate video-production`)

Never duplicate these scripts or bypass the 14-state machine (`CREATED` → `INPUT_VALIDATED` → `ANALYZED` → `STORYBOARD_READY` → `APPROVAL_PENDING` → `APPROVED` → `TIMELINE_READY` → `EDITING` → `PREVIEW_READY` → `QC_RUNNING` → `QC_PASSED` → `FINAL_APPROVAL_PENDING` → `EXPORTED` / `FAILED`):

```powershell
conda activate video-production
python "07_scripts\python\pipeline_orchestrator.py" init "<project_root>" --project-id "<id>" --platform "<blueprint_id>" --script "<script>" [--videos ...] [--images ...] [--voiceover "<vo>"] [--music "<bg>"]
python "07_scripts\python\pipeline_orchestrator.py" plan "<project_root>"
# --- HARD GATE 1: Present 19-point Plan in Bengali & wait for user approval ---
python "07_scripts\python\pipeline_orchestrator.py" approve "<project_root>" --stage plan
python "07_scripts\python\pipeline_orchestrator.py" build "<project_root>"
# --- Inspect Preview + qc_validator.py + quality-reviewer in Bengali ---
# --- HARD GATE 2: Request final approval in Bengali ---
python "07_scripts\python\pipeline_orchestrator.py" approve "<project_root>" --stage final
python "07_scripts\python\pipeline_orchestrator.py" export "<project_root>"
python "07_scripts\python\pipeline_orchestrator.py" status "<project_root>"
```

## 3. QC Reporting Format (In Bengali)

Reuse `qc_validator.py` and independent `quality-reviewer`. Always report exact status per check:
- `PASS` — সব শর্ত সফলভাবে যাচাইকৃত।
- `PASS_WITH_NOTES` — Blocking error নেই, তবে পর্যবেক্ষণ আছে (যেমন static pad-blur fallback-এ freeze note)।
- `FAIL` — Blocking সমস্যা আছে, export গ্রহণযোগ্য নয়।
- `NOT_VERIFIED` — সংশ্লিষ্ট পরীক্ষা চালানো হয়নি বা tool অনুপস্থিত (কখনো `PASS` বলে দাবি করা যাবে না)।

Checks to cover: Resolution, FPS (CFR/VFR), Aspect ratio, No-upscale validation, Black-frame detection, Freeze-frame detection, Audio loudness (`LUFS` / `dBTP`), SHA-256 input immutability, এবং Export integrity।

When a problem is found, explain clearly in Bengali:
1. **কী হয়েছে?**
2. **কেন গুরুত্বপূর্ণ?**
3. **সম্ভাব্য সমাধান কী?**
4. **Revision প্রয়োজন কি না?**

## 4. Versioning & Revision Rules (No Silent Overwrite)

- Follow `GEMINI.md` naming convention: `project_v1`, `project_v2`, `project_v3`.
- **Known Code Limitation:** Automatic versioning and a dedicated `revise` command are **not yet implemented** in `pipeline_orchestrator.py` (re-running `build`/`export` writes `<project_id>_preview.mp4` and `<project_id>_final.mp4`).
- **Mandatory Workaround Until Separately Implemented:** Never silently overwrite an approved preview or final export. Before re-running for a revision, either use a new versioned `--project-id` / output folder or ask user confirmation before replacing an existing file—and do **not** modify `pipeline_orchestrator.py` unless separately approved.
