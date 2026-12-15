#!/usr/bin/env python3
"""Check every join of a reel: leftover syllables (energy) and what Whisper hears across the cut.

usage: python3 joins.py REEL [--project .] [--model PATH_OR_NAME] [--lang tr]

For each join (end of one segment → start of the next) it prints:
  - the 10 ms energy just before and after the cut: a short burst right after a cut that is followed by
    silence is usually the tail of the previous word ("-dim", "deeh"), the most common reel defect
  - Whisper's transcript of ±1.4 s around the cut, from the reel's own audio.wav: read it like a viewer.
    If a word is clipped, doubled or a syllable is left over, move the cut (spec.json a/b) and run prep again.
Claude cannot hear: this is how a cut is judged. The user's ear is still the final check.
"""
import argparse
import json
import os
import shutil
import subprocess
import tempfile
import wave

import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reel')
    ap.add_argument('--project', default='.')
    ap.add_argument('--model', default=os.environ.get('WHISPER_MODEL', 'large-v3'))
    ap.add_argument('--lang', default='tr')
    ap.add_argument('--pad', type=float, default=1.4)
    a = ap.parse_args()
    D = os.path.join(os.path.abspath(a.project), a.reel)
    tl = json.load(open(os.path.join(D, 'timeline.json')))
    with wave.open(os.path.join(D, 'audio.wav')) as w:
        sr = w.getframerate(); ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768
    db = lambda t: 20 * np.log10(np.sqrt(np.mean(x[int(t * sr):int((t + 0.01) * sr)] ** 2)) + 1e-9)
    tmp = tempfile.mkdtemp()
    joins = [(p, q) for p, q in zip(tl['segs'], tl['segs'][1:])] + [(tl['segs'][-1], None)]
    for k, (p, q) in enumerate(joins):
        t = p['o1']
        lo, hi = max(0, t - a.pad), min(len(x) / sr, t + (a.pad if q else 0.5))
        pre = ' '.join(f'{db(u):.0f}' for u in np.arange(t - 0.2, t, 0.02))
        post = ' '.join(f'{db(u):.0f}' for u in np.arange(t, min(t + 0.2, len(x) / sr - 0.01), 0.02))
        f = os.path.join(tmp, f'j{k:02d}.wav')
        seg = x[int(lo * sr):int(hi * sr)]
        pad = np.zeros(int(0.4 * 16000), np.float32)
        y = np.interp(np.arange(0, len(seg), sr / 16000), np.arange(len(seg)), seg).astype(np.float32)
        with wave.open(f, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
            w.writeframes((np.clip(np.concatenate([pad, y, pad]), -1, 1) * 32767).astype(np.int16).tobytes())
        label = f"{p['id']} → {q['id']}" if q else f"{p['id']} → end"
        print(f'\n[{label}] cut at {t:.2f} s   energy before: {pre}   after: {post}')
    if shutil.which('whisperkit-cli'):
        out = os.path.join(tmp, 'out'); os.makedirs(out)
        cmd = ['whisperkit-cli', 'transcribe', '--audio-folder', tmp, '--language', a.lang, '--skip-special-tokens', '--report', '--report-path', out]
        cmd += ['--model-path', a.model] if os.path.isdir(a.model) else ['--model', a.model]
        subprocess.run(cmd, capture_output=True)
        print('\nWhisper across each cut:')
        for k in range(len(joins)):
            js = os.path.join(out, f'j{k:02d}.json')
            txt = json.load(open(js)).get('text', '').strip() if os.path.exists(js) else '(no transcript)'
            print(f'  j{k:02d}: {txt}')
    else:
        print('\n(whisperkit-cli not found: energy only. Install a Whisper backend to read the joins.)')
    shutil.rmtree(tmp)


if __name__ == '__main__':
    main()
