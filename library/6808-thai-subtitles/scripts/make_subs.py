#!/usr/bin/env python3
"""Thai subtitles that follow the real voice: SRT + ASS (one rounded plate per cue), optional burn-in.

Timing sources (pick one):
  A) --cues voice/cues.json --alignment voice/take-01.alignment.json   (ElevenLabs timestamps; best)
  B) --srt any.srt                                                    (from Whisper / CapCut / HeyGen; fix text first!)
Optional --audio voice.mp3 snaps cue edges to where speech really starts/stops (ElevenLabs v4 runs ~0.2-0.3 s late).

Examples:
  python3 make_subs.py --cues voice/cues.json --alignment voice/take-01.alignment.json --audio voice/take-01.mp3 --canvas 9:16 --out subs
  python3 make_subs.py --srt raw.srt --canvas 16:9 --out subs --burn edit/picture.mp4
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thai_lines import base_len, best_split, wrap  # noqa: E402

MAX_CUE_S, MIN_CUE_S = 4.0, 0.5
TAIL_PAD_S, MIN_GAP_S = 0.12, 0.04
SNAP_WINDOW_S = 0.40
CANVAS = {  # width, height, max chars per line, font px, plate centre (x, y)
    "9:16": dict(w=1080, h=1920, max_chars=22, size=50, cx=470, cy=1190),
    "16:9": dict(w=1920, h=1080, max_chars=38, size=52, cx=960, cy=968),
    "1:1": dict(w=1080, h=1080, max_chars=26, size=46, cx=540, cy=930),
}
FONT_FILES = [  # used only to MEASURE text width; libass draws with the font name
    "/System/Library/Fonts/Supplemental/Tahoma Bold.ttf", "C:/Windows/Fonts/tahomabd.ttf",
    "/usr/share/fonts/truetype/msttcorefonts/Tahoma_Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf",
]


# ---------- timing ----------

def cues_from_alignment(cues_file: Path, alignment_file: Path) -> list[dict]:
    meta = json.loads(cues_file.read_text(encoding="utf-8"))
    al = json.loads(alignment_file.read_text(encoding="utf-8"))
    chars, starts, ends = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    full = "".join(chars)
    exact = full == meta["tts_text"]
    out, cursor = [], 0
    for cue in meta["cues"]:
        if exact:
            a, b = cue["char_start"], cue["char_end"] - 1
        else:  # provider normalised the text: find the spoken words in order
            a = full.find(cue["say"], cursor)
            if a < 0:
                raise SystemExit(f"❌ หาประโยคนี้ในเสียงไม่เจอ (สคริปต์กับเสียงไม่ตรงกัน): {cue['say']}")
            b = a + len(cue["say"]) - 1
        cursor = b + 1
        while a < b and not chars[a].strip():
            a += 1
        while b > a and not chars[b].strip():
            b -= 1
        out.append({"start": float(starts[a]), "end": float(ends[b]), "display": cue["display"]})
    return out


SRT_TIME = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def cues_from_srt(path: Path) -> list[dict]:
    out = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip()):
        lines = [l for l in block.splitlines() if l.strip()]
        for i, line in enumerate(lines):
            m = SRT_TIME.search(line)
            if m:
                g = [int(x) for x in m.groups()]
                start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
                end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
                text = "|".join(l.strip() for l in lines[i + 1:])
                if text:
                    out.append({"start": start, "end": end, "display": text})
                break
    return out


def speech_spans(audio: Path, noise_db: int = -35, min_silence: float = 0.15) -> list[tuple[float, float]]:
    """Where the voice is actually sounding (complement of ffmpeg silencedetect)."""
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(audio), "-af",
                           f"silencedetect=noise={noise_db}dB:d={min_silence}", "-f", "null", "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    silences, start = [], None
    for line in proc.stderr.splitlines():
        if "silence_start:" in line:
            start = float(line.split("silence_start:")[1].split()[0])
        elif "silence_end:" in line and start is not None:
            silences.append((start, float(line.split("silence_end:")[1].split()[0])))
            start = None
    dur = probe_duration(audio)
    if start is not None:
        silences.append((start, dur))
    spans, t = [], 0.0
    for s, e in silences:
        if s > t:
            spans.append((t, s))
        t = e
    if t < dur:
        spans.append((t, dur))
    return spans


def snap(cues: list[dict], spans: list[tuple[float, float]]) -> None:
    """Move each cue start to the nearest speech onset and end to the nearest speech stop (within 0.4 s)."""
    onsets = [s for s, _ in spans]
    stops = [e for _, e in spans]
    for cue in cues:
        near = min(onsets, key=lambda x: abs(x - cue["start"]), default=None)
        if near is not None and abs(near - cue["start"]) <= SNAP_WINDOW_S:
            cue["start"] = near
        near = min(stops, key=lambda x: abs(x - cue["end"]), default=None)
        if near is not None and abs(near - cue["end"]) <= SNAP_WINDOW_S and near > cue["start"] + MIN_CUE_S:
            cue["end"] = near


# ---------- shaping cues ----------

def split_long(cues: list[dict], max_chars: int) -> list[dict]:
    """Max 2 lines and max 4 s per cue: split into two cues at the best word edge, time by text weight."""
    out = []
    for cue in cues:
        lines = wrap(cue["display"], max_chars)
        dur = cue["end"] - cue["start"]
        if len(lines) <= 2 and dur <= MAX_CUE_S:
            out.append({**cue, "lines": lines})
            continue
        text = " ".join(lines)  # a space is always a legal break, with or without pythainlp
        if len(lines) > 2:
            half = len(lines) // 2
            left, right = " ".join(lines[:half]), " ".join(lines[half:])
        else:
            parts = best_split(text, max_chars)
            if parts is None:
                out.append({**cue, "lines": lines})
                continue
            left, right = parts
        cut = cue["start"] + dur * base_len(left) / max(1, base_len(left) + base_len(right))
        cut = min(max(cut, cue["start"] + 0.55), cue["end"] - 0.55)
        out += split_long([{"start": cue["start"], "end": cut, "display": left},
                           {"start": cut, "end": cue["end"], "display": right}], max_chars)
    return out


def tidy(cues: list[dict]) -> list[dict]:
    cues = sorted(cues, key=lambda c: c["start"])
    for prev, cue in zip(cues, cues[1:]):  # two cues snapped onto the same onset: keep order and room to read
        if cue["start"] < prev["start"] + MIN_CUE_S + MIN_GAP_S:
            cue["start"] = prev["start"] + MIN_CUE_S + MIN_GAP_S
            cue["end"] = max(cue["end"], cue["start"] + MIN_CUE_S)
    for i, cue in enumerate(cues):
        nxt = cues[i + 1]["start"] if i + 1 < len(cues) else None
        end = cue["end"] + TAIL_PAD_S
        if nxt is not None:
            end = min(end, nxt - MIN_GAP_S)
        end = max(end, cue["start"] + MIN_CUE_S)
        if nxt is not None:
            end = min(end, nxt - 0.001)
        cue["end"] = round(end, 3)
        cue["start"] = round(cue["start"], 3)
    return cues


# ---------- writers ----------

def fmt_srt(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def fmt_ass(t: float) -> str:
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def text_width(line: str, size: int, font_file: str | None) -> float:
    if font_file:
        try:
            from PIL import ImageFont
            return ImageFont.truetype(font_file, size).getlength(line)
        except Exception:  # Pillow missing or font unreadable -> estimate
            pass
    ems = sum(0 if ch in "\u0e31\u0e34\u0e35\u0e36\u0e37\u0e38\u0e39\u0e3a\u0e47\u0e48\u0e49\u0e4a\u0e4b\u0e4c\u0e4d"
              else 0.3 if ch == " " else 0.56 if ord(ch) < 128 else 0.62 for ch in line)
    return ems * size


def rounded_rect(w: float, h: float, r: float) -> str:
    """ASS vector drawing of a rounded rectangle (origin top-left)."""
    w, h, r = round(w), round(h), round(min(r, w / 2, h / 2))
    k = round(r * 0.45)
    return (f"m {r} 0 l {w - r} 0 b {w - k} 0 {w} {k} {w} {r} l {w} {h - r} b {w} {h - k} {w - k} {h} {w - r} {h} "
            f"l {r} {h} b {k} {h} 0 {h - k} 0 {h - r} l 0 {r} b 0 {k} {k} 0 {r} 0")


def write_ass(cues: list[dict], path: Path, c: dict, font: str, font_file: str | None, style: str,
              plate_alpha: int) -> None:
    size, cx, cy = c["size"], c["cx"], c["cy"]
    line_h = size * 1.28
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {c['w']}
PlayResY: {c['h']}
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Plate,{font},{size},&H00000000,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Sub,{font},{size},&H00FFFFFF,&H00FFFFFF,&H00101010,&H64000000,-1,0,0,0,100,100,0,0,1,{0 if style == 'plate' else 4},{0 if style == 'plate' else 1},5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows = []
    for cue in cues:
        start, end = fmt_ass(cue["start"]), fmt_ass(cue["end"])
        lines = cue["lines"]
        if style == "plate":
            w = max(text_width(l, size, font_file) for l in lines) + 2 * 30
            h = len(lines) * line_h + 2 * 18
            x0, y0 = cx - w / 2, cy - h / 2
            rows.append(f"Dialogue: 0,{start},{end},Plate,,0,0,0,,{{\\an7\\pos({x0:.0f},{y0:.0f})"
                        f"\\1c&H000000&\\1a&H{plate_alpha:02X}&\\bord0\\shad0\\p1}}{rounded_rect(w, h, 24)}{{\\p0}}")
        text = "\\N".join(l.replace("{", "(").replace("}", ")") for l in lines)
        rows.append(f"Dialogue: 1,{start},{end},Sub,,0,0,0,,{{\\an5\\pos({cx},{cy})\\fade(90,70)}}{text}")
    path.write_text(head + "\n".join(rows) + "\n", encoding="utf-8")


def write_srt(cues: list[dict], path: Path) -> None:
    blocks = [f"{i}\n{fmt_srt(c['start'])} --> {fmt_srt(c['end'])}\n" + "\n".join(c["lines"]) for i, c in enumerate(cues, 1)]
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def probe_duration(path: Path) -> float:
    proc = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    return float(proc.stdout.strip() or 0)


def burn(video: Path, ass: Path, out: Path, fonts_dir: str | None) -> None:
    """Burn the ASS with libass. ffmpeg runs inside the subs folder so Windows paths need no escaping."""
    have = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    if " subtitles " not in have:
        raise SystemExit("❌ ffmpeg เครื่องนี้ไม่มีตัวกรอง subtitles (libass) — ดู references/burn-in.md")
    vf = f"subtitles=filename={ass.name}" + (f":fontsdir='{Path(fonts_dir).as_posix()}'" if fonts_dir else "")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(video.resolve()), "-vf", vf,
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
           "-movflags", "+faststart", str(out.resolve())]
    proc = subprocess.run(cmd, cwd=ass.parent, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise SystemExit(f"❌ burn ไม่สำเร็จ: {proc.stderr.strip()[-400:]}")


def _utf8_console() -> None:
    """Thai text on Windows consoles/pipes: force UTF-8 output."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Thai subtitles from the real voice timing")
    ap.add_argument("--cues", type=Path)
    ap.add_argument("--alignment", type=Path)
    ap.add_argument("--srt", type=Path)
    ap.add_argument("--audio", type=Path, help="final voice; snaps cue edges to real speech")
    ap.add_argument("--offset", type=float, default=0.0, help="seconds added to every cue (e.g. an intro card)")
    ap.add_argument("--canvas", choices=list(CANVAS), default="9:16")
    ap.add_argument("--max-chars", type=int)
    ap.add_argument("--font", default="Tahoma")
    ap.add_argument("--font-file", default=next((f for f in FONT_FILES if os.path.exists(f)), None))
    ap.add_argument("--fonts-dir", help="folder with the font for libass (when the font is not installed)")
    ap.add_argument("--style", choices=["plate", "outline"], default="plate")
    ap.add_argument("--plate-opacity", type=float, default=0.86)
    ap.add_argument("--y", type=int, help="move the subtitle centre (px from top); move UP if it covers the face")
    ap.add_argument("--out", type=Path, default=Path("subs"))
    ap.add_argument("--burn", type=Path, help="video to burn the subtitles into -> <out>/with-subs.mp4")
    args = ap.parse_args(argv)

    if args.srt:
        cues = cues_from_srt(args.srt)
    elif args.cues and args.alignment:
        cues = cues_from_alignment(args.cues, args.alignment)
    else:
        ap.error("ใช้ --cues + --alignment (เสียง ElevenLabs) หรือ --srt")
    if not cues:
        raise SystemExit("❌ ไม่มีซับเลย")
    c = dict(CANVAS[args.canvas])
    if args.max_chars:
        c["max_chars"] = args.max_chars
    if args.y:
        c["cy"] = args.y
    if args.audio:
        snap(cues, speech_spans(args.audio))
    for cue in cues:
        cue["start"] += args.offset
        cue["end"] += args.offset
    try:
        cues = tidy(split_long(cues, c["max_chars"]))
    except ValueError as err:
        raise SystemExit(f"❌ {err}\n   ↳ ติดตั้ง pythainlp (python3 -m pip install pythainlp) หรือใส่ | ตัดบรรทัดเองในสคริปต์")

    args.out.mkdir(parents=True, exist_ok=True)
    srt, ass = args.out / "subtitles-th.srt", args.out / "subtitles-th.ass"
    write_srt(cues, srt)
    alpha = max(0, min(255, round((1 - args.plate_opacity) * 255)))
    write_ass(cues, ass, c, args.font, args.font_file, args.style, alpha)
    print(f"✅ {len(cues)} ซับ → {srt} และ {ass}")
    if args.burn:
        target = args.out / "with-subs.mp4"
        burn(args.burn, ass, target, args.fonts_dir)
        print(f"✅ burn แล้ว → {target}")
    return 0


if __name__ == "__main__":
    _utf8_console()
    sys.exit(main())
