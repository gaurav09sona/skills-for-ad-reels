#!/usr/bin/env python3
"""Find and follow the round camera bubble of a screen recording, frame by frame.

Many tutorial videos show the creator in a circle cam in a corner. A reel shows that circle WHOLE (never a crop inside
it: the circle already is a medium shot). The circle can move (an intro bounce, a jump to the other corner), and a
fixed crop then shows the website behind it. This tool fits the circle on every frame (strongest circular edge) and
writes face frames cropped to it, so the face stays centred and the same size even while the source bubble moves.

usage:
  python3 bubtrack.py fit CLIP_OR_VIDEO --at 12.0 [--off CLIP_START] [--guess cx,cy,r]       (4K pixels)
  python3 bubtrack.py track REEL/media/face --project . --from 0.3 --to 1.2 --size 540 --guess 3496,1742,468
        [--hold-before 0.0]   frames before --from reuse the first tracked frame (hide them under an entrance)
Frames are named by source frame number, like prep.py layers, so they replace the fixed-crop frames in that range.
"""
import argparse
import json
import os
import subprocess

import numpy as np

FPS = 30
TH = np.linspace(0, 2 * np.pi, 240, endpoint=False)


def clip_for(project, t):
    cfg = json.load(open(os.path.join(project, 'shorts.json')))
    cj = os.path.join(project, cfg['clips'])
    for c in json.load(open(cj)):
        if c['a'] <= t <= c['b']:
            return os.path.join(os.path.dirname(cj), c['file']), c['a']
    raise SystemExit(f'no clip covers {t:.2f} s')


def frames(src, ss, n, w=1920, h=1080, gray=True):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.4f}', '-i', src, '-frames:v', str(n), '-vf', f'scale={w}:{h}',
                        '-f', 'rawvideo', '-pix_fmt', 'gray' if gray else 'rgb24', '-'], capture_output=True)
    ch = 1 if gray else 3
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, ch)[..., 0 if gray else slice(None)].astype(np.float32)


def fit(mag, guess, span=(24, 24, 14), step=2):
    gx, gy, gr = guess
    best = None
    for cx in range(gx - span[0], gx + span[0] + 1, step):
        for cy in range(gy - span[1], gy + span[1] + 1, step):
            for rr in range(gr - span[2], gr + span[2] + 1, step):
                xs = (cx + rr * np.cos(TH)).astype(int); ys = (cy + rr * np.sin(TH)).astype(int)
                ok = (xs >= 0) & (xs < mag.shape[1]) & (ys >= 0) & (ys < mag.shape[0])
                if ok.sum() < 80:
                    continue
                s = mag[ys[ok], xs[ok]].mean()
                if best is None or s > best[0]:
                    best = (s, cx, cy, rr)
    return best


def edges(g):
    gy, gx = np.gradient(g)
    return np.hypot(gx, gy)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['fit', 'track'])
    ap.add_argument('target')
    ap.add_argument('--project', default='.')
    ap.add_argument('--at', type=float)
    ap.add_argument('--off', type=float, default=0.0)
    ap.add_argument('--from', dest='t0', type=float)
    ap.add_argument('--to', dest='t1', type=float)
    ap.add_argument('--size', type=int, default=540)
    ap.add_argument('--guess', default='3344,1688,436')
    ap.add_argument('--hold-before', type=float, default=None)
    a = ap.parse_args()
    gx, gy, gr = (int(v) // 2 for v in a.guess.split(','))   # work at 1920×1080

    if a.mode == 'fit':
        g = frames(a.target, a.at - a.off, 1)[0]
        s, cx, cy, r = fit(edges(g), (gx, gy, gr), span=(90, 70, 40), step=3)
        print(f'centre ({cx * 2}, {cy * 2}) r {r * 2} (4K)  edge score {s:.1f}')
        return

    src, off = clip_for(os.path.abspath(a.project), a.t0)
    n0, n1 = int(round(a.t0 * FPS)), int(round(a.t1 * FPS))
    G = frames(src, n0 / FPS - off, n1 - n0)
    C = frames(src, n0 / FPS - off, n1 - n0, 3840, 2160, gray=False)
    track, cur = [], (gx, gy, gr)
    for k, g in enumerate(G):
        s, cx, cy, r = fit(edges(g), cur)
        cur = (cx, cy, r); track.append((cx * 2, cy * 2, r * 2))
    T = np.array(track, np.float32)
    for i in range(1, len(T) - 1):                 # light smoothing against single-frame jitter
        T[i] = 0.25 * T[i - 1] + 0.5 * T[i] + 0.25 * T[i + 1]
    os.makedirs(a.target, exist_ok=True)
    from PIL import Image
    first = None
    masks = {}
    mp = os.path.join(a.target, 'mask.json')
    if os.path.exists(mp):
        masks = {int(k): v for k, v in json.load(open(mp)).items()}
    for k, (cx, cy, r) in enumerate(T):
        x0, y0, R = int(round(cx - r)), int(round(cy - r)), int(round(2 * r))
        # A bubble that is still sliding in can reach past the frame edge. Never zoom into the face to hide that:
        # keep the face scale, and record how much of the circle really exists (mask.json, radius fraction).
        # The scene opens its face circle to that radius (an iris that grows as the bubble arrives).
        masks[n0 + k] = round(float(max(0.0, min(r, 3840 - cx, 2160 - cy, cx, cy)) / r), 4)
        P = 400
        fr = np.pad(C[k].astype(np.uint8), ((P, P), (P, P), (0, 0)), mode='constant')
        im = Image.fromarray(fr).crop((x0 + P, y0 + P, x0 + P + R, y0 + P + R)).resize((a.size, a.size), Image.LANCZOS)
        im.save(os.path.join(a.target, f'{n0 + k:06d}.jpg'), quality=94)
        first = first or im
        print(f'frame {n0 + k}: centre ({cx:.0f}, {cy:.0f}) r {r:.0f}')
    if a.hold_before is not None:
        for n in range(int(round(a.hold_before * FPS)), n0):
            first.save(os.path.join(a.target, f'{n:06d}.jpg'), quality=94)
            masks[n] = masks.get(n0, 1.0)
    json.dump({str(k): v for k, v in sorted(masks.items())}, open(mp, 'w'))


if __name__ == '__main__':
    main()
