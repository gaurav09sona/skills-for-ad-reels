# /// script
# requires-python = ">=3.10"
# dependencies = ["faster-whisper>=1.0"]
# ///
"""Word-level transcription for captions.

    uv run transcribe.py voice.wav -o words.json
    uv run transcribe.py final.mp4 -o words.json --model small --lang en
    uv run transcribe.py vo.wav -o words.json --script script.txt   # fix spellings from a known script
    uv run transcribe.py vo.wav -o words.json --lang hi --script script.txt   # Hindi

Hindi and other non-English speech: Whisper gets the timings right but often misspells words.
Pass --script with the exact text (in the writing system you want on screen, e.g. Devanagari) and
every word comes back spelled right. Without a script the default model is `medium` instead of `small`.

Writes {"language", "duration", "words": [{"text", "start", "end", "prob"}], "segments": [...]}.
Runs locally (faster-whisper / CTranslate2). The first run downloads the model.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys


def load_audio(path, sr=16000):
    """Decode any audio/video to 16 kHz mono float32 with ffmpeg (avoids PyAV version breakage)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def align_to_script(words, script_text):
    """Keep whisper's timings but take the spelling of the known script.

    Matching is done on normalized tokens; spans whisper got wrong are replaced
    word-for-word when the lengths agree, or re-timed evenly across the span.
    """
    norm = lambda s: re.sub(r"[^\w']", "", s.lower())
    script = script_text.split()
    a = [norm(w["text"]) for w in words]
    b = [norm(w) for w in script]
    out, heard = [], 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op == "replace":
            heard += min(i2 - i1, j2 - j1)
        if op == "equal":
            heard += i2 - i1
            for k in range(i2 - i1):
                out.append({**words[i1 + k], "text": script[j1 + k]})
        elif op in ("replace", "insert") and j2 > j1:
            span = words[i1:i2] or ([out[-1]] if out else [])
            if not span:
                continue
            t0, t1 = span[0]["start"], span[-1]["end"]
            if op == "insert":  # words the recognizer missed: squeeze into a short gap
                t0 = t1 = span[-1]["end"]
                t1 = t0 + 0.15 * (j2 - j1)
            step = (t1 - t0) / (j2 - j1)
            for k in range(j2 - j1):
                out.append({"text": script[j1 + k], "start": round(t0 + k * step, 3),
                            "end": round(t0 + (k + 1) * step, 3), "prob": 0.5})
        # "delete": whisper heard words not in the script (fillers) -> drop them
    if script and heard / len(script) < 0.7:
        print(f"warning: only {heard} of {len(script)} script words line up with the audio; "
              "is this the right script for this recording? Unheard words were squeezed in at the end.",
              file=sys.stderr)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="audio or video file")
    ap.add_argument("-o", "--out", default="words.json")
    ap.add_argument("--model", default=None, help="tiny | base | small | medium | large-v3 (default small; medium for non-English without --script)")
    ap.add_argument("--lang", default=None, help="language code, e.g. en, hi; auto-detect when omitted")
    ap.add_argument("--prompt", default=None, help="vocabulary hint: brand and product names")
    ap.add_argument("--script", default=None, help="text file of the exact script; corrects spellings")
    ap.add_argument("--device", default="auto", help="auto | cpu | cuda")
    a = ap.parse_args()

    english = a.lang is None or a.lang.lower().startswith("en")
    if a.model is None:
        a.model = "small" if english or a.script else "medium"
    if not english and not a.script:
        print(f"note: {a.lang} without --script; Whisper's spelling is unreliable outside English, "
              "so check the words or pass --script with the exact text", file=sys.stderr)

    from faster_whisper import WhisperModel

    compute = "int8" if a.device in ("auto", "cpu") else "float16"
    model = WhisperModel(a.model, device=a.device, compute_type=compute)
    segments, info = model.transcribe(
        load_audio(a.input), language=a.lang, word_timestamps=True, vad_filter=True,
        initial_prompt=a.prompt, condition_on_previous_text=False,
    )
    words, segs = [], []
    for s in segments:
        segs.append({"text": s.text.strip(), "start": round(s.start, 3), "end": round(s.end, 3)})
        for w in s.words or []:
            t = w.word.strip()
            if t:
                words.append({"text": t, "start": round(w.start, 3), "end": round(w.end, 3),
                              "prob": round(w.probability, 3)})
    if a.script:
        words = align_to_script(words, open(a.script, encoding="utf-8").read())

    doc = {"language": info.language, "duration": round(info.duration, 3), "words": words, "segments": segs}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    low = sum(1 for w in words if w.get("prob", 1) < 0.5)
    print(f"{a.out}: {len(words)} words, {info.language}, {info.duration:.1f}s"
          + (f", {low} low-confidence words - check names" if low else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
