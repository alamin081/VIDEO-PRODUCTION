import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "07_scripts" / "python"))
import qc_validator  # noqa: E402

base = Path(r"C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION\01_projects\mode_c_hybrid\20261220_pookie_mart_newborn_winter_care")

r_fin = qc_validator.audit_export(
    base / "10_exports" / "pookie_mart_newborn_winter_care_final.mp4",
    expected_width=1080,
    expected_height=1920,
    expected_fps=25.0,
    target_lufs=-70.0,
    immutable_dir=base / "01_input_immutable",
    report_json=base / "11_qc" / "qc_final_1080p_25fps.json",
    report_md=base / "11_qc" / "qc_final_1080p_25fps.md",
)
r_sil = qc_validator.audit_export(
    base / "10_exports" / "pookie_mart_newborn_winter_care_silent_master.mp4",
    expected_width=1080,
    expected_height=1920,
    expected_fps=25.0,
    target_lufs=-70.0,
    immutable_dir=base / "01_input_immutable",
    report_json=base / "11_qc" / "qc_silent_master_1080p_25fps.json",
    report_md=base / "11_qc" / "qc_silent_master_1080p_25fps.md",
)
print("FINAL:", r_fin["verdict"], r_fin["blocking_issues"], r_fin["source_immutability"]["status"])
print("SILENT:", r_sil["verdict"], r_sil["blocking_issues"], r_sil["source_immutability"]["status"])


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


files = [
    "01_input_immutable/brand_overrides/pookie_mart_bd_logo.jpg",
    "01_input_immutable/scripts/script_locked.md",
    "01_input_immutable/images_and_photos/SH001_opening.jpg",
    "01_input_immutable/images_and_photos/SH001_alt_upright.jpg",
    "01_input_immutable/images_and_photos/SH002A_clothing_layers.jpg",
    "06_working/ai_i2v_and_depth/flow_clips/SH002_Mother_dressing_newborn_baby_9af8c0a3_1080p.mp4",
    "06_working/ai_i2v_and_depth/flow_clips/SH003A_Newborn_sleeping_safely_in_crib_eeed6163_1080p.mp4",
    "06_working/ai_i2v_and_depth/flow_clips/SH004_Mother_bathing_and_moisturizing_e9e9df47_1080p.mp4",
    "06_working/ai_i2v_and_depth/flow_clips/SH005_Pediatrician_examining_newborn_baby_1a126fc2_1080p.mp4",
    "06_working/graphics/SH001_framed_1080p.png",
    "06_working/graphics/SH006B_end_card_v2.png",
    "08_subtitles/pookie_mart_newborn_winter_care_28s_bn.ass",
    "08_subtitles/pookie_mart_newborn_winter_care_28s_bn.srt",
    "10_exports/pookie_mart_newborn_winter_care_final.mp4",
    "10_exports/pookie_mart_newborn_winter_care_silent_master.mp4",
]

manifest = {
    "project_id": "20261220_pookie_mart_newborn_winter_care",
    "brand": "Pookie Mart BD",
    "mode_executed": "MODE_C_HYBRID (zero-upscale framed SH001 image + 4 native 1080p Flow clips + 1080p branded End Card)",
    "export_spec": {
        "width": 1080,
        "height": 1920,
        "aspect": "9:16",
        "fps": 25.0,
        "cfr": True,
        "codec": "H.264 High",
        "pix_fmt": "yuv420p",
        "color": "bt709",
        "audio": "AAC-LC 48kHz stereo (intentional silent track)",
        "duration_sec": r_fin["probe"]["duration_sec"],
    },
    "assets": [
        {
            "rel_path": rel,
            "size_bytes": (base / rel).stat().st_size,
            "sha256": sha256_file(base / rel),
        }
        for rel in files
    ],
    "missing_or_unavailable_assets": [
        {
            "asset": "SH001.mp4",
            "status": "MISSING_VIDEO_CLIP",
            "handling": "Used approved native 756x1344 SH001_opening.jpg centered inside zero-upscale 1080x1920 warm cream blurred canvas.",
        },
        {
            "asset": "SH006A.mp4",
            "status": "MISSING_VIDEO_CLIP",
            "handling": "Not fabricated; transitions smoothly from SH005 to branded SH006B_end_card_v2.png.",
        },
        {
            "asset": "bengali_female_voiceover.wav",
            "status": "MISSING_AUDIO_DEPENDENCY",
            "handling": "No local Bengali TTS installed and paid APIs prohibited; silent master exported.",
        },
        {
            "asset": "background_music.wav",
            "status": "MISSING_AUDIO_DEPENDENCY",
            "handling": "Silent master prepared for adding Meta Sound Collection music during Facebook/Instagram upload.",
        },
    ],
    "stray_audio_removed": "SH005 English AI speech ('You are doing a great job.') stripped cleanly.",
}

out_manifest = base / "12_manifests" / "production_asset_manifest.json"
out_manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
(base / "10_exports" / "production_asset_manifest.json").write_text(
    json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
)
print("Manifest written:", out_manifest)
