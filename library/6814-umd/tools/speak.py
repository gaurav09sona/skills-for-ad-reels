#!/usr/bin/env python3
"""Speaks a script with Kokoro (local, free) and writes voice.wav and voice.json with the time of every word.

usage: speak.py <script.txt|script.json> --out <folder> [--voice bm_george] [--speed 1.1] [--pause 0.6]
  script.txt   one sentence per line; blank lines and lines starting with # are ignored
  script.json  {"lines": [{"id", "text", "shot"?, "speed"?, "pause"?}]}
--pause is the silence between lines in seconds; a line can set its own for a dramatic stop.
Set a pronunciation inside the text: Meet [Kokoro](/kˈOkəɹO/). Only lines that changed are spoken again.
Word times come from the voice model and can run a little ahead of the sound. Listen to the result.
exit codes: 0 ok, 1 bad input, 2 missing package (see voice-setup.mjs)
"""
import argparse
import hashlib
import json
import re
import sys
import wave
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from voice_env import fill_times, require  # noqa: E402

RATE = 24000
ENGINE = "kokoro 0.9.4"
QUIET = 120            # of 32767: below this counts as silence
HEAD, TAIL = 0.04, 0.12  # seconds of air kept around each line, so soft consonants are not clipped
MARK = re.compile(r"\[([^\]]+)\]\(/[^)]*/\)")


def read_script(path):
    raw = Path(path).read_text(encoding="utf-8-sig")
    if str(path).endswith(".json"):
        data = json.loads(raw)
        lines = data["lines"] if isinstance(data, dict) and isinstance(data.get("lines"), list) else None
        if lines is None:
            raise ValueError('the JSON script needs a "lines" list')
        lines = [{"id": f"l{i + 1}", **l} for i, l in enumerate(lines)]
    else:
        texts = [t.strip() for t in raw.splitlines()]
        lines = [{"id": f"l{i + 1}", "text": t} for i, t in enumerate(t for t in texts if t and not t.startswith("#"))]
    if not lines:
        raise ValueError("the script has no lines to speak")
    seen = set()
    for l in lines:
        if not re.fullmatch(r"[\w-]+", str(l["id"])):
            raise ValueError(f'line id "{l["id"]}" may only use letters, numbers, - and _')
        if l["id"] in seen:
            raise ValueError(f'line id "{l["id"]}" is used twice')
        seen.add(l["id"])
        if not re.search(r"\w", str(l.get("text") or "")):
            raise ValueError(f'line "{l["id"]}" has no words')
    return lines


def to_words(tokens, text):
    """Join the voice's tokens (You + 'd, well + - + known) back into the words a viewer reads."""
    words, part = [], []
    for k, (t, space, start, end) in enumerate(tokens):
        part.append((t, start, end))
        if not space and k < len(tokens) - 1:
            continue
        joined = "".join(p[0] for p in part)
        spoken = [p for p in part if re.search(r"\w", p[0])]
        timed = [p for p in spoken if p[1] is not None and p[2] is not None]
        if spoken:
            words.append({"text": joined, "start": timed[0][1] if timed else None, "end": timed[-1][2] if timed else None})
        elif words:
            words[-1]["text"] += joined
        part = []
    written = [w for w in text.split() if re.search(r"\w", w)]
    if len(written) == len(words):
        for w, t in zip(words, written):
            w["text"] = t
    return words


def trim(audio):
    first = next((i for i, s in enumerate(audio) if abs(s) > QUIET), None)
    if first is None:
        raise ValueError("the voice returned silence")
    last = next(i for i in range(len(audio) - 1, -1, -1) if abs(audio[i]) > QUIET)
    a = max(0, first - int(HEAD * RATE))
    return audio[a:last + 1 + int(TAIL * RATE)], a / RATE


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        a = array("h")
        a.frombytes(w.readframes(w.getnframes()))
        return a


def write_wav(path, audio):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(audio.tobytes())


def take(line, synth, folder, voice, speed):
    """One spoken line: (audio, words). Reuses the saved take when text, voice and speed are unchanged."""
    key = hashlib.sha256(json.dumps([ENGINE, line["text"], voice, speed, HEAD, TAIL, QUIET]).encode()).hexdigest()[:16]
    wav, meta = folder / f"{key}.wav", folder / f"{key}.json"
    if wav.exists() and meta.exists():
        return key, read_wav(wav), json.loads(meta.read_text(encoding="utf-8"))
    audio, tokens = synth(line["text"], voice, speed)
    audio, cut = trim(audio)
    length = len(audio) / RATE
    words = to_words(tokens, MARK.sub(r"\1", line["text"]))
    for w in words:
        if w["start"] is not None:
            w["start"] = min(max(0.0, w["start"] - cut), length)
            w["end"] = min(max(w["start"], w["end"] - cut), length)
    fill_times(words, 0.0, length)
    write_wav(wav, audio)
    meta.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    return key, audio, words


def build(lines, synth, out, voice="bm_george", speed=1.1, pause=0.6):
    out = Path(out)
    folder = out / "lines"
    folder.mkdir(parents=True, exist_ok=True)
    full, done, used, n = array("h"), [], set(), 0
    for i, l in enumerate(lines):
        key, audio, words = take(l, synth, folder, voice, float(l.get("speed", speed)))
        used.add(key)
        at = len(full) / RATE
        timed = []
        for w in words:
            timed.append({"id": n, "text": w["text"], "start": round(at + w["start"], 3), "end": round(at + w["end"], 3),
                          **({"guess": True} if w.get("guess") else {})})
            n += 1
        done.append({"id": l["id"], "text": MARK.sub(r"\1", l["text"]), "start": timed[0]["start"], "end": timed[-1]["end"],
                     **({"shot": l["shot"]} if l.get("shot") else {}), "words": timed})
        full.extend(audio)
        if i < len(lines) - 1:
            full.extend(array("h", [0]) * int(max(0.0, float(l.get("pause", pause)) - HEAD - TAIL) * RATE))
    for f in folder.iterdir():  # takes no line uses any more; only names this tool writes
        if re.fullmatch(r"[0-9a-f]{16}", f.stem) and f.stem not in used:
            f.unlink()
    write_wav(out / "voice.wav", full)
    result = {"audio": "voice.wav", "engine": ENGINE, "voice": voice, "speed": speed, "synthetic": True,
              "seconds": round(len(full) / RATE, 3), "lines": done}
    (out / "voice.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def kokoro_synth(voice):
    import warnings
    warnings.filterwarnings("ignore")  # the engine's own deprecation notes
    kokoro = require("kokoro", "tools/voice-setup.mjs")
    import numpy as np
    pipe = kokoro.KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")

    def synth(text, voice, speed):
        audio, tokens = array("h"), []
        for r in pipe(text, voice=voice, speed=speed):
            at = len(audio) / RATE
            for t in r.tokens or []:
                known = t.start_ts is not None and t.end_ts is not None
                tokens.append((t.text, bool(t.whitespace), at + t.start_ts if known else None, at + t.end_ts if known else None))
            audio.frombytes((np.clip(r.audio.numpy(), -1, 1) * 32767).astype("<i2").tobytes())
        return audio, tokens
    return synth


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice", default="bm_george")
    ap.add_argument("--speed", type=float, default=1.1)
    ap.add_argument("--pause", type=float, default=0.6)
    a = ap.parse_args()
    try:
        if not re.fullmatch(r"[ab][fm]_\w+", a.voice):
            raise ValueError(f'"{a.voice}" is not an English voice; Kokoro gives word times only for English (af_, am_, bf_, bm_)')
        if not 0.5 <= a.speed <= 2 or a.pause < 0:
            raise ValueError("--speed must be 0.5 to 2, and --pause cannot be negative")
        lines = read_script(a.script)
        v = build(lines, kokoro_synth(a.voice), a.out, a.voice, a.speed, a.pause)
    except (ValueError, KeyError, OSError) as e:
        sys.stderr.write(f"{e}\n")
        sys.exit(1)
    words = [w for l in v["lines"] for w in l["words"]]
    guessed = [w["text"] for w in words if w.get("guess")]
    print(f'{v["seconds"]} s, {len(words)} words, voice {v["voice"]} at {v["speed"]}: {Path(a.out) / "voice.wav"}')
    if guessed:
        print(f"times guessed for: {', '.join(guessed)}")
    print("Listen to it before timing pictures to it.")


if __name__ == "__main__":
    main()
