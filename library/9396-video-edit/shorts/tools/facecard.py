#!/usr/bin/env python3
"""Face track for the medium-shot face card (kit.faceCard).

usage: python3 facecard.py VIDEO OUT.json [--from A] [--to B] [--fps 6] [--sigma 0.7] [--offset S]

Samples VIDEO between A and B seconds at FPS, finds the largest face in each frame with Apple Vision (faces.swift,
macOS), fills frames without a face from their neighbours, smooths the centre with a Gaussian (sigma seconds) and writes
  {"fps": 6, "t0": A + 1/(2·fps), "cx": [...], "cy": [...], "w": [...]}   in source pixels.
--offset S: VIDEO time = source time + S (a raw camera file aligned with camalign.py); t0 stays in source time.
A smoothed track keeps the face centred without jitter; a fixed crop left the speaker "stuck to one side".
"""
import argparse, json, os, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('out')
    ap.add_argument('--from', dest='a', type=float, default=0.0); ap.add_argument('--to', dest='b', type=float, default=None)
    ap.add_argument('--fps', type=float, default=6.0); ap.add_argument('--sigma', type=float, default=0.7)
    ap.add_argument('--offset', type=float, default=0.0)
    o = ap.parse_args()
    W, H = (int(v) for v in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                             '-of', 'csv=p=0', o.video], capture_output=True, text=True, check=True).stdout.strip().split(','))
    with tempfile.TemporaryDirectory() as d:
        args = ['ffmpeg', '-v', 'error', '-ss', f'{o.a + o.offset:.3f}', '-i', o.video]
        if o.b is not None: args += ['-t', f'{o.b - o.a:.3f}']
        subprocess.run(args + ['-vf', f'fps={o.fps},scale=640:-2', '-q:v', '4', os.path.join(d, '%06d.jpg')], check=True)
        lines = subprocess.run(['swift', os.path.join(HERE, 'faces.swift'), d], capture_output=True, text=True, check=True).stdout.split('\n')
    rows = [l.split() for l in lines if l.strip()]
    v = np.array([[float(x) for x in r[1:]] if r[1] != 'none' else [np.nan] * 4 for r in rows])
    miss = np.isnan(v[:, 0])
    if miss.all(): raise SystemExit('no face found')
    idx = np.arange(len(v))
    for k in range(4): v[miss, k] = np.interp(idx[miss], idx[~miss], v[~miss, k])
    s = o.sigma * o.fps; ker = np.arange(-int(3 * s), int(3 * s) + 1); g = np.exp(-ker ** 2 / (2 * s * s)); g /= g.sum()
    sm = lambda x: np.convolve(np.pad(x, len(ker) // 2, mode='edge'), g, 'valid')
    out = dict(fps=o.fps, t0=round(o.a + 0.5 / o.fps, 4), cx=[round(float(x), 1) for x in sm(v[:, 0] * W)],
               cy=[round(float(x), 1) for x in sm(v[:, 1] * H)], w=[round(float(x), 1) for x in sm(v[:, 2] * W)])
    json.dump(out, open(o.out, 'w'))
    print(f'{len(v)} frames, {int(miss.sum())} without a face · cx {min(out["cx"]):.0f}–{max(out["cx"]):.0f} px · face width ≈ {np.median(out["w"]):.0f} px')


if __name__ == '__main__':
    main()
