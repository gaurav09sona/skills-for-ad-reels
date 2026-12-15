#!/usr/bin/env python3
"""Transcribe a local video/audio file into timed SRT captions.

Timings always come from faster-whisper (local). When --script is given the
caption TEXT comes from the authored lines while Whisper stays the word clock.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path


TOKEN_RE = re.compile(r"[^\W_]+(?:['-][^\W_]+)*", re.UNICODE)


def _norm(text: str) -> list[str]:
    return [t.casefold() for t in TOKEN_RE.findall(text)]


def fmt_ts(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def group_captions(words, max_words: int, max_chars: int, max_gap: float):
    """Group word-level dicts into caption spans."""
    captions: list[dict] = []
    cur: list[dict] = []

    def flush():
        if not cur:
            return
        start = cur[0]["start"]
        end = cur[-1]["end"]
        text = " ".join(w["word"].strip() for w in cur).strip()
        if text:
            captions.append({"start": start, "end": end, "text": text})
        cur.clear()

    for w in words:
        word = w.get("word", "").strip()
        if not word:
            continue
        nxt = dict(w)
        if cur:
            gap = nxt["start"] - cur[-1]["end"]
            would_be = " ".join(c["word"].strip() for c in cur) + " " + word
            too_long = (len(cur) + 1 > max_words) or (len(would_be) > max_chars)
            hard_break = gap > max_gap
            sentence_end = cur[-1]["word"].rstrip().endswith((".", "!", "?", "…"))
            if too_long or hard_break or (sentence_end and gap > 0.15):
                flush()
        cur.append(nxt)
    flush()
    return captions


def authored_captions(words, script_lines: list[str], max_gap: float):
    """Align authored lines to Whisper word timings greedily."""
    spoken = [w for w in words if w.get("word", "").strip()]
    captions: list[dict] = []
    cursor = 0
    for raw in script_lines:
        line = raw.strip()
        if not line:
            continue
        tokens = _norm(line)
        if not tokens or cursor >= len(spoken):
            continue
        best = cursor + len(tokens)
        best_ratio = 0.0
        upper = min(len(spoken), cursor + len(tokens) * 2 + 2)
        for end in range(cursor + 1, upper + 1):
            window_tokens = [tk for sp in spoken[cursor:end]
                             for tk in _norm(sp["word"])]
            ratio = difflib.SequenceMatcher(None, tokens, window_tokens).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best = end
        if best_ratio < 0.25:
            best = min(len(spoken), cursor + len(tokens) * 2)
        seg = spoken[cursor:best]
        if seg:
            captions.append(
                {"start": seg[0]["start"], "end": seg[-1]["end"], "text": line}
            )
        cursor = best
    if cursor < len(spoken):
        rest = spoken[cursor:]
        captions.append(
            {"start": rest[0]["start"], "end": rest[-1]["end"],
             "text": " ".join(w["word"] for w in rest).strip()}
        )
    return captions


def write_srt(captions, path: Path) -> None:
    lines = []
    for i, cap in enumerate(captions, 1):
        lines.append(str(i))
        lines.append(f"{fmt_ts(cap['start'])} --> {fmt_ts(cap['end'])}")
        lines.append(cap["text"])
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("media", help="input video or audio file")
    ap.add_argument("--srt", required=True, help="output .srt path")
    ap.add_argument("--words", help="optional JSON dump of word timings")
    ap.add_argument("--script", help="authored narration text (one line per phrase)")
    ap.add_argument("--model", default="small")
    ap.add_argument("--language", default=None)
    ap.add_argument("--compute_type", default="int8")
    ap.add_argument("--max-words", type=int, default=3)
    ap.add_argument("--max-chars", type=int, default=15)
    ap.add_argument("--max-gap", type=float, default=0.6)
    args = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("ERROR: faster-whisper is not installed. Run: pip install "
              "faster-whisper (in the project venv) and retry.", file=sys.stderr)
        return 2

    model = WhisperModel(args.model, device="auto", compute_type=args.compute_type)
    segments, _info = model.transcribe(
        args.media,
        language=args.language,
        word_timestamps=True,
        vad_filter=True,
    )
    words = []
    for seg in segments:
        for w in (seg.words or []):
            words.append({"word": w.word, "start": w.start, "end": w.end})

    if args.words:
        Path(args.words).write_text(
            json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8"
        )

    if args.script:
        lines = Path(args.script).read_text(encoding="utf-8").splitlines()
        captions = authored_captions(words, lines, args.max_gap)
    else:
        captions = group_captions(words, args.max_words, args.max_chars, args.max_gap)

    if not captions:
        print("ERROR: no speech transcribed; nothing to caption.", file=sys.stderr)
        return 1
    write_srt(captions, Path(args.srt))
    print(f"wrote {len(captions)} captions -> {args.srt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
