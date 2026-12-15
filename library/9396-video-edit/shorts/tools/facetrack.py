#!/usr/bin/env python3
"""Find where the creator's face circle sits in an edited (graphics) video, frame by frame.

usage: python3 facetrack.py REEL --project . --edit media/clips/final4k.mp4 --clean media/clips/prog.mp4 \
         --runs runs.json [--fps 10] [--slot 1560,600,300]

In a finished edit the face circle is not always where the recording put it: on a full-screen board it may glide to a
"slot" and grow (lerp between the recorded bubble and the slot). A reel that shows the finished edit as a panel and the
face separately must cover the panel's copy of the face, wherever it is. For each sampled frame this compares candidate
circles on the line recorded bubble → slot in the EDIT with the recorded bubble in the CLEAN video (same frame, same
face) and keeps the ones that match.

runs.json: [[t0, t1, [cx, cy, r]], …] the recorded bubble per source time range, in 1920×1080 program pixels.
Writes REEL/media/facetrack.json {fps, frames: {source_frame: [[cx, cy, r], …]}} in 3840×2160 pixels.
"""
import argparse
import json
import os
import subprocess

import numpy as np

W, H = 480, 270            # analysis size (1920 / 4)


def frames(src, t0, t1, fps):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-i', src, '-vf',
                        f'fps={fps},scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W).astype(np.float32)


def patch(img, cx, cy, r, n=40):
    """inner square of the circle (0.68 r half-side), resampled to n×n, normalised"""
    k = 0.68 * r
    xs = np.clip(np.linspace(cx - k, cx + k, n).astype(int), 0, W - 1)
    ys = np.clip(np.linspace(cy - k, cy + k, n).astype(int), 0, H - 1)
    p = img[np.ix_(ys, xs)]
    return (p - p.mean()) / (p.std() + 1e-6)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reel')
    ap.add_argument('--project', default='.')
    ap.add_argument('--edit', required=True)
    ap.add_argument('--clean', required=True)
    ap.add_argument('--runs', required=True)
    ap.add_argument('--fps', type=float, default=10)
    ap.add_argument('--slot', default='1560,600,300')
    ap.add_argument('--thr', type=float, default=0.55, help='minimum correlation for a visible copy')
    ap.add_argument('--ranges', default=None, help='source ranges "a-b,a-b" to scan instead of the reel\'s segments (b-roll reels)')
    a = ap.parse_args()
    P = os.path.abspath(a.project)
    D = os.path.join(P, a.reel)
    tl = json.load(open(os.path.join(D, 'timeline.json')))
    runs = json.load(open(os.path.join(P, a.runs)))
    slot = np.array([float(v) for v in a.slot.split(',')]) / 4
    edit, clean = os.path.join(P, a.edit), os.path.join(P, a.clean)
    out = {}
    spans = [(s['a'], s['b']) for s in tl['segs']] if not a.ranges else [tuple(map(float, r.split('-'))) for r in a.ranges.split(',')]
    for sa, sb in spans:
        t0, t1 = sa - 0.3, sb + 0.3
        E, C = frames(edit, t0, t1, a.fps), frames(clean, t0, t1, a.fps)
        n = min(len(E), len(C))
        for k in range(n):
            t = t0 + k / a.fps
            run = next((r for r in runs if r[0] <= t < r[1]), runs[-1])
            b = np.array(run[2], float) / 4
            ref = patch(C[k], *b)
            found = []
            best = (-1, None)
            for m in np.linspace(0, 1, 21):
                c = b + (slot - b) * m
                cor = float(np.mean(patch(E[k], *c) * ref))
                if m == 0 and cor > a.thr:
                    found.append(c)               # the recorded copy is visible
                if m > 0 and cor > best[0]:
                    best = (cor, c)
            if best[0] > a.thr and (not found or np.linalg.norm(best[1][:2] - found[0][:2]) > 20):
                found.append(best[1])
            out[str(int(round(t * 30)))] = [[round(v * 8, 1) for v in c] for c in found]   # 480 px → 3840 px
    json.dump({'fps': 30, 'step': round(30 / a.fps), 'frames': out}, open(os.path.join(D, 'media', 'facetrack.json'), 'w'))
    seen = sum(1 for v in out.values() if v)
    print(f'{a.reel}: {len(out)} samples, face visible in {seen}, two copies in {sum(1 for v in out.values() if len(v) > 1)}')


if __name__ == '__main__':
    main()
