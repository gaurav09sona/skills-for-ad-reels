#!/usr/bin/env python3
"""Finds the time of every script word in a recording you already have, and lists where the two differ.

Use it for your own voice, or audio exported from any voice service. Writes the same voice.json as speak.py.
usage: align.py <audio> <script.txt|script.json> --out voice.json [--model small.en]
Words it did not hear get a guessed time and "guess": true. The listing can be the listener's mistake: check by ear.
exit codes: 0 ok, 1 bad input or a recording of something else, 2 missing package (see voice-setup.mjs --align)
"""
import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from speak import MARK, read_script  # noqa: E402
from voice_env import fill_times, require  # noqa: E402

LOWEST_MATCH = 0.6


def pieces(text):
    """well-known, -> [well, known]; You’d -> [you'd]; a lone dash -> []"""
    found = re.split(r"[^\w']+", text.lower().replace("’", "'"))
    return [p for p in (f.strip("'_") for f in found) if p]


def match(lines, heard):
    script, owners, words = [], [], []
    for l in lines:
        for t in MARK.sub(r"\1", l["text"]).split():
            parts = pieces(t)
            if not parts:
                continue
            script += parts
            owners += [len(words)] * len(parts)
            words.append({"line": l["id"], "text": t, "start": None, "end": None})
    ears = []
    for h in heard:
        parts = pieces(h["text"])
        step = (h["end"] - h["start"]) / max(1, len(parts))
        ears += [(p, h["start"] + step * k, h["start"] + step * (k + 1)) for k, p in enumerate(parts)]
    diffs = []
    for op, a, b, c, d in SequenceMatcher(None, script, [e[0] for e in ears], autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(b - a):
                w, (_, start, end) = words[owners[a + k]], ears[c + k]
                w["start"] = start if w["start"] is None else w["start"]
                w["end"] = end
            continue
        when = ears[c][1] if c < len(ears) else (ears[-1][2] if ears else 0)
        said, wrote = " ".join(e[0] for e in ears[c:d]), " ".join(script[a:b])
        diffs.append(f'{when:.1f}s: ' + (f'script "{wrote}", heard "{said}"' if said and wrote else f'not heard: "{wrote}"' if wrote else f'extra: "{said}"'))
    ratio = sum(w["start"] is not None for w in words) / max(1, len(words))
    fill_times(words, ears[0][1] if ears else 0.0, ears[-1][2] if ears else 0.0)
    out = []
    for l in lines:
        mine = [{"id": i, "text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3), **({"guess": True} if w.get("guess") else {})}
                for i, w in enumerate(words) if w["line"] == l["id"]]
        out.append({"id": l["id"], "text": MARK.sub(r"\1", l["text"]), "start": mine[0]["start"], "end": mine[-1]["end"],
                    **({"shot": l["shot"]} if l.get("shot") else {}), "words": mine})
    return {"lines": out}, diffs, ratio


def snap(heard, loud, step=0.01, pause=0.1):
    """The listener often starts a word inside the silence before it, or in the tail of the word before that silence.
    Move such a start to where the sound begins again.

    loud: one True or False per step of audio. Only a quiet stretch of at least `pause` seconds counts, so the short
    stop inside a word like "spaghetti" is left alone.
    """
    for h in heard:
        end, quiet = min(len(loud), int(h["end"] / step)), 0
        for i in range(int(h["start"] / step), end):
            if not loud[i]:
                quiet += 1
                continue
            if quiet >= pause / step:
                h["start"] = i * step
            quiet = 0
    return heard


def decode(path):
    """16 kHz mono samples through ffmpeg. The listener's own decoder breaks when its audio library is updated."""
    import subprocess

    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        raise ValueError(f"ffmpeg could not read {path}: {r.stderr.decode(errors='replace').strip()}")
    return np.frombuffer(r.stdout, dtype=np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("script")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="small.en")
    a = ap.parse_args()
    try:
        lines = read_script(a.script)
        if not Path(a.audio).is_file():
            raise ValueError(f"there is no file {a.audio}")
    except (ValueError, KeyError, OSError) as e:
        sys.stderr.write(f"{e}\n")
        sys.exit(1)
    whisper = require("faster_whisper", "tools/voice-setup.mjs --align")
    try:
        samples = decode(a.audio)
    except (ValueError, OSError) as e:
        sys.stderr.write(f"{e}\n")
        sys.exit(1)
    segments, _ = whisper.WhisperModel(a.model, device="cpu", compute_type="int8").transcribe(samples, language="en", word_timestamps=True)
    heard = [{"text": w.word, "start": float(w.start), "end": float(w.end)} for s in segments for w in s.words or []]
    blocks = abs(samples[:len(samples) // 160 * 160].reshape(-1, 160)).max(axis=1)
    snap(heard, (blocks > max(0.004, float(blocks.max()) * 0.02)).tolist())
    v, diffs, ratio = match(lines, heard)
    for d in diffs:
        print(d)
    if ratio < LOWEST_MATCH:
        sys.stderr.write(f"only {ratio:.0%} of the script was heard in this recording; is it the right file?\n")
        sys.exit(1)
    result = {"audio": str(a.audio), "engine": f"faster-whisper {a.model}", "seconds": round(len(samples) / 16000, 3), **v}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{ratio:.0%} of the script words heard: {a.out}")


if __name__ == "__main__":
    main()
