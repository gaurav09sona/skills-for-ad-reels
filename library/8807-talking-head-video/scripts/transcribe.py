#!/usr/bin/env python3
"""
Transcribe the talking-head audio to word-level timestamps with faster-whisper.

We don't trust whisper's TEXT (Chinese homophones/proper nouns get mangled) — we
trust its TIMING. The subtitle step overwrites text with the user's verbatim
narration; here we just need accurate segment/word times and the segment
boundaries (which double as the segment-map skeleton).

Setup (once):  python3 -m pip install faster-whisper
Audio prep:    ffmpeg -i source.mp4 -ar 16000 -ac 1 -c:a pcm_s16le audio16k.wav

Usage:
  transcribe.py audio16k.wav asr.json [model] [lang]
    model default = medium  (good zh timing; "small" faster, "large-v3" best)
    lang  default = zh
"""
import json, sys
from faster_whisper import WhisperModel

audio = sys.argv[1] if len(sys.argv) > 1 else "audio16k.wav"
out   = sys.argv[2] if len(sys.argv) > 2 else "asr.json"
model_name = sys.argv[3] if len(sys.argv) > 3 else "medium"
lang  = sys.argv[4] if len(sys.argv) > 4 else "zh"

model = WhisperModel(model_name, device="cpu", compute_type="int8")
segments, info = model.transcribe(
    audio, language=lang, word_timestamps=True,
    vad_filter=True, vad_parameters=dict(min_silence_duration_ms=300),
)
res = []
for seg in segments:
    words = [{"w": w.word, "s": round(w.start, 3), "e": round(w.end, 3)} for w in (seg.words or [])]
    res.append({"s": round(seg.start, 3), "e": round(seg.end, 3), "text": seg.text, "words": words})
    print(f"[{seg.start:7.2f} -> {seg.end:7.2f}] {seg.text}")
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print(f"\nWROTE {out}  ({len(res)} segments)")
