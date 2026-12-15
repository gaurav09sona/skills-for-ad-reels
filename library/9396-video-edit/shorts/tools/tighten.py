#!/usr/bin/env python3
"""Tight joins for a reel (2026-11-25: "neden bekletiyorsun, cümle bitince hemen diğer cümle"):
for every piece in REEL/spec.json find where the speech really starts and ends (energy, 10 ms) near its a/b and print
a = onset - PRE and b = offset + POST. With --write the spec gets those values (exact: true, air [0, 0], pause 0).
Onset/offset = the edges of the sound run (> -50 dB, gaps shorter than 40 ms bridged) that holds the first/last loud
voiced frame (> -32 dB); a breath separated by silence is left out. A piece whose edge has no silence (two words run
together) keeps its a/b and is reported as 'joined' (fix those by hand at the energy minimum).
usage: tighten.py REEL [--project .] [--pre 0.05] [--post 0.08] [--write] [--keep id,id]"""
import argparse, json, os, subprocess
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('reel'); ap.add_argument('--project', default='.')
ap.add_argument('--pre', type=float, default=0.05); ap.add_argument('--post', type=float, default=0.08)
ap.add_argument('--write', action='store_true'); ap.add_argument('--keep', default='')
a = ap.parse_args()
P = a.project; cfg = json.load(open(os.path.join(P, 'shorts.json')))
spec_p = os.path.join(P, a.reel, 'spec.json'); spec = json.load(open(spec_p))
SR = 16000; H = int(0.01 * SR)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(P, spec.get('wav', cfg['wav'])), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
db = 20 * np.log10(np.sqrt(np.add.reduceat(x[:len(x) // H * H] ** 2, np.arange(0, len(x) // H * H, H)) / H) + 1e-9)
fr = lambda t: int(round(t * 100))
LOUD, ON, GAP = -32, -50, 4
keep = set(filter(None, a.keep.split(',')))

def onset(t0, t1):
    i = fr(t0)
    while i < fr(t1) and db[i] < LOUD: i += 1
    if i >= fr(t1): return None
    j, quiet = i, 0
    while j > fr(t0) - 1:
        if db[j] < ON: quiet += 1
        else: quiet = 0
        if quiet >= GAP: return (j + GAP) / 100
        j -= 1
    return None                                   # no silence before the speech: joined

def offset(t0, t1):
    i = fr(t1)
    while i > fr(t0) and db[i] < LOUD: i -= 1
    if i <= fr(t0): return None
    j, quiet = i, 0
    while j < fr(t1) + 1:
        if db[j] < ON: quiet += 1
        else: quiet = 0
        if quiet >= GAP: return (j - GAP + 1) / 100
        j += 1
    return None

for s in spec['segs']:
    if s['id'] in keep:
        print(f"{s['id']:>5}  kept {s['a']:.3f}-{s['b']:.3f}"); continue
    on = onset(s['a'] - 0.02, s['a'] + 0.8); off = offset(s['b'] - 0.8, s['b'] + 0.02)
    # never reach into the next/previous sound: the padding stops 10 ms short of it
    def next_sound(t):
        i = fr(t)
        while i < len(db) and db[i] < ON: i += 1
        return i / 100
    def prev_sound(t):
        i = fr(t) - 1
        while i > 0 and db[i] < ON: i -= 1
        return (i + 1) / 100
    na = round(max(on - a.pre, prev_sound(on) + 0.01), 3) if on is not None else s['a']
    nb = round(min(off + a.post, next_sound(off) - 0.01), 3) if off is not None else s['b']
    print(f"{s['id']:>5}  a {s['a']:.3f} → {na:.3f} {'(joined)' if on is None else f'(speech {on:.2f})'}   b {s['b']:.3f} → {nb:.3f} {'(joined)' if off is None else f'(speech ends {off:.2f})'}")
    if a.write:
        s['a'], s['b'] = na, nb; s['exact'] = True; s['air'] = [0, 0]; s.pop('pause', None)
if a.write:
    spec['pause'] = 0; spec['air'] = [0, 0]
    json.dump(spec, open(spec_p, 'w'), ensure_ascii=False)
    print('spec written')
