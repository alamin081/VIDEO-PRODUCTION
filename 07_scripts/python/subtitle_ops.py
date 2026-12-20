"""UTF-8 Bangla and English subtitle builder (.srt, .vtt, safe-zone .ass) and FFmpeg libass renderer."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from common import (
    WORKSPACE_ROOT,
    assert_not_immutable_media,
    bt709_args,
    ffmpeg_escape_filter_path,
    load_json,
    require_ffmpeg,
    run_cmd,
    select_video_encoder,
)

ASPECT_ASS_LAYOUT = {
    "16:9": {"play_res_x": 1920, "play_res_y": 1080, "font_size": 54, "margin_l": 192, "margin_r": 192, "margin_v": 96},
    "9:16": {"play_res_x": 1080, "play_res_y": 1920, "font_size": 56, "margin_l": 70, "margin_r": 190, "margin_v": 440},
    "1:1":  {"play_res_x": 1080, "play_res_y": 1080, "font_size": 48, "margin_l": 90, "margin_r": 90, "margin_v": 100},
    "4:5":  {"play_res_x": 1080, "play_res_y": 1350, "font_size": 50, "margin_l": 90, "margin_r": 90, "margin_v": 130},
}


def _has_bangla(text: str) -> bool:
    return any("\u0980" <= ch <= "\u09FF" for ch in text)


def _fmt_srt(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _fmt_vtt(sec: float) -> str:
    return _fmt_srt(sec).replace(",", ".")


def _fmt_ass(sec: float) -> str:
    cs = int(round(sec * 100))
    h, rem = divmod(cs, 3600_00)
    m, rem = divmod(rem, 60_00)
    s, cs = divmod(rem, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def generate_subtitles(
    cues: list[dict[str, Any]],
    out_dir: Path,
    stem: str,
    aspect: str = "16:9",
    font_name: str | None = None,
) -> dict[str, Any]:
    """Write UTF-8 .srt, .vtt, and safe-zone-compliant .ass files supporting Bangla and English."""
    safe_dir = assert_not_immutable_media(out_dir / f"{stem}.srt").parent
    safe_dir.mkdir(parents=True, exist_ok=True)

    # Validate cue timing integrity
    for idx, c in enumerate(cues):
        if float(c["end"]) <= float(c["start"]):
            raise ValueError(f"Cue #{idx + 1} has non-positive duration: {c}")

    all_text = " ".join(str(c["text"]) for c in cues)
    bangla_detected = _has_bangla(all_text)
    chosen_font = font_name or ("Nirmala UI" if bangla_detected else "Segoe UI")
    layout = ASPECT_ASS_LAYOUT[aspect]

    srt_lines: list[str] = []
    vtt_lines: list[str] = ["WEBVTT", ""]
    ass_lines: list[str] = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {layout['play_res_x']}",
        f"PlayResY: {layout['play_res_y']}",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,{chosen_font},{layout['font_size']},&H00FFFFFF,&H0000FFFF,&H00141414,&H80000000,-1,0,0,0,100,100,0,0,1,3,1.5,2,{layout['margin_l']},{layout['margin_r']},{layout['margin_v']},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    for idx, c in enumerate(cues, start=1):
        st, en, txt = float(c["start"]), float(c["end"]), str(c["text"]).strip()
        srt_lines += [str(idx), f"{_fmt_srt(st)} --> {_fmt_srt(en)}", txt, ""]
        vtt_lines += [f"{_fmt_vtt(st)} --> {_fmt_vtt(en)}", txt, ""]
        ass_txt = txt.replace("\n", "\\N")
        ass_lines.append(f"Dialogue: 0,{_fmt_ass(st)},{_fmt_ass(en)},Default,,0,0,0,,{ass_txt}")

    srt_path = safe_dir / f"{stem}.srt"
    vtt_path = safe_dir / f"{stem}.vtt"
    ass_path = safe_dir / f"{stem}_styled.ass"

    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")
    ass_path.write_text("\n".join(ass_lines) + "\n", encoding="utf-8")

    return {
        "operation": "generate_subtitles",
        "cue_count": len(cues),
        "bangla_unicode_detected": bangla_detected,
        "font_used": chosen_font,
        "aspect": aspect,
        "srt": str(srt_path),
        "vtt": str(vtt_path),
        "ass": str(ass_path),
    }


def burn_subtitles(
    video_path: Path,
    subtitle_path: Path,
    output_path: Path,
    fonts_dir: Path | None = None,
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    """Render .ass or .srt subtitles onto video via FFmpeg libass/HarfBuzz (supports Bangla & English)."""
    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=17, nvenc_cq=19)

    sub_esc = ffmpeg_escape_filter_path(subtitle_path)
    fdir = fonts_dir if (fonts_dir and fonts_dir.is_dir()) else (WORKSPACE_ROOT / "02_shared_assets" / "fonts")
    if subtitle_path.suffix.lower() == ".ass":
        vf = f"ass='{sub_esc}'"
    else:
        vf = f"subtitles='{sub_esc}'"
    if fdir.is_dir() and any(fdir.iterdir()):
        vf += f":fontsdir='{ffmpeg_escape_filter_path(fdir)}'"

    cmd = [
        str(ffmpeg), "-hide_banner", "-y",
        "-i", str(video_path),
        "-vf", vf,
        *enc_args, *bt709_args(),
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(safe_out),
    ]
    run_cmd(cmd)
    return {
        "operation": "burn_subtitles",
        "subtitle_file": str(subtitle_path.resolve()),
        "encoder": enc_name,
        "output": str(safe_out),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Bangla & English subtitle generation and FFmpeg libass rendering.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gen = sub.add_parser("build")
    p_gen.add_argument("cues_json", type=Path, help="JSON list of {start, end, text} cues")
    p_gen.add_argument("out_dir", type=Path)
    p_gen.add_argument("--stem", default="captions")
    p_gen.add_argument("--aspect", choices=list(ASPECT_ASS_LAYOUT), default="16:9")
    p_gen.add_argument("--font", default=None)

    p_burn = sub.add_parser("burn")
    p_burn.add_argument("video", type=Path)
    p_burn.add_argument("subtitle", type=Path)
    p_burn.add_argument("output", type=Path)
    p_burn.add_argument("--fonts-dir", type=Path, default=None)
    p_burn.add_argument("--cpu", action="store_true")

    args = parser.parse_args()
    if args.cmd == "build":
        raw = load_json(args.cues_json)
        cues = raw["cues"] if isinstance(raw, dict) and "cues" in raw else raw
        res = generate_subtitles(cues, args.out_dir, args.stem, args.aspect, args.font)
    else:
        res = burn_subtitles(args.video, args.subtitle, args.output, args.fonts_dir, not args.cpu)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
