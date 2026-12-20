import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

BASE = Path(r"C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION\01_projects\mode_c_hybrid\20261220_pookie_mart_newborn_winter_care")
FFMPEG = Path(r"C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION\08_tools\ffmpeg\bin\ffmpeg.exe")
FFPROBE = Path(r"C:\Users\md_alamin\Desktop\DEV\VIDEO PRODUCTION\08_tools\ffmpeg\bin\ffprobe.exe")
OUT_DIR = BASE / "07_audio" / "vo_generated"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "bn-BD-NabanitaNeural"

# Exact visual windows of our 28.08s video:
# S01: 0.00 - 4.65 (4.65s)
# S02: 4.85 - 9.10 (4.25s)
# S03: 9.30 - 13.55 (4.25s)
# S04: 13.75 - 18.00 (4.25s)
# S05: 18.20 - 22.45 (4.25s)
# S06: 22.75 - 27.85 (5.10s)
SEGMENTS = [
    ("S01", 0.25, 4.60, "-4%", "শীতের যত্নে একটু সচেতনতা, নবজাতকের নিরাপদ শৈশব।"),
    ("S02", 4.85, 9.05, "+4%", "নরম, স্তরে স্তরে পোশাক পরান। বুক বা ঘাড়ে উষ্ণতা দেখুন, ঘরে টুপি খুলে দিন।"),
    ("S03", 9.30, 13.50, "+2%", "চিত করে সমতল ও শক্ত বিছানায় শোয়ান। বালিশ, পুতুল ও ঢিলেঢালা কম্বল নয়।"),
    ("S04", 13.75, 17.95, "+4%", "কুসুম গরম পানিতে সংক্ষিপ্ত গোসল করিয়ে দ্রুত শুকান। আগুন ও হিটার থেকে দূরে রাখুন।"),
    ("S05", 18.15, 22.45, "+10%", "ঠান্ডা শরীর, শ্বাসকষ্ট, নীলচে ঠোঁট, খিঁচুনি বা তিন মাসের নিচে জ্বর আটত্রিশ ডিগ্রি হলেই দ্রুত ডাক্তার দেখান।"),
    ("S06", 22.90, 27.75, "-4%", "নবজাতকের শীতকালীন যত্নে সচেতন হোন। সুস্থ থাকুক প্রতিটি ছোট্ট প্রাণ।"),
]


def ffprobe_dur(path: Path) -> float:
    out = subprocess.check_output(
        [str(FFPROBE), "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


async def synth_all() -> None:
    report = []
    for sid, t_start, t_end, rate, text in SEGMENTS:
        raw_mp3 = OUT_DIR / f"{sid}_raw.mp3"
        clean_wav = OUT_DIR / f"{sid}.wav"
        comm = edge_tts.Communicate(text=text, voice=VOICE, rate=rate)
        await comm.save(str(raw_mp3))
        # Convert to 48kHz 24-bit stereo WAV and trim leading/trailing dead silence cleanly
        subprocess.run(
            [
                str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(raw_mp3),
                "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse,aresample=48000",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
                str(clean_wav),
            ],
            check=True,
        )
        dur = ffprobe_dur(clean_wav)
        window = round(t_end - t_start, 3)
        report.append({
            "scene_id": sid,
            "voice_id": VOICE,
            "rate": rate,
            "text": text,
            "target_start_sec": t_start,
            "target_end_sec": t_end,
            "window_sec": window,
            "actual_dur_sec": round(dur, 3),
            "fits_window": dur <= window,
            "file": str(clean_wav),
        })
        print(f"{sid}: dur={dur:.2f}s / window={window:.2f}s | fits={dur <= window}")

    (BASE / "07_audio" / "vo_timing_map.json").write_text(
        json.dumps({"engine": "edge-tts", "voice_id": VOICE, "sample_rate_hz": 48000, "segments": report}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    asyncio.run(synth_all())
