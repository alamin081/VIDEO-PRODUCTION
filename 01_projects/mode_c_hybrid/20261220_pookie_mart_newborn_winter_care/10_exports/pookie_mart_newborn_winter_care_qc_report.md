# Quality Control Report — `pookie_mart_newborn_winter_care` (`Pookie Mart BD`)

- **Project Root:** `01_projects/mode_c_hybrid/20261220_pookie_mart_newborn_winter_care/`
- **Date:** `2026-12-20`
- **Automated QC Tool:** `qc_validator.py` (`07_scripts/python/qc_validator.py`)
- **Independent Reviewer:** `quality-reviewer` (multimodal visual + FFmpeg/FFprobe audit)

## ১. সার্বিক ফলাফল (Overall Verdict)

| ফাইল | Verdict | Blocking Issues | Source Immutability |
| :--- | :---: | :---: | :---: |
| **`pookie_mart_newborn_winter_care_final.mp4`** *(বাংলা Storytelling Cards সহ)* | **`PASS_WITH_NOTES`** | `0` | **`PASS` (5/5)** |
| **`pookie_mart_newborn_winter_care_silent_master.mp4`** *(Clean Un-captioned Master)* | **`PASS_WITH_NOTES`** | `0` | **`PASS` (5/5)** |

## ২. Technical Check Matrix

| পরীক্ষা | `final.mp4` | `silent_master.mp4` | প্রমাণ / নোট |
| :--- | :---: | :---: | :--- |
| Resolution ও Aspect Ratio | **PASS** | **PASS** | `1080×1920` (`9:16`, `SAR 1:1`, `DAR 9:16`) |
| No-Auto-Upscale | **PASS** | **PASS** | ৪টি Flow ক্লিপ native `1080×1920`; `SH001_opening.jpg` (`756×1344`) warm blurred `1080×1920` canvas-এ **zero upscale**; লোগো `1254×1254` ও `SH006B_end_card_v2.png` native `1080×1920`। |
| Exact CFR Frame Rate | **PASS** | **PASS** | `25.0 / 25.0` CFR (`is_vfr: false`, `702` frames, `28.08 s`)। |
| Codec / Color / Faststart | **PASS** | **PASS** | `H.264 High`, `yuv420p`, `bt709` (`tv` range), `moov` atom শুরুতে (`+faststart` verified)। |
| Decode Integrity | **PASS** | **PASS** | `decode_exit_code: 0`, কোনো corrupt frame/packet নেই। |
| Black Frames | **PASS** | **PASS** | `black_segments: []` (`0` black gap)। |
| Freeze Frames | **NOTE (Intentional)** | **NOTE (Intentional)** | `SH001` static opening card ও `SH006B` static End Card (`22.45–28.08s`) ইচ্ছাকৃত। মাঝের কোনো ভিডিও ক্লিপে unintended freeze নেই। |
| Audio (Intentional Silent) | **PASS** | **PASS** | `AAC-LC`, `48 kHz` stereo, pure digital silence (`-70 LUFS` / `-91 dB` PCM verified)। **`SH005`-এর ইংরেজি AI কথা (`"You're doing a great job."`) সম্পূর্ণ সরানো হয়েছে।** |
| SHA-256 Immutability | **PASS** | **PASS** | `01_input_immutable/`-এর ৫/৫ ফাইল অপরিবর্তিত। |

## ৩. Visual, বাংলা Typography ও Medical Safety যাচাই

- **বাংলা যুক্তাক্ষর (HarfBuzz / `libass`, `Nirmala UI` Bold):** **PASS** — `শীতে নবজাতকের নিরাপদ যত্ন`, `স্তরে স্তরে`, `উষ্ণতা`, `ঢিলেঢালা কম্বল`, `সংক্ষিপ্ত`, `শ্বাসকষ্ট`, `খিঁচুনি`, **`≥ ৩৮°C`**, `স্বাস্থ্যসচেতনতামূলক`, `চিকিৎসকের পরামর্শের বিকল্প নয়।` — কোনো broken glyph নেই।
- **Subject Overlay Refinement (পরবর্তী পুনঃরেন্ডারে সমাধানকৃত):**
  - `SH001` (`f_01s.png`): Rounded pills দুটি এখন ফটো কার্ডের ঠিক মাঝখানে (`x=[195..885]`, `center=540`, `R=195 px`)।
  - `SH002` (`f_065s.png`): Pill-টি আরও slim ও নিচে নামানোয় (`y=1358..1496`) শিশুর মুখ, চোখ, ঠোঁট ও মায়ের আঙুল সম্পূর্ণ দৃশ্যমান।
  - `SH005` (`f_188s.png`, `f_205s.png`): Blush-crimson alert card-টি `y=965..1145` (sweater/shirt gap)-এ সরানোয় **মা, ডাক্তার, শিশুর মুখ ও বুকের stethoscope সম্পূর্ণ খোলা**!
- **Medical Safety:** **PASS** — `SH003A` textbook safe sleep (চিত হয়ে, খালি বিছানা, বালিশ/পুতুল/কম্বল/টুপি নেই), `SH004` আগুন/হিটারমুক্ত গোসল ও ত্বকের যত্ন, `SH005` তত্ত্বাবধানে ক্লিনিক্যাল পরীক্ষা ও সতর্কতামূলক বার্তা, End Card-এ স্পষ্ট disclaimer।
- **Brand End Card (`SH006B_end_card_v2.png`):** **PASS** — `Pookie Mart BD` গোলাকার মাস্ক পরিষ্কার, `L=192 px`, `R=191 px` (`>=180 px`), `B=487 px` (`>=420 px`)।

## ৪. অনুপস্থিত Dependencies (সৎ ঘোষণা — কোনো Fake Asset তৈরি করা হয়নি)

- `SH001.mp4`: অনুপস্থিত → অনুমোদিত `SH001_opening.jpg` (`756×1344`, zero-upscale framed canvas) দিয়ে পূরণ।
- `SH006A.mp4` *(বাবা-মায়ের একসঙ্গে ক্লিপ)*: অনুপস্থিত → fake ক্লিপ না বানিয়ে `SH005` থেকে মসৃণভাবে `Pookie Mart BD` End Card-এ যাওয়া হয়েছে।
- `bengali_female_voiceover.wav`: অনুপস্থিত (local বাংলা TTS নেই, paid API নিষিদ্ধ)।
- `background_music.wav`: অনুপস্থিত (upload-এর সময় **Meta Sound Collection** থেকে নিরাপদ instrumental music যোগ করার জন্য Silent Master প্রস্তুত)।

> **পরবর্তী করণীয়:** Facebook ও Instagram Reels-এ `pookie_mart_newborn_winter_care_final.mp4` আপলোড করার সময় সরাসরি **Meta Sound Collection** থেকে নরম instrumental music যোগ করে নিন। ভবিষ্যতে বাংলা Voiceover, `SH001.mp4` ও `SH006A.mp4` যুক্ত করলে **`_v2`** বানানো যাবে।
