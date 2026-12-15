#!/usr/bin/env python3
"""Build the reel sound-effect library from Mixkit's free sound effects.

usage: python3 sfx_fetch.py OUT_DIR            (e.g. PROJECT/shared/sfx)

Mixkit Sound Effects Free License (https://mixkit.co/license/#sfxFree): free to use in videos, including commercial
ones, no attribution needed, but the raw files may NOT be redistributed. That is why this repository ships the list,
not the files: every user downloads them once to their own computer. Each file is trimmed to its useful part,
the leading silence is removed and the peak is normalised to −1 dBFS so mix.py levels are predictable.
"""
import os
import subprocess
import sys
import urllib.request
import wave

import numpy as np

SR = 48000
URL = 'https://assets.mixkit.co/active_storage/sfx/{id}/{id}-preview.mp3'
LIB = {  # name: (mixkit id, start s | None = first sound, max length s, use)
    'swoosh':  ('3115', None, 0.60, 'Fast transitions swoosh: scene push'),
    'whip':    ('168',  None, 0.90, 'Fast air sweep transition: card swap'),
    'whoosh':  ('1489', None, 1.60, 'Air woosh: end card'),
    'accent':  ('1464', None, 0.55, 'Quick swoosh accent: strike-through, underline'),
    'type':    ('2531', 0.0,  8.00, 'Typing on a laptop keyboard: typed prompt (looped, keep it quiet)'),
    'click':   ('2568', None, 0.25, 'Cool interface click tone: a click on screen'),
    'pop':     ('3005', None, 0.25, 'Explainer video pops: chip or card in'),
    'softpop': ('2356', None, 0.32, 'Dry pop up notification: check marks'),
    'sparkle': ('871',  None, 1.30, 'Fairy magic sparkle: logo, end card'),
    'confirm': ('914',  None, 1.05, 'Sci-fi confirmation: a result'),
    'hit':     ('2299', None, 0.60, 'Short bass hit: one strong word'),
    'boom':    ('2908', None, 2.40, 'Movie trailer epic impact: hook title (peak ≈ +0.8 s)'),
    'impact':  ('1143', None, 1.20, 'Cinematic whoosh deep impact: section change'),
    'glitch':  ('2951', None, 0.60, 'Digital glitch break: label change'),
    'shutter': ('1432', None, 0.40, 'Camera digital shutter: a reference frame'),
    'award':   ('600',  None, 0.80, 'Achievement bell: award moment'),
    'slide':   ('3120', None, 0.50, 'Technology transition slide: step card'),
    'zoom':    ('2621', None, 1.10, 'UI zoom in: into a screen'),
    'riser':   ('790',  None, 1.35, 'Cinematic trailer riser: before a reveal (peak ≈ +1.2 s)'),
    'win':     ('2018', None, 0.65, 'Winning notification: result'),
    'slam':    ('2908', 0.90, 1.60, 'Movie trailer epic impact from its peak: first-frame hit'),
}


def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, '<i2').astype(np.float32).reshape(-1, 2) / 32768


def main():
    out = os.path.abspath(sys.argv[1]); src = os.path.join(out, '_src')
    os.makedirs(src, exist_ok=True)
    for name, (sid, st, mx, _) in LIB.items():
        mp3 = os.path.join(src, sid + '.mp3')
        if not os.path.exists(mp3):
            req = urllib.request.Request(URL.format(id=sid), headers={'User-Agent': 'Mozilla/5.0'})
            open(mp3, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
        x = load(mp3)
        if st is None:
            m = np.abs(x).max(1); i = max(0, int(np.argmax(m > 0.02 * m.max())) - int(0.004 * SR))
        else:
            i = int(st * SR)
        x = x[i:i + int(mx * SR)].copy()
        f = int(0.004 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]
        fo = int(min(0.06, len(x) / SR / 4) * SR); x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        x *= 0.891 / (np.abs(x).max() + 1e-9)
        with wave.open(os.path.join(out, name + '.wav'), 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
        print(f'{name:8s} mixkit {sid:>5s} {len(x) / SR:5.2f} s')
    with open(os.path.join(out, 'SOURCES.txt'), 'w') as f:
        f.write('Mixkit Sound Effects Free License (mixkit.co/license) — use in videos is free; do not redistribute the files.\n')
        f.writelines(f'{k}.wav <- mixkit {v[0]}: {v[3]}\n' for k, v in LIB.items())


if __name__ == '__main__':
    main()
