#!/usr/bin/env python3
"""Turn word timings into caption pages and subtitle files.

    python3 captions.py words.json --preset short          # -> words.pages.json + .srt + .vtt + .ass
    python3 captions.py words.json --preset long --upper=no --formats srt,vtt

Presets (override any value with flags):
    short   1-3 words a page, 1 line, UPPERCASE    - Reels / TikTok / Shorts word-pop
    karaoke 4-6 words a page, up to 2 lines        - whole phrase shown, active word lit
    long    up to 2 lines of 42 chars              - YouTube / longform / accessibility
Pages break at sentence ends, at pauses longer than --pause, and at the size limits.
Standard library only (Python 3.9+).
"""
import argparse
import json
import os
import re

PRESETS = {
    "short":   dict(max_words=3, max_chars=16, max_lines=1, upper=True,  min_dur=0.45, pause=0.30),
    "karaoke": dict(max_words=6, max_chars=22, max_lines=2, upper=False, min_dur=0.70, pause=0.40),
    "long":    dict(max_words=16, max_chars=42, max_lines=2, upper=False, min_dur=1.00, pause=0.60),
}
SENTENCE_END = re.compile(r"[.!?…]['\")\]]*$")
CLAUSE_END = re.compile(r"[,;:—–-]['\")\]]*$")


def paginate(words, o):
    pages, cur = [], []

    def flush():
        if cur:
            pages.append(cur.copy())
            cur.clear()

    for i, w in enumerate(words):
        if cur:
            gap = w["start"] - cur[-1]["end"]
            text_len = len(" ".join(x["text"] for x in cur + [w]))
            too_long = text_len > o.max_chars * o.max_lines or len(cur) >= o.max_words
            if gap > o.pause or too_long or SENTENCE_END.search(cur[-1]["text"]):
                flush()
            elif CLAUSE_END.search(cur[-1]["text"]) and len(cur) >= max(2, o.max_words // 2):
                flush()
        cur.append(w)
    flush()

    out = []
    for n, pw in enumerate(pages):
        start, end = pw[0]["start"], pw[-1]["end"]
        nxt = pages[n + 1][0]["start"] if n + 1 < len(pages) else end + 1.0
        end = min(max(end + 0.15, start + o.min_dur), nxt)  # hold briefly, never overlap the next page
        texts = [w["text"].upper() if o.upper else w["text"] for w in pw]
        out.append({
            "start": round(start, 3), "end": round(end, 3),
            "lines": break_lines(texts, o.max_chars, o.max_lines),
            "words": [{"text": t, "start": w["start"], "end": w["end"]} for t, w in zip(texts, pw)],
        })
    return out


def break_lines(texts, max_chars, max_lines):
    """Return lines as lists of word indices, balanced when there are two."""
    if max_lines == 1 or len(" ".join(texts)) <= max_chars:
        return [list(range(len(texts)))]
    best, best_score = None, None
    for k in range(1, len(texts)):
        a, b = " ".join(texts[:k]), " ".join(texts[k:])
        score = abs(len(a) - len(b)) + (100 if max(len(a), len(b)) > max_chars else 0)
        if best_score is None or score < best_score:
            best, best_score = k, score
    return [list(range(best)), list(range(best, len(texts)))]


def ts(t, sep=","):
    ms = int(round(max(t, 0) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def page_text(p, joiner="\n"):
    return joiner.join(" ".join(p["words"][i]["text"] for i in line) for line in p["lines"])


def write_srt(pages, path):
    with open(path, "w", encoding="utf-8") as f:
        for n, p in enumerate(pages, 1):
            f.write(f"{n}\n{ts(p['start'])} --> {ts(p['end'])}\n{page_text(p)}\n\n")


def write_vtt(pages, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write("WEBVTT\n\n")
        for p in pages:
            f.write(f"{ts(p['start'], '.')} --> {ts(p['end'], '.')}\n{page_text(p)}\n\n")


def write_ass(pages, path, w=1080, h=1920):
    """ASS with per-word karaoke timing (\\k), for players / ffmpeg builds with libass."""
    def at(t):
        hh, rem = divmod(t, 3600)
        mm, ss = divmod(rem, 60)
        return f"{int(hh)}:{int(mm):02d}:{ss:05.2f}"
    size = round(h * (0.045 if h > w else 0.06))
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
                "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
                "MarginL, MarginR, MarginV, Encoding\n"
                f"Style: Default,Arial,{size},&H0000E6FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,"
                f"{max(2, size // 12)},0,2,64,64,{round(h * (0.30 if h > w else 0.08))},1\n\n"
                "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        for p in pages:
            parts, t = [], p["start"]
            for li, line in enumerate(p["lines"]):
                for i in line:
                    wd = p["words"][i]
                    lead = max(0, wd["start"] - t)
                    if lead > 0.01:
                        parts.append(f"{{\\k{round(lead * 100)}}}")
                    parts.append(f"{{\\k{max(1, round((wd['end'] - wd['start']) * 100))}}}{wd['text']} ")
                    t = wd["end"]
                if li < len(p["lines"]) - 1:
                    parts.append("\\N")
            f.write(f"Dialogue: 0,{at(p['start'])},{at(p['end'])},Default,,0,0,0,,{''.join(parts).strip()}\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", help="words.json from transcribe.py (or any {words:[{text,start,end}]})")
    ap.add_argument("--preset", choices=PRESETS, default="short")
    ap.add_argument("--out", help="output path prefix (default: next to the input)")
    ap.add_argument("--formats", default="pages,srt,vtt,ass")
    ap.add_argument("--size", default="1080x1920", help="video size for .ass layout")
    for k, v in PRESETS["short"].items():
        typ = (lambda s: s.lower() in ("1", "yes", "true")) if isinstance(v, bool) else type(v)
        ap.add_argument(f"--{k.replace('_', '-')}", type=typ, default=None)
    a = ap.parse_args()
    o = argparse.Namespace(**{k: (getattr(a, k) if getattr(a, k) is not None else v) for k, v in PRESETS[a.preset].items()})

    words = json.load(open(a.words, encoding="utf-8"))["words"]
    pages = paginate(words, o)
    prefix = a.out or os.path.splitext(a.words)[0]
    w, h = (int(x) for x in a.size.lower().split("x"))
    fmts = set(a.formats.split(","))
    if "pages" in fmts:
        json.dump({"preset": a.preset, "pages": pages}, open(prefix + ".pages.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    if "srt" in fmts:
        write_srt(pages, prefix + ".srt")
    if "vtt" in fmts:
        write_vtt(pages, prefix + ".vtt")
    if "ass" in fmts:
        write_ass(pages, prefix + ".ass", w, h)
    print(f"{len(pages)} pages from {len(words)} words -> {prefix}.{{{','.join(sorted(fmts))}}}")


if __name__ == "__main__":
    main()
