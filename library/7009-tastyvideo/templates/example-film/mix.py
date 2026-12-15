"""Example mix: music on the same beat grid as the picture + foley at the page's events -> out/mix.wav.
Run with the tastyvideo venv:  $TV/.venv/bin/python mix.py  (or .venv/Scripts/python.exe on Windows)   (TV = the skill's scripts/ folder)
Reads events.json (node render/events.mjs <project>). Replace the toy score with a real one from the cue map."""
import json, os, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
TV = os.environ.get('TV') or os.path.join(HERE, '..', '..', 'scripts')
sys.path.insert(0, TV)
from audio import sfx as X
SR = X.SR
E = json.load(open(os.path.join(HERE, 'events.json')))
n = int(round(E['dur'] * SR)) + SR // 2
music, fx = np.zeros((n, 2)), np.zeros((n, 2))
BPM = 96; beat = 60 / BPM
# Toy score: a soft sine pad per beat (A minor) + a low pulse on every beat. Synthesis only, no downloads.
for k in range(int(E['dur'] / beat) + 1):
    t0 = k * beat
    for f in (220.0, 261.63, 329.63):
        tt = X.t_(beat * 1.5); x = np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.05) * np.exp(-tt / 0.6) * 0.12
        X.add(music, x, t0, 1.0, 0.0)
    X.add(music, X.thump(0.5, 60), t0, 0.6, 0.0)
SOUND = {'hum': lambda: X.lp(X.brown(1.0), 300) * 0.3, 'hit': lambda: X.ding(0.8), 'whoosh': lambda: X.whoosh(0.35)}
for ev in E['ev']:
    if ev['type'] in SOUND: X.add(fx, SOUND[ev['type']](), ev['t'], 0.8, 0.0)
mix = music * 0.7 + fx
mix = np.stack([X.limit(mix[:, i], 0.9) for i in (0, 1)], 1)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix.astype(np.float32), SR)
print('mix ->', os.path.join(HERE, 'out', 'mix.wav'))
