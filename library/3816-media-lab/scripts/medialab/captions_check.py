"""Caption vs script: do the burned-in captions say the script's words, in the script's order?

Catches the Phase 0 bug class: chunks rendered out of order ("POWER FAST THE"), dropped or doubled words.
Reads an ASS file (Dialogue lines, sorted by start time; word-highlight styles that repeat a chunk once per word
are collapsed) or a words JSON ([{"word", "start", "end"}]), and compares it with the script text.
"""
from __future__ import annotations

import difflib
import json
import re
from pathlib import Path


def _norm(text: str) -> list[str]:
    return [w for w in re.sub(r"[^\w%'’-]+", " ", text.lower().replace("’", "'")).split() if w]


def caption_chunks(path: str | Path) -> list[list[str]]:
    """The caption blocks as shown on screen, in time order (ASS only; a words JSON has no chunks)."""
    path = Path(path)
    if path.suffix.lower() == ".json":
        return []
    events = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("Dialogue:"):
            parts = line.split(",", 9)
            h, m, s = parts[1].split(":")
            events.append((int(h) * 3600 + int(m) * 60 + float(s), re.sub(r"\{[^}]*\}", "", parts[9]).replace("\\N", " ").strip()))
    out, prev = [], None
    for _, t in sorted(events):
        if t and t != prev:
            out.append(_norm(t))
        prev = t
    return out


def sentence_crossings(script: str, chunks: list[list[str]]) -> list[str]:
    """Chunks that run across a sentence end ('POWER FAST THE' = '...power fast. The...'): they read as garbled."""
    ends, i = set(), 0
    for tok in script.split():
        if _norm(tok):
            if re.search(r"[.!?…]['\")]*$", tok):
                ends.add(i)
            i += len(_norm(tok))
    bad, pos = [], 0
    for ch in chunks:
        if any(k in ends for k in range(pos, pos + len(ch) - 1)):
            bad.append(" ".join(ch).upper())
        pos += len(ch)
    return bad


def caption_words(path: str | Path) -> list[str]:
    path = Path(path)
    if path.suffix.lower() == ".json":
        words = json.loads(path.read_text(encoding="utf-8"))
        return _norm(" ".join(w["word"] for w in sorted(words, key=lambda w: w["start"])))
    events = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("Dialogue:"):
            continue
        parts = line.split(",", 9)
        h, m, s = parts[1].split(":")
        start = int(h) * 3600 + int(m) * 60 + float(s)
        text = re.sub(r"\{[^}]*\}", "", parts[9]).replace("\\N", " ").replace("\\n", " ")
        events.append((start, text.strip()))
    events.sort(key=lambda e: e[0])
    out, prev = [], None
    for _, t in events:
        if t and t != prev:  # a highlight style repeats the same chunk once per spoken word
            out.append(t)
        prev = t
    return _norm(" ".join(out))


def compare(script: str, captions: list[str], chunks: list[list[str]] | None = None) -> dict:
    want = _norm(script)
    sm = difflib.SequenceMatcher(a=want, b=captions, autojunk=False)
    ratio = sm.ratio()
    first = next(((i1, i2, j1, j2) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"), None)
    detail = ""
    if first:
        i1, i2, j1, j2 = first
        detail = f"script says '{' '.join(want[max(0, i1 - 2):i2 + 2])}' but captions say '{' '.join(captions[max(0, j1 - 2):j2 + 2])}'"
    status = "PASS" if ratio >= 0.97 else "WARN" if ratio >= 0.9 else "FAIL"
    crossing = sentence_crossings(script, chunks or [])
    if crossing and status == "PASS":
        status = "FAIL"
    return {"status": status, "match": round(ratio, 3), "script_words": len(want), "caption_words": len(captions),
            "first_difference": detail, "crosses_sentence": crossing}
