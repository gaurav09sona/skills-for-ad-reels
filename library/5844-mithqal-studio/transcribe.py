#!/usr/bin/env python3
"""Mithqal Studio — phrases with times from the prepared voice.
usage: transcribe.py work/voice.wav work/phrases.json [--text words.txt] [--model DIR]
 - splits the speech at its pauses into caption-sized phrases (0.6–4.5 s), transcribes each with Whisper turbo (sherpa-onnx)
 - --text: the user pasted the words → no ASR; the words are spread over the speech by length and snapped to the pauses
writes [{"start": s, "end": e, "text": "...", "en": ""}, ...] (times in voice.wav, lead included).
ALWAYS read the result and fix the Arabic before using it (spelling, tashkeel on verses, the speaker's exact words)."""
import sys, os, re, json, argparse, subprocess
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("wav"); ap.add_argument("out")
ap.add_argument("--text"); ap.add_argument("--model", default=os.environ.get("MS_ASR", ""))
ap.add_argument("--max", type=float, default=4.5)
a = ap.parse_args()

o = subprocess.run(["ffmpeg", "-i", a.wav, "-af", "silencedetect=n=-38dB:d=0.08", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", o)]; en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", o)]
x, sr = sf.read(a.wav, dtype="float32")
if x.ndim == 2: x = x.mean(1)
dur = len(x) / sr
en += [dur] * (len(st) - len(en))
speech, prev = [], 0.0
for s, e in zip(st, en):
    if s - prev > .05: speech.append([prev, s])
    prev = e
if dur - prev > .05: speech.append([prev, dur])
# phrases: merge speech runs across short gaps; break at gaps ≥ .22 s when the phrase is long enough, never exceed --max
phr = []
for s, e in speech:
    if phr and (s - phr[-1][1] < .22 or phr[-1][1] - phr[-1][0] < .6) and e - phr[-1][0] <= a.max: phr[-1][1] = e
    else: phr.append([s, e])
# a run longer than --max: split evenly (ASR will still read it; the user can re-split)
out = []
for s, e in phr:
    n = max(1, int(np.ceil((e - s) / a.max)))
    for k in range(n): out.append([s + (e - s) * k / n, s + (e - s) * (k + 1) / n])

if a.text:
    words = open(a.text, encoding="utf-8").read().split()
    L = np.array([len(re.sub(r"[ً-ْٰ]", "", w)) + 1 for w in words], float); cum = np.cumsum(L) / L.sum()
    tot = sum(e - s for s, e in out); acc, res, wi = 0.0, [], 0
    for s, e in out:
        acc += (e - s); frac = acc / tot
        j = wi
        while j < len(words) and cum[j] <= frac + 1e-9: j += 1
        if j == wi and j < len(words): j += 1
        res.append({"start": round(s, 3), "end": round(e, 3), "text": " ".join(words[wi:j]), "en": ""}); wi = j
    if wi < len(words): res[-1]["text"] += " " + " ".join(words[wi:])
    res = [r for r in res if r["text"].strip()]
else:
    os.environ.setdefault("SANDBOX_SHERPA_ONNX_WHISPER_FILES", "0")
    import sherpa_onnx
    M = a.model.rstrip("/") + "/"
    pre = "turbo" if os.path.exists(M + "turbo-tokens.txt") else "small"
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M + f"{pre}-encoder.int8.onnx", decoder=M + f"{pre}-decoder.int8.onnx",
                                                    tokens=M + f"{pre}-tokens.txt", language="ar", task="transcribe", num_threads=2)
    res = []
    for s, e in out:
        seg = x[int(max(0, s - .1) * sr):int(min(dur, e + .2) * sr)]
        if sr != 16000:
            idx = np.linspace(0, len(seg) - 1, int(len(seg) * 16000 / sr)); seg = np.interp(idx, np.arange(len(seg)), seg).astype(np.float32)
        stream = rec.create_stream()
        try:
            if stream.has_option("max_tokens_per_second"): stream.set_option("max_tokens_per_second", "16")
        except Exception: pass
        stream.accept_waveform(16000, seg); rec.decode_stream(stream)
        res.append({"start": round(s, 3), "end": round(e, 3), "text": stream.result.text.strip(), "en": ""})
json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in res: print(f'{r["start"]:6.2f}–{r["end"]:6.2f}  {r["text"]}')
