"""Median pitch (F0, in Hz) and duration of voice files: the lower the F0, the deeper the voice. Local computation (ffmpeg, numpy).

Benchmarks measured on 09/10/2026: OpenAI "ash" 115 Hz, ElevenLabs "Brian" 107 Hz, MiniMax deep voice 104 Hz (male voices, tests in French).
Usage: python -I hauteur_voix.py take1.mp3 [take2.mp3 ...]
"""
import os, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
SR = 16000
for f in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, "<i2").astype(float) / 32768
    win, hop = 640, 160; f0s = []
    for i in range(0, len(x) - win, hop):
        w = x[i:i + win] * np.hanning(win)
        if np.sqrt(np.mean(w ** 2)) < 0.02: continue
        ac = np.correlate(w, w, "full")[win - 1:]
        lo, hi = SR // 300, SR // 60
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.35 * ac[0]: f0s.append(SR / k)
    print(f"{os.path.basename(f):45s} duration {len(x) / SR:5.2f} s   median F0 {np.median(f0s) if f0s else float('nan'):5.0f} Hz")
