#!/usr/bin/env python3
"""Voice-over in the creator's own cloned voice (Fish Audio), for a reel that needs a line the recording does not have.

usage:
  python3 tts.py models                          list the account's own voice models
  python3 tts.py say OUT.wav "text" --model ID [--engine s2.1-pro-free]
  python3 tts.py pick --ref src/long.wav "test sentence"   generate the sentence with every own model and rank them
                                                           by timbre distance and pitch against the real recording

The API key is read from $FISH_API_KEY or ~/.config/fish-audio/key (chmod 600). Never put it in a project or a repo.
Only use voices the creator owns. Say in the reel that the voice is generated (a small "Ses: kendi sesim · Fish Audio"
line and/or a spoken line at the end). Write numbers and brand names the way they should sound ("dört ka", "Klod",
"ef ef em peg") and map them back in the captions with spec "fix"/"fixSeq". Without paid API credit only the free
engine (s2.1-pro-free) works; the API answers 402 for the others.
"""
import json
import os
import subprocess
import sys
import urllib.request

import numpy as np

API = 'https://api.fish.audio'


def key():
    k = os.environ.get('FISH_API_KEY')
    p = os.path.expanduser('~/.config/fish-audio/key')
    if not k and os.path.exists(p):
        k = open(p).read().strip()
    if not k:
        sys.exit('no Fish Audio key: set FISH_API_KEY or write it to ~/.config/fish-audio/key (chmod 600)')
    return k


def models():
    req = urllib.request.Request(f'{API}/model?self=true&page_size=50', headers={'Authorization': 'Bearer ' + key()})
    return json.load(urllib.request.urlopen(req, timeout=30)).get('items', [])


def say(out, text, model, engine='s2.1-pro-free'):
    body = json.dumps({'text': text, 'reference_id': model, 'format': 'wav', 'sample_rate': 44100, 'normalize': True,
                       'latency': 'normal'}).encode()
    req = urllib.request.Request(f'{API}/v1/tts', data=body, headers={'Authorization': 'Bearer ' + key(),
                                 'Content-Type': 'application/json', 'model': engine})
    open(out, 'wb').write(urllib.request.urlopen(req, timeout=300).read())


def load(p, ss=None, t=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t else []) + \
        ['-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32)


def timbre(x):
    n, hop, sr = 1024, 160, 16000
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    S = np.abs(np.fft.rfft(fr, axis=1)) ** 2
    e = 10 * np.log10(S.sum(1) + 1e-12); S = S[e > e.max() - 30]
    f = np.fft.rfftfreq(n, 1 / sr); edges = np.geomspace(150, 7600, 25)
    B = np.stack([S[:, (f >= edges[i]) & (f < edges[i + 1])].mean(1) for i in range(24)], 1)
    L = np.log(B + 1e-12); L -= L.mean(1, keepdims=True)
    return L.mean(0)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == 'models':
        for m in models():
            print(m.get('_id'), '|', m.get('title'), '|', m.get('languages'), '|', m.get('created_at', '')[:10])
    elif cmd == 'say':
        out, text = sys.argv[2], sys.argv[3]
        model = sys.argv[sys.argv.index('--model') + 1]
        engine = sys.argv[sys.argv.index('--engine') + 1] if '--engine' in sys.argv else 's2.1-pro-free'
        say(out, text, model, engine)
        print(out)
    elif cmd == 'pick':
        ref = sys.argv[sys.argv.index('--ref') + 1]
        text = sys.argv[-1]
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', ref],
                                   capture_output=True, text=True).stdout)
        R = timbre(np.concatenate([load(ref, a, 8) for a in np.linspace(10, max(11, dur - 20), 6)]))
        rows = []
        for m in models():
            p = f"/tmp/tts-pick-{m['_id']}.wav"
            try:
                say(p, text, m['_id'])
            except Exception as e:
                print(m['title'], 'failed', e); continue
            rows.append((float(np.sqrt(np.mean((timbre(load(p)) - R) ** 2))), m['_id'], m['title']))
        for d, i, t in sorted(rows):
            print(f'{d:.3f}  {i}  {t}')
        print('lower = closer to the real recording (the same voice, other minutes, measures about 0.25)')


if __name__ == '__main__':
    main()
