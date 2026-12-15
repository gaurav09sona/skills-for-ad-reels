"""Estimate the dance tempo (BPM) and beat phase from a green-screen dance video.

usage: detect_tempo.py DANCE.mp4 OUT_tempo.json [--min 100 --max 150]
Motion energy of the character (green pixels masked) is comb-filtered against candidate
beat grids; the best grid gives the BPM and the offset of the first beat. Feed the result to
compose_song.py so the music sits on a steady grid that matches how the character moves.
"""
import argparse, json
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--min", type=float, default=100); ap.add_argument("--max", type=float, default=150)
a = ap.parse_args()

cap = cv2.VideoCapture(a.video); fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
prev, m = None, []
while True:
    ok, f = cap.read()
    if not ok:
        break
    s = cv2.resize(f, (180, 320)); g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
    mask = ~((hsv[..., 0] > 35) & (hsv[..., 0] < 85) & (hsv[..., 1] > 90))
    m.append(0.0 if prev is None else float(np.abs(g - prev)[mask].mean()))
    prev = g
m = np.array(m); x = m - np.convolve(m, np.ones(int(fps)) / int(fps), "same")
best = None
for bpm in np.arange(a.min, a.max, 0.25):
    beat = 60 / bpm
    for ph in np.arange(0, beat, 1 / fps / 2):
        idx = ((ph + np.arange(0, len(m) / fps, beat)) * fps).astype(int); idx = idx[idx < len(x)]
        sc = x[idx].mean()
        if best is None or sc > best[0]:
            best = (sc, bpm, ph)
res = {"bpm": float(best[1]), "phase": float(best[2]), "dur": len(m) / fps}
json.dump(res, open(a.out, "w"))
print(f"tempo {res['bpm']:.2f} BPM, first beat {res['phase']:.3f}s, duration {res['dur']:.2f}s")
