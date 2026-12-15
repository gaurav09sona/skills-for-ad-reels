"""Chunked word-level ASR.

Long-form whisper decoding collapsed a 15 s stretch of this voiceover into two
words. Transcribing fixed windows with overlap forces full coverage: each window
is decoded independently and only words whose midpoint lands in the window's
core region are kept, so overlap never duplicates a word.
"""
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

AUDIO = sys.argv[1]
OUT = Path(sys.argv[2])
MODEL = sys.argv[3] if len(sys.argv) > 3 else "large-v3"
LANG = sys.argv[4] if len(sys.argv) > 4 else "hi"

WINDOW = 12.0
OVERLAP = 2.0

raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", AUDIO, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
    capture_output=True,
).stdout
audio = np.frombuffer(raw, dtype="<f4").copy()
sr = 16000
duration = len(audio) / sr
print(f"duration {duration:.3f}s")

model = WhisperModel(MODEL, device="cpu", compute_type="int8")

words = []
start = 0.0
while start < duration:
    end = min(start + WINDOW + OVERLAP, duration)
    core_lo = start if start == 0.0 else start + OVERLAP / 2
    core_hi = duration if end >= duration else start + WINDOW + OVERLAP / 2
    chunk = audio[int(start * sr):int(end * sr)]
    segments, _ = model.transcribe(
        chunk,
        language=LANG,
        word_timestamps=True,
        beam_size=5,
        vad_filter=False,
        condition_on_previous_text=False,
    )
    kept = 0
    for seg in segments:
        for w in seg.words or []:
            abs_start = start + w.start
            abs_end = start + w.end
            mid = (abs_start + abs_end) / 2
            if not (core_lo <= mid < core_hi):
                continue
            words.append(
                {
                    "word": w.word.strip(),
                    "start": round(abs_start, 3),
                    "end": round(abs_end, 3),
                    "prob": round(w.probability, 3),
                    "window": round(start, 1),
                }
            )
            kept += 1
    print(f"window {start:5.1f}-{end:5.1f}  kept {kept:3d}  total {len(words)}", flush=True)
    start += WINDOW

words.sort(key=lambda w: w["start"])
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(
    json.dumps({"duration": duration, "words": words}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(f"WROTE {OUT} words={len(words)}")
for w in words:
    print(f"{w['start']:6.2f}-{w['end']:6.2f} p={w['prob']:.2f} {w['word']}")
