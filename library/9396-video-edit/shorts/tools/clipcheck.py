#!/usr/bin/env python3
"""Check that every downloaded clip sits exactly where clips.json says it does.

usage: python3 clipcheck.py --project . [--proxy work/yt/proxy.webm]

A clip whose real start differs from its recorded start shifts every frame against the voice (lip sync, a site
reacting before the click). This compares 4 s of each clip with the same 4 s of the low-resolution watching copy
(motion signature, 96×54 grey) and prints the offset. Anything other than +0.000 s must be re-fetched.
"""
import argparse
import json
import os
import subprocess

import numpy as np


def grab(src, ss, n):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, ss):.3f}', '-i', src, '-frames:v', str(n), '-vf', 'scale=96:54,format=gray',
                        '-f', 'rawvideo', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 54, 96).astype(np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--project', default='.')
    ap.add_argument('--proxy', default=None)
    a = ap.parse_args()
    P0 = os.path.abspath(a.project)
    cfg = json.load(open(os.path.join(P0, 'shorts.json')))
    cj = os.path.join(P0, cfg['clips'])
    proxy = a.proxy or next(os.path.join(P0, 'work', 'yt', f) for f in os.listdir(os.path.join(P0, 'work', 'yt')) if f.startswith('proxy.'))
    bad = 0
    for c in json.load(open(cj)):
        mid = c['a'] + (c['b'] - c['a']) * 0.5
        P = grab(proxy, mid, 120)
        C = grab(os.path.join(os.path.dirname(cj), c['file']), mid - c['a'] - 2.0, 240)
        best = min((np.mean((C[k:k + len(P)] - P) ** 2), k) for k in range(0, len(C) - len(P)))
        off = best[1] / 30.0 - 2.0
        ok = abs(off) < 0.05
        bad += not ok
        print(f"{c['file']:24s} a={c['a']:9.3f}  offset {off:+.3f} s  {'OK' if ok else 'SHIFTED: re-fetch'}")
    print('all clips aligned' if not bad else f'{bad} clip(s) shifted')


if __name__ == '__main__':
    main()
