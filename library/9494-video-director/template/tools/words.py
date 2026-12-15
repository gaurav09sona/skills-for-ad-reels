"""Word-level timestamps for the voiceover -> assets/words.json (the clock every cut is timed to).
usage: python tools/words.py [assets/vo.mp3] [--model small]"""
import sys, json, argparse
from faster_whisper import WhisperModel
ap = argparse.ArgumentParser()
ap.add_argument("audio", nargs="?", default="assets/vo.mp3"); ap.add_argument("--model", default="small")
ap.add_argument("--out", default="assets/words.json")
a = ap.parse_args()
m = WhisperModel(a.model, device="cpu", compute_type="int8")
segs, info = m.transcribe(a.audio, word_timestamps=True)
words = []
for s in segs:
    for w in s.words:
        words.append({"i": len(words), "w": w.word.strip(), "t0": round(w.start, 3), "t1": round(w.end, 3)})
json.dump({"duration": round(info.duration, 3), "words": words}, open(a.out, "w", encoding="utf-8"), indent=1)
for w in words: print(f'{w["i"]:3d} {w["t0"]:7.2f} {w["t1"]:7.2f}  {w["w"]}')
print("duration", info.duration)
