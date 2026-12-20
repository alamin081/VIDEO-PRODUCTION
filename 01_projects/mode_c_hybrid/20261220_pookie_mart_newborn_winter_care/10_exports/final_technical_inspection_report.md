# Final Technical Inspection Report — `20261220_pookie_mart_newborn_winter_care`

- **Brand:** `Pookie Mart BD`
- **Pipeline Mode:** `MODE_C_HYBRID` (approved `SH001_opening.jpg` framed zero-upscale + 4 native `1080×1920` Flow clips + native `1080×1920` branded End Card)
- **Generated:** `2026-12-20T16:03:59Z`

## 1. Final Output Telemetry (`ffprobe` + `qc_validator.py`)

| Property | `pookie_mart_newborn_winter_care_final.mp4` | `pookie_mart_newborn_winter_care_silent_master.mp4` |
| :--- | :--- | :--- |
| **File Size** | `16,853,164` bytes (`16.07 MiB`) | `17,427,866` bytes (`16.62 MiB`) |
| **Duration** | `28.08 s` (`702 frames`) | `28.08 s` (`702 frames`) |
| **Container** | `MP4` (`+faststart`, `moov` before `mdat`) | `MP4` (`+faststart`, `moov` before `mdat`) |
| **Resolution / DAR** | `1080×1920` (`9:16`, `SAR 1:1`) | `1080×1920` (`9:16`, `SAR 1:1`) |
| **Frame Rate** | `25.0 fps` CFR (`is_vfr: false`) | `25.0 fps` CFR (`is_vfr: false`) |
| **Video Codec / Profile** | `H.264 High`, `yuv420p`, `libx264 CRF 17` | `H.264 High`, `yuv420p`, `libx264 CRF 17` |
| **Bitrate (Avg)** | `4,801 kbps` | `4,965 kbps` |
| **Color Pipeline** | `bt709` / `bt709` / `bt709` (`tv` range) | `bt709` / `bt709` / `bt709` (`tv` range) |
| **Audio Stream** | `AAC-LC`, `48000 Hz`, `stereo` (intentional silent) | `AAC-LC`, `48000 Hz`, `stereo` (intentional silent) |
| **Audio Duration** | `28.0747 s` (A/V delta `5.3 ms`) | `28.0747 s` (A/V delta `5.3 ms`) |
| **Decode Exit Code** | `0` | `0` |
| **Black Segments** | `0` (`[]`) | `0` (`[]`) |
| **Freeze Segments** | `1` completed (`2.0s` on `SH001` card) + intentional static End Card (`22.8–28.08s`) | `2` completed (`SH001` static card) + intentional static End Card (`22.8–28.08s`) |
| **Source Immutability** | `PASS` (`5/5`, `0 missing`, `0 mismatched`) | `PASS` (`5/5`, `0 missing`, `0 mismatched`) |
| **QC Verdict** | **`PASS_WITH_NOTES`** (`0` blocking issues) | **`PASS_WITH_NOTES`** (`0` blocking issues) |

## 2. Source Clip & Asset Inventory
Full SHA-256 hashes are stored in `12_manifests/production_asset_manifest.json` and `10_exports/production_asset_manifest.json`:
- **Scene 1 (`0:00–4.65s`):** `SH001_opening.jpg` (`756×1344`, framed zero-upscale inside `SH001_framed_1080p.png`)
- **Scene 2 (`4.65–9.10s`):** `SH002_Mother_dressing_newborn_baby_9af8c0a3_1080p.mp4` (`1080×1920`, `24 fps → 25 fps`, `1.20x` slow-mo = `4.80s`)
- **Scene 3 (`9.10–13.55s`):** `SH003A_Newborn_sleeping_safely_in_crib_eeed6163_1080p.mp4` (`1080×1920`, `24 fps → 25 fps`, `1.20x` slow-mo = `4.80s`)
- **Scene 4 (`13.55–18.00s`):** `SH004_Mother_bathing_and_moisturizing_e9e9df47_1080p.mp4` (`1080×1920`, `24 fps → 25 fps`, `1.20x` slow-mo = `4.80s`)
- **Scene 5 (`18.00–22.45s`):** `SH005_Pediatrician_examining_newborn_baby_1a126fc2_1080p.mp4` (`1080×1920`, `24 fps → 25 fps`, `1.20x` slow-mo = `4.80s`; English AI voice stripped)
- **Scene 6 / Brand End Card (`22.45–28.08s`):** `SH006B_end_card_v2.png` (`1080×1920`, circular-masked `pookie_mart_bd_logo.jpg` `1254×1254` + HarfBuzz `Nirmala UI` Bold text)

## 3. Verification Notes
- Full Bengali subtitle files: `pookie_mart_newborn_winter_care_28s_bn.ass` & `.srt` (synced to exact `28.05s` edit) plus archived full-script `newborn_winter_care_bn.{srt,vtt,ass}` (`75s`).
- Visual spot-checks verified at `1.0s`, `6.5s`, `18.8s`, and `20.5s`: **zero face/stethoscope/cardigan obstruction**, sharp Bengali conjuncts, exact `≥ ৩৮°C` rendering (`Arial-BoldMT` glyph fallback for `≥`).
- Known missing external/local dependencies honestly declared: `SH001.mp4`, `SH006A.mp4`, Bengali female voiceover recording/TTS, and background music.
