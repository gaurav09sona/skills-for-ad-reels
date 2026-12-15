#!/usr/bin/env python3
"""Find each reel piece in the raw camera recordings (when the long video only shows a camera bubble).

usage: python3 camalign.py REEL --final src/long.wav --raw ~/Desktop/rec/*.mov [--min 0.5]

For every segment of REEL/spec.json, the voice envelope (100 Hz onset curve) of the final video is cross-correlated with
each raw file's audio. Writes REEL/camalign.json {seg: {file, offset, score}}: raw time = source time + offset.
A score under --min means the piece is not in any raw file (use the recording's bubble there). One 2.5-minute raw take
matched frame-exact this way (scores 0.56–0.89); check the result on a frame pair before building on it.
A piece that is only partly in a raw file scores low as a whole: split it (e.g. into 2–3 s windows) and align the parts.
"""
import argparse, json, os, subprocess
import numpy as np

SR, HOP = 8000, 80


def pcm(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, '<i2').astype(np.float32)


def env(x):
    n = len(x) // HOP; x = x[:n * HOP].reshape(n, HOP)
    e = np.log(np.sqrt((x ** 2).mean(1)) + 1); e = np.diff(e, prepend=e[0]); return np.maximum(e, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('reel'); ap.add_argument('--final', required=True); ap.add_argument('--raw', nargs='+', required=True)
    ap.add_argument('--min', type=float, default=0.5)
    o = ap.parse_args()
    spec = json.load(open(os.path.join(o.reel, 'spec.json')))
    F = env(pcm(o.final))
    raws = {p: env(pcm(p)) for p in o.raw}
    out = {}
    for g in spec['segs']:
        q = F[int(g['a'] * 100):int(g['b'] * 100)]; q = (q - q.mean()) / (q.std() + 1e-9); L = len(q)
        best = (0.0, None, 0.0)
        for p, R in raws.items():
            if len(R) < L: continue
            N = 1 << (len(R) + L - 1).bit_length()
            c = np.fft.irfft(np.fft.rfft(R, N) * np.conj(np.fft.rfft(q, N)), N)[:len(R) - L + 1]
            cs, cs2 = np.cumsum(np.r_[0, R]), np.cumsum(np.r_[0, R ** 2])
            m = (cs[L:] - cs[:-L]) / L; v = (cs2[L:] - cs2[:-L]) / L - m ** 2
            sc = c / (np.sqrt(np.maximum(v, 1e-9)) * L); k = int(np.argmax(sc))
            if sc[k] > best[0]: best = (float(sc[k]), p, k / 100 - g['a'])
        ok = best[0] >= o.min
        out[g['id']] = dict(file=best[1] if ok else None, offset=round(best[2], 2) if ok else None, score=round(best[0], 3))
        print(f"{g['id']:>6}: {'→ ' + os.path.basename(best[1]) + f' {best[2]:+.2f} s' if ok else 'not in the raw files'}  (score {best[0]:.2f})")
    json.dump(out, open(os.path.join(o.reel, 'camalign.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
