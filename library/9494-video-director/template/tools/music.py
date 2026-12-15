"""Placeholder music bed -> assets/music.wav: a slow warm pad that swells and resolves.
It only exists so a draft is not dry. Replace assets/music.wav (or .mp3) with a real track for a final.
usage: python tools/music.py [seconds]"""
import sys, wave, numpy as np
SR = 48000; dur = float(sys.argv[1]) if len(sys.argv) > 1 else 12.0
n = int(SR * dur); t = np.arange(n) / SR
notes = [73.42, 110.0, 174.61, 261.63, 329.63]           # D2 A2 F3 C4 E4 (Dm9, open and unresolved)
x = np.zeros(n)
for i, f in enumerate(notes):
    for det in (-0.35, 0.0, 0.4):                         # three slightly detuned voices per note
        ff = f * (1 + det / 100)
        v = sum(np.sin(2 * np.pi * ff * h * t + i + h) / h ** 1.7 for h in (1, 2, 3, 4))
        x += v * (0.55 + 0.45 * np.sin(2 * np.pi * (0.07 + 0.013 * i) * t + i * 1.7)) / (1 + i * 0.35)
k = np.exp(-2 * np.pi * 900 / SR); y = np.zeros(n); a = 0.0   # one-pole low-pass keeps it under the voice
for i in range(n): a = (1 - k) * x[i] + k * a; y[i] = a
swell = np.clip(t / 1.5, 0, 1) * (0.6 + 0.4 * np.clip(t / (dur * 0.75), 0, 1)) * np.clip((dur - t) / 1.2, 0, 1)
y = y * swell; y = y / np.max(np.abs(y)) * 0.7
st = np.stack([y, np.roll(y, 211)], axis=1)
with wave.open("assets/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("wrote assets/music.wav", dur, "s")
