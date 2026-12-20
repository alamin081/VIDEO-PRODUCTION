"""Local graphics & safe-zone overlay generator (Pillow plates/logos + FFmpeg libass Bangla/English text)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from common import (
    WORKSPACE_ROOT,
    assert_not_immutable_media,
    bt709_args,
    ffmpeg_escape_filter_path,
    require_ffmpeg,
    run_cmd,
    select_video_encoder,
)

SAFE_ZONES = {
    "16:9": {"w": 1920, "h": 1080, "top": 108, "bottom": 108, "left": 192, "right": 192},
    "9:16": {"w": 1080, "h": 1920, "top": 220, "bottom": 420, "left": 60, "right": 180},
    "1:1":  {"w": 1080, "h": 1080, "top": 86, "bottom": 86, "left": 86, "right": 86},
    "4:5":  {"w": 1080, "h": 1350, "top": 108, "bottom": 108, "left": 86, "right": 86},
}


def _has_bangla(text: str) -> bool:
    return any("\u0980" <= ch <= "\u09FF" for ch in text)


def _fmt_ass(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    h, rem = divmod(cs, 3600_00)
    m, rem = divmod(rem, 60_00)
    s, cs = divmod(rem, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def build_graphic_card_png(
    output_png: Path,
    width: int = 1920,
    height: int = 1080,
    bg_rgb: tuple[int, int, int] = (18, 22, 32),
    accent_rgb: tuple[int, int, int] = (230, 126, 34),
) -> Path:
    """Create a clean branded solid graphic-card backdrop PNG (text rendered via libass for Bangla/English safety)."""
    safe_out = assert_not_immutable_media(output_png)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (width, height), bg_rgb)
    dr = ImageDraw.Draw(im)
    bar_h = max(8, height // 90)
    dr.rectangle([0, height - bar_h, width, height], fill=accent_rgb)
    dr.rectangle([0, 0, width, bar_h], fill=accent_rgb)
    im.save(safe_out)
    return safe_out


def build_lower_third_plate_png(
    output_png: Path,
    aspect: str = "16:9",
    accent_rgb: tuple[int, int, int] = (230, 126, 34),
) -> Path:
    """Create a transparent RGBA safe-zone lower-third backing bar."""
    sz = SAFE_ZONES[aspect]
    w, h = sz["w"], sz["h"]
    safe_out = assert_not_immutable_media(output_png)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    bar_w = int((w - sz["left"] - sz["right"]) * 0.72)
    bar_h = max(92, h // 12)
    x0 = sz["left"]
    y0 = h - sz["bottom"] - bar_h - (28 if aspect != "9:16" else 160)
    dr.rounded_rectangle([x0, y0, x0 + bar_w, y0 + bar_h], radius=14, fill=(14, 18, 26, 185))
    dr.rectangle([x0, y0 + 12, x0 + 8, y0 + bar_h - 12], fill=(*accent_rgb, 255))
    im.save(safe_out)
    return safe_out


def build_overlays_ass(
    graphics_cues: list[dict[str, Any]],
    output_ass: Path,
    aspect: str = "16:9",
) -> Path:
    """
    Build a HarfBuzz/libass .ass overlay script for titles, lower thirds, and callouts.
    Guarantees crisp Unicode Bangla and English rendering inside platform safe zones.
    """
    sz = SAFE_ZONES[aspect]
    safe_out = assert_not_immutable_media(output_ass)
    safe_out.parent.mkdir(parents=True, exist_ok=True)

    all_text = " ".join(str(c.get("text", "")) for c in graphics_cues)
    font = "Nirmala UI" if _has_bangla(all_text) else "Segoe UI"
    title_sz = 64 if aspect == "16:9" else 56
    lt_sz = 42 if aspect == "16:9" else 40
    top_margin = sz["top"] + 16
    lt_margin_v = sz["bottom"] + {"16:9": 38, "4:5": 165, "1:1": 155, "9:16": 230}[aspect]

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {sz['w']}",
        f"PlayResY: {sz['h']}",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: TitleTop,{font},{title_sz},&H00FFFFFF,&H0000FFFF,&H00121620,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,8,{sz['left']},{sz['right']},{top_margin},1",
        f"Style: LowerThird,{font},{lt_sz},&H00FFFFFF,&H0000FFFF,&H00121620,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,1,{sz['left'] + 24},{sz['right']},{lt_margin_v},1",
        f"Style: CenterCard,{font},{title_sz},&H00FFFFFF,&H0000FFFF,&H00121620,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,5,{sz['left']},{sz['right']},40,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    for cue in graphics_cues:
        txt = str(cue.get("text", "")).strip()
        if not txt:
            continue
        st = float(cue["start_sec"])
        en = float(cue["end_sec"])
        if en <= st:
            continue
        ctype = cue.get("type", "title_top")
        style = {"title_top": "TitleTop", "lower_third": "LowerThird", "center_card": "CenterCard"}.get(ctype, "TitleTop")
        ass_txt = txt.replace("\n", "\\N")
        # Gentle fade in/out (250 ms)
        lines.append(f"Dialogue: 1,{_fmt_ass(st)},{_fmt_ass(en)},{style},,0,0,0,,{{\\fad(250,250)}}{ass_txt}")

    safe_out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return safe_out


def apply_graphics_and_logo(
    video_path: Path,
    output_path: Path,
    overlays_ass: Path | None = None,
    logo_path: Path | None = None,
    aspect: str = "16:9",
    prefer_nvenc: bool = True,
) -> dict[str, Any]:
    """Composite safe-zone libass graphics and optional brand logo onto a video."""
    ffmpeg, _ = require_ffmpeg()
    safe_out = assert_not_immutable_media(output_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    enc_name, enc_args = select_video_encoder(prefer_nvenc=prefer_nvenc, crf=17, nvenc_cq=19)
    sz = SAFE_ZONES[aspect]

    inputs = ["-i", str(video_path)]
    filters: list[str] = []
    cur = "[0:v]"

    if logo_path and logo_path.is_file():
        logo_w = max(48, int(sz["w"] * 0.06))
        lx = sz["w"] - sz["right"] - logo_w
        ly = sz["top"]
        inputs += ["-i", str(logo_path)]
        filters.append(f"[1:v]scale={logo_w}:-1:flags=lanczos,format=rgba,colorchannelmixer=aa=0.80[lg]")
        filters.append(f"{cur}[lg]overlay={lx}:{ly}[vlg]")
        cur = "[vlg]"

    if overlays_ass and overlays_ass.is_file():
        esc = ffmpeg_escape_filter_path(overlays_ass)
        fdir = WORKSPACE_ROOT / "02_shared_assets" / "fonts"
        ass_f = f"ass='{esc}'"
        if fdir.is_dir() and any(fdir.iterdir()):
            ass_f += f":fontsdir='{ffmpeg_escape_filter_path(fdir)}'"
        filters.append(f"{cur}{ass_f},format=yuv420p[vout]")
    else:
        filters.append(f"{cur}format=yuv420p[vout]")

    cmd = [
        str(ffmpeg), "-hide_banner", "-y",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "0:a?",
        *enc_args, *bt709_args(),
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(safe_out),
    ]
    run_cmd(cmd)
    return {
        "operation": "apply_graphics_and_logo",
        "overlays_ass": str(overlays_ass) if overlays_ass else None,
        "logo": str(logo_path) if logo_path else None,
        "encoder": enc_name,
        "output": str(safe_out),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Local safe-zone graphics & logo overlay tool.")
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cues-json", type=Path, default=None)
    parser.add_argument("--logo", type=Path, default=None)
    parser.add_argument("--aspect", choices=list(SAFE_ZONES), default="16:9")
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args()

    ass_path = None
    if args.cues_json:
        cues = json.loads(args.cues_json.read_text(encoding="utf-8"))
        ass_path = build_overlays_ass(cues, args.output.parent / f"{args.output.stem}_gfx.ass", args.aspect)
    res = apply_graphics_and_logo(args.video, args.output, ass_path, args.logo, args.aspect, not args.cpu)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
