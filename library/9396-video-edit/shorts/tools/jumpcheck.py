#!/usr/bin/env python3
"""Find visible jumps of the face circle in a rendered reel (cuts the viewer would see).
usage: jumpcheck.py OUT.mp4 [--thr 6] [--ratio 3]
A cut shows as a one-frame spike in the face area's frame-to-frame change (natural motion is spread over frames).
Frames under the full-screen sweep (the slab covers columns of the face's inner square) are skipped."""
import subprocess, argparse
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('mp4'); ap.add_argument('--thr', type=float, default=6); ap.add_argument('--ratio', type=float, default=3)
a = ap.parse_args()
W, H = 270, 480; s = W / 1080
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', a.mp4, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
D, SW = [], []
prev = None
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    gr = np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32)
    iq = gr[int(1030 * s):int(1380 * s), int(365 * s):int(715 * s)]
    SW.append(int(((iq.std(axis=0) < 2.5) & (iq.mean(axis=0) < 24)).sum() >= 8))
    g = gr[int(944 * s):int(1464 * s), int(290 * s):int(790 * s)]
    D.append(float(np.abs(g - prev).mean()) if prev is not None else 0.0)
    prev = g
n = len(D); hits = []
SW = [int(any(SW[max(0, i - 2):i + 3])) for i in range(len(SW))]   # the slab's first/last frames barely touch the face
for i in range(1, n):
    if SW[i] or SW[i - 1]: continue
    nb = [D[k] for k in range(max(1, i - 4), min(n, i + 5)) if k != i and not SW[k]]
    base = float(np.median(nb)) if nb else 0
    if D[i] > a.thr and D[i] > a.ratio * max(base, 1.0): hits.append((i / 30, D[i], base))
for t, d, b in hits: print(f'{t:7.2f} s  Δ {d:5.1f}  (around {b:4.1f})')
print(f'{len(hits)} visible jumps in {n} frames')
