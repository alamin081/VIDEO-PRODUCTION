"""Script analyzer: parses English & Bangla scripts into structured scenes, narration, visual cues, and duration estimates."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from common import assert_not_immutable_media, save_json

BANGLA_RE = re.compile(r"[\u0980-\u09FF]+")
WORD_RE = re.compile(r"[\u0980-\u09FFa-zA-Z0-9']+")
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "your", "our",
    "you", "are", "was", "were", "will", "have", "has", "not", "but", "about",
    "একটি", "এবং", "জন্য", "সাথে", "থেকে", "এই", "যে", "করে", "হয়", "করা", "আপনার", "আমাদের",
}
LOCATION_HINTS = {
    "studio", "office", "street", "city", "room", "kitchen", "mountain", "beach", "cafe",
    "market", "outdoor", "indoor", "stage", "lab", "workshop", "forest", "home",
    "স্টুডিও", "অফিস", "রাস্তা", "শহর", "ঘর", "রান্নাঘর", "পাহাড়", "সমুদ্র", "বাজার", "বাড়ি",
}
ACTION_HINTS = {
    "pour", "walk", "show", "build", "create", "open", "close", "zoom", "pan", "cook",
    "run", "speak", "talk", "hold", "type", "click", "reveal", "cut", "demonstrate", "watch",
    "দেখান", "হাঁটা", "তৈরি", "খোলা", "কথা", "ধরা", "কাজ", "ব্যবহার", "শুরু",
}


def detect_language(text: str) -> str:
    has_bn = bool(BANGLA_RE.search(text))
    has_en = bool(re.search(r"[a-zA-Z]", text))
    if has_bn and has_en:
        return "mixed_bn_en"
    if has_bn:
        return "bn"
    return "en"


def _strip_markdown(text: str) -> str:
    cleaned = re.sub(r"\*\*|__|`|#", "", text)
    cleaned = re.sub(r"\[[^\]]*\]", "", cleaned)  # strip [VISUAL: ...], [PAUSE ...], etc.
    return re.sub(r"\s+", " ", cleaned).strip()


def _extract_bracket_cue(block: str, tag: str) -> str | None:
    m = re.search(rf"\[{tag}\s*:\s*([^\]]+)\]", block, re.IGNORECASE)
    return m.group(1).strip() if m else None


def _extract_keywords(text: str) -> tuple[list[str], list[str], list[str], list[str]]:
    tokens = [t.lower() for t in WORD_RE.findall(text)]
    filtered = [t for t in tokens if len(t) > 2 and t not in STOPWORDS]
    unique_kw = list(dict.fromkeys(filtered))[:12]
    locations = [t for t in unique_kw if t in LOCATION_HINTS]
    actions = [t for t in unique_kw if t in ACTION_HINTS]
    objects = [t for t in unique_kw if t not in LOCATION_HINTS and t not in ACTION_HINTS][:8]
    return unique_kw, actions, locations, objects


def _parse_sections(raw_text: str) -> list[dict[str, str]]:
    """
    Parse scripts written as:
    - Markdown headings (`## S01 ...` or `### Scene 1: ...`)
    - Scene prefixes (`Scene 1:`, `S01:`, `দৃশ্য ১:`)
    - Blank-line separated paragraphs
    """
    text = raw_text.replace("\r\n", "\n").strip()
    if not text:
        raise ValueError("Script file is empty.")

    # Split on explicit markdown headings or Scene markers first
    pattern = re.compile(r"^(?:#{1,3}\s+.*|(?:Scene|SCENE|দৃশ্য)\s+\S+.*|S\d{2,3}\s*[:\-–].*)$", re.MULTILINE)
    matches = list(pattern.finditer(text))
    sections: list[dict[str, str]] = []

    if matches:
        for i, m in enumerate(matches):
            header = m.group(0).lstrip("#").strip()
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[start:end].strip()
            if not body and header:
                body = header
            sections.append({"header": header, "body": body})
    else:
        chunks = [c.strip() for c in re.split(r"\n\s*\n+", text) if c.strip()]
        for idx, ch in enumerate(chunks, start=1):
            sections.append({"header": f"Scene {idx}", "body": ch})

    return sections


def analyze_script(
    script_path: Path,
    target_wpm: float = 150.0,
    min_scene_sec: float = 2.0,
    max_scene_sec: float = 12.0,
    out_breakdown_json: Path | None = None,
    out_vo_clean_txt: Path | None = None,
) -> dict[str, Any]:
    raw_text = script_path.read_text(encoding="utf-8")
    sections = _parse_sections(raw_text)
    total_scenes = len(sections)

    scenes: list[dict[str, Any]] = []
    vo_lines: list[str] = []
    cursor = 0.0

    for idx, sec in enumerate(sections, start=1):
        scene_id = f"SH{idx:03d}"
        body = sec["body"]
        header = sec["header"]

        visual_req = _extract_bracket_cue(body, "VISUAL") or _extract_bracket_cue(body, "SHOT")
        text_overlay = _extract_bracket_cue(body, "TEXT") or _extract_bracket_cue(body, "TITLE")
        audio_cue = _extract_bracket_cue(body, "SFX") or _extract_bracket_cue(body, "AUDIO")
        source_hint = _extract_bracket_cue(body, "ASSET") or _extract_bracket_cue(body, "SOURCE")
        motion_hint = _extract_bracket_cue(body, "MOTION")

        narration = _strip_markdown(body)
        if not narration:
            narration = _strip_markdown(header)

        words = WORD_RE.findall(narration)
        word_count = len(words)
        # Check explicit duration tag e.g. [DUR: 3.5]
        dur_tag = _extract_bracket_cue(body, "DUR")
        if dur_tag:
            m_dur = re.search(r"\d+(?:\.\d+)?", dur_tag)
            est_dur = float(m_dur.group(0)) if m_dur else 3.0
        else:
            raw_dur = (word_count / max(target_wpm, 80.0)) * 60.0 + 0.45
            est_dur = round(max(min_scene_sec, min(max_scene_sec, raw_dur)), 2)

        beat_role = "body"
        if idx == 1:
            beat_role = "hook"
        elif idx == total_scenes:
            beat_role = "cta_outro"
        elif idx == 2 and total_scenes >= 4:
            beat_role = "setup"

        keywords, actions, locations, objects = _extract_keywords(f"{header} {visual_req or ''} {narration}")
        lang = detect_language(narration)
        # Suggest concise on-screen text when not specified (flagged as suggestion)
        suggested_overlay = text_overlay if text_overlay else " ".join(words[:5])

        scenes.append({
            "scene_id": scene_id,
            "order": idx,
            "header": header,
            "beat_role": beat_role,
            "language": lang,
            "narration": narration,
            "word_count": word_count,
            "est_start_sec": round(cursor, 2),
            "est_duration_sec": est_dur,
            "est_end_sec": round(cursor + est_dur, 2),
            "visual_requirement": visual_req or f"Visual matching: {' '.join(keywords[:6]) or narration[:60]}",
            "visual_is_suggestion": visual_req is None,
            "explicit_source_hint": source_hint,
            "motion_hint": motion_hint,
            "on_screen_text": suggested_overlay,
            "on_screen_text_is_suggestion": text_overlay is None,
            "audio_cue": audio_cue,
            "keywords": keywords,
            "subjects_and_objects": objects,
            "actions": actions,
            "locations": locations,
        })
        cursor += est_dur
        if narration:
            vo_lines.append(narration)

    breakdown = {
        "schema_version": "1.0",
        "source_script": str(script_path.resolve()),
        "language": detect_language(raw_text),
        "target_wpm": target_wpm,
        "scene_count": len(scenes),
        "total_words": sum(s["word_count"] for s in scenes),
        "estimated_total_sec": round(cursor, 2),
        "scenes": scenes,
    }

    if out_breakdown_json:
        save_json(out_breakdown_json, breakdown)
    if out_vo_clean_txt:
        safe_txt = assert_not_immutable_media(out_vo_clean_txt)
        safe_txt.parent.mkdir(parents=True, exist_ok=True)
        safe_txt.write_text("\n\n".join(vo_lines) + "\n", encoding="utf-8")

    return breakdown


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze English & Bangla scripts into structured scenes.")
    parser.add_argument("script", type=Path)
    parser.add_argument("--wpm", type=float, default=150.0)
    parser.add_argument("--min-sec", type=float, default=2.0)
    parser.add_argument("--max-sec", type=float, default=12.0)
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--out-vo", type=Path, default=None)
    args = parser.parse_args()

    res = analyze_script(args.script, args.wpm, args.min_sec, args.max_sec, args.out_json, args.out_vo)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
