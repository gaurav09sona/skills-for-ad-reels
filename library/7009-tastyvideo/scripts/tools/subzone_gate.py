#!/usr/bin/env python3
"""Subtitle safe-zone gate: scan the version WITHOUT subtitles and report every time graphics enter
the subtitle band (where captions will sit).

    python3 subzone_gate.py <no-subs.mp4> [--band 920] [--fps 10] [--thresh 150]

Counts dark pixels (gray < 95) in the band, so it only suits clean light backgrounds (whiteboard,
paper, light keynote). On textured or dark backgrounds it gives false alarms: invert with --dark
(counts bright pixels > 160) or rely on qa.py's text-box checks. Calibrate --thresh on one known
good and one known bad frame first. The default (150 px in the band scaled to 960 wide) is an example.
"""
import argparse, subprocess, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('video')
ap.add_argument('--band', type=int, default=920, help='top y of the subtitle band, on a 1080-high frame')
ap.add_argument('--fps', type=float, default=10); ap.add_argument('--thresh', type=int, default=150)
ap.add_argument('--dark', action='store_true', help='dark background: count bright pixels instead')
a = ap.parse_args()
h = 1080 - a.band; W, H = 960, h // 2
cmd = ['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'fps={a.fps},scale=1920:1080,crop=1920:{h}:0:{a.band},scale={W}:{H}',
       '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
raw = subprocess.run(cmd, capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
bad = []
for i, f in enumerate(fr):
    n = int((f > 160).sum()) if a.dark else int((f < 95).sum())
    if n > a.thresh: bad.append((i / a.fps, n))
runs = []
for t, n in bad:
    if runs and t - runs[-1][1] <= 1.5 / a.fps: runs[-1][1] = t; runs[-1][2] = max(runs[-1][2], n)
    else: runs.append([t, t, n])
print(f'{len(fr)} frames, {len(bad)} hit the subtitle band')
for t0, t1, n in runs: print(f'  {t0:7.2f}-{t1:7.2f}s  up to {n} pixels')
raise SystemExit(1 if bad else 0)
