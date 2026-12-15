#!/usr/bin/env python3
"""Voice (REEL/audio.wav, already at the LUFS target) + sound effects (REEL/sfx.json) → REEL/mix.wav

usage: python3 mix.py REEL_DIR END_SECONDS [--sfx PROJECT/shared/sfx] [--report]
sfx.json: [{t, n, g, d}]  t = the moment the effect should HIT (the file's loudest point is aligned to it),
                          n = <sfx dir>/<n>.wav, g = extra gain dB, d = duration for looped sounds (typing)
- Each effect has a base level well under the voice (BASE).
- While the voice is speaking, effects duck by up to DUCK dB (15 ms attack, 250 ms release).
- A limiter keeps the true peak under −1 dBTP. The voice itself is never filtered or compressed.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

SR = 48000
BASE = {  # dB; library files are normalised to −1 dBFS peak
    'swoosh': -15, 'whip': -16, 'whoosh': -13, 'accent': -17, 'type': -18, 'click': -15, 'pop': -15, 'softpop': -17,
    'sparkle': -16, 'confirm': -15, 'hit': -13, 'boom': -11, 'slam': -11, 'impact': -11, 'glitch': -16, 'shutter': -15,
    'award': -14, 'slide': -14, 'zoom': -14, 'riser': -14, 'win': -15, 'shimmer': -15, 'chime': -16, 'paper': -15,
}
DUCK = 4.0


def rd(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
        x = x.reshape(-1, w.getnchannels())
    # mono → stereo: −3 dB per channel, or the duplicated channels measure 3 LU louder than the mono file
    return np.repeat(x, 2, 1) * np.float32(0.70711) if x.shape[1] == 1 else x


def peak_of(x):
    e = np.sqrt(np.convolve(x.mean(1) ** 2, np.ones(480) / 480, 'same'))
    return float(np.argmax(e)) / SR


def main():
    reel, END = os.path.abspath(sys.argv[1]), float(sys.argv[2])
    sfx_dir = sys.argv[sys.argv.index('--sfx') + 1] if '--sfx' in sys.argv else os.path.join(os.path.dirname(reel), 'shared', 'sfx')
    a = rd(os.path.join(reel, 'audio.wav'))
    n = max(len(a), int(round(END * SR)))
    voice = np.zeros((n, 2), np.float32); voice[:len(a)] = a
    fx = np.zeros((n, 2), np.float32)
    p = os.path.join(reel, 'sfx.json')
    cues = json.load(open(p)) if os.path.exists(p) else []
    cache, missing = {}, set()
    for k, c in enumerate(cues):
        name = c['n']
        f = os.path.join(sfx_dir, name + '.wav')
        if not os.path.exists(f):
            missing.add(name); continue
        if name not in cache:
            cache[name] = rd(f)
        x = cache[name]
        if c.get('d'):  # looped: take d seconds from a varying offset, fade the edges
            L = int(c['d'] * SR); off = int((k * 1.37 % 3.0) * SR) % max(1, len(x) - 1)
            x = x[(off + np.arange(L)) % len(x)].copy()
            q = min(int(0.06 * SR), L // 3); x[-q:] *= np.linspace(1, 0, q)[:, None]
            q = min(int(0.01 * SR), L // 3); x[:q] *= np.linspace(0, 1, q)[:, None]
        g = 10 ** ((BASE.get(name, -20) + (c.get('g') or 0)) / 20)
        i = int(round((c['t'] - (0 if c.get('d') else peak_of(x))) * SR))
        if i < 0:
            x = x[-i:]; i = 0
        m = min(len(x), n - i)
        if m > 0:
            fx[i:i + m] += x[:m] * g
    if missing:
        print('missing effects (run sfx_fetch.py):', ', '.join(sorted(missing)))
    mono = np.abs(voice).mean(1)
    win = int(0.02 * SR)
    db = 20 * np.log10(np.sqrt(np.convolve(mono ** 2, np.ones(win) / win, mode='same') + 1e-12))
    target = np.clip((db + 42) / 16, 0, 1) * DUCK
    env = np.empty_like(target); v = 0.0
    att, rel = np.exp(-1 / (0.015 * SR)), np.exp(-1 / (0.25 * SR))
    for j in range(0, len(target), 48):
        tg = target[j]; v = att * v + (1 - att) * tg if tg > v else rel * v + (1 - rel) * tg
        env[j:j + 48] = v
    fx *= (10 ** (-env / 20))[:, None]
    y = voice + fx
    raw = os.path.join(reel, 'mix_raw.wav')
    with wave.open(raw, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'alimiter=limit=0.89:level=false:attack=3:release=60', '-ar', str(SR),
                    os.path.join(reel, 'mix.wav')], check=True)
    os.remove(raw)
    if '--report' in sys.argv:
        for c in cues:
            i = int(c['t'] * SR); j = i + int(0.4 * SR)
            fp = 20 * np.log10(np.abs(fx[i:j]).max() + 1e-9); vp = 20 * np.log10(np.abs(voice[i:j]).max() + 1e-9)
            print(f"  {c['t']:6.2f} {c['n']:8s} effect {fp:6.1f} dBFS · voice {vp:6.1f} dBFS")
    print(f'mix.wav: {n / SR:.2f} s · {len(cues)} effects · effect peak {20 * np.log10(np.abs(fx).max() + 1e-9):.1f} dBFS')


if __name__ == '__main__':
    main()
