"""dark-motivational starter: score + beat + foley + the shadow's voice + master -> mix.wav (stems in out/).
Everything is synthesised (numpy/scipy) except the voice, which comes from voice.py. Reads events.json (shot starts,
lines, foley events) and voice/cues.json. The score follows PLAN: one row per shot id, so editing the film's shot
table needs only a PLAN row here. Drums, pump, glue and master come from scripts/audio/beats.py.
Run: PY sound.py   (TV = the skill's scripts/ folder)"""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
TV = os.environ.get('TV') or os.path.join(HERE, '..', '..', 'scripts')
sys.path.insert(0, TV)
from audio import sfx as X, beats as BX

SR = X.SR
E = json.load(open(os.path.join(HERE, 'events.json'), encoding='utf-8'))
DUR = E['dur']; N = int(round((DUR + 1.5) * SR))
BPM = 84; BT = 60 / BPM
rng = np.random.default_rng(2026)
SHOT = {e['id']: (e['t'], e['beats']) for e in E['ev'] if e['type'] == 'shot'}
def b0(sid): return round(SHOT[sid][0] / BT)                # a shot's first beat
def bt(n): return n * BT
def t_(d): return np.arange(int(round(d * SR))) / SR
lp, hp, bp = X.lp, X.hp, X.bp
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def put(buf, x, at, g=1.0, pan=0.0): X.add(buf, np.asarray(x, dtype=np.float64), at, g, pan)
def fade(x, a=0.002, r=0.01):
    n = len(x); ia, ir = min(n, int(a * SR)), min(n, int(r * SR))
    if ia: x[:ia] *= np.linspace(0, 1, ia)
    if ir: x[-ir:] *= np.linspace(1, 0, ir)
    return x

# ------------------------------------------------------------------------------------------------ instruments
def piano(m, dur, vel=0.7):
    f = mtof(m); d = dur + 2.5; tt = t_(d); x = np.zeros_like(tt); tau0 = 2.8 * (220 / f) ** 0.45
    for n in range(1, 10):
        fn = n * f * np.sqrt(1 + 0.00035 * n * n)
        if fn > 12000: break
        x += (1 / n ** 1.15) * (0.5 + 0.5 * vel) ** (n - 1) * np.sin(2 * np.pi * fn * tt + rng.random() * 0.3) * np.exp(-tt / (tau0 / n ** 0.55))
    x += lp(rng.standard_normal(len(tt)), 2500) * np.exp(-tt / 0.008) * 0.15 * vel
    rel = np.ones_like(tt); k = int(dur * SR); rel[k:] = np.exp(-(tt[k:] - dur) / 0.35)
    return fade(x * rel * vel, 0.0015, 0.05)
def saw(f, tt, det=0.0): return 2 * ((f * (1 + det) * tt + rng.random()) % 1.0) - 1
def pad(ms, dur, vel=0.5, cut=1400, att=0.9, rel=1.4):
    d = dur + rel; tt = t_(d); x = sum(saw(mtof(m), tt, det) for m in ms for det in (-0.0045, 0.0, 0.005))
    x = lp(lp(x, cut), cut * 1.2) / (3 * len(ms))
    env = np.minimum(1, tt / att); k = int(dur * SR); env[k:] *= np.exp(-(tt[k:] - dur) / (rel / 3))
    return fade(x * env * vel, 0.01, 0.1)
def pluck(m, dur=0.25, vel=0.5, cut=1600):
    f = mtof(m); tt = t_(dur + 0.2); sq = np.sign(np.sin(2 * np.pi * f * tt)) * 0.6 + saw(f, tt, 0.003) * 0.4
    return fade(lp(sq, cut) * np.exp(-tt / (dur * 0.5)) * vel, 0.002, 0.03)
def ost(m, dur=0.3, vel=0.5):
    f = mtof(m); tt = t_(dur + 0.15); x = saw(f, tt) + saw(f, tt, 0.004)
    return fade(lp(x, 2200) * np.minimum(1, tt / 0.025) * np.exp(-tt / (dur * 0.7)) * vel * 0.5, 0.003, 0.03)
def sub(m, dur, vel=0.6):
    f = mtof(m); tt = t_(dur + 0.3); x = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt)
    env = np.minimum(1, tt / 0.02); k = int(dur * SR); env[k:] *= np.exp(-(tt[k:] - dur) / 0.08)
    return fade(x * env * vel, 0.002, 0.05)
def riser(d, v=1.0, f0=300, f1=4000):
    tt = t_(d); n = rng.standard_normal(len(tt)); out = np.zeros_like(n); hop = 960
    for i in range(0, len(n), hop):
        f = f0 * (f1 / f0) ** (i / len(n)); j = min(len(n), i + hop)
        out[i:j] = bp(n[max(0, i - 4000):j], f * 0.7, min(f * 1.4, 20000))[-(j - i):]
    return fade((out + lp(saw(110, tt * (1 + tt / d)) * 0.25, 3000)) * (tt / d) ** 2 * v, 0.01, 0.02)
def impact(v=1.0):
    d = 3.0; tt = t_(d); f = 40 + 60 * np.exp(-tt / 0.08)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.7) + lp(rng.standard_normal(len(tt)), 1500) * np.exp(-tt / 0.25) * 0.6
    return fade(x * v, 0.0005, 0.2)
def reverb(x, secs=2.2, wet=0.28, lpf=5000):
    tt = t_(secs); ir = lp(rng.standard_normal(len(tt)) * np.exp(-tt / (secs / 5)), lpf); ir /= np.sqrt((ir ** 2).sum())
    out = np.stack([fftconvolve(x[:, ch], ir, mode='full')[:len(x)] for ch in range(x.shape[1])], 1)
    return x * (1 - wet) + out * wet * 1.6

# ------------------------------------------------------------------------------------------------ the score
CH = {'Dm': [50, 53, 57], 'Bb': [46, 50, 53], 'F': [41, 45, 48], 'C': [48, 52, 55], 'Gm': [43, 46, 50], 'A': [45, 49, 52], 'Dm2': [50, 51, 57]}
ROOT = {'Dm': 38, 'Bb': 34, 'F': 41, 'C': 36, 'Gm': 43, 'A': 33, 'Dm2': 38}
MOTIF = {'Dm': [69, 65, 62], 'Bb': [65, 62, 58], 'F': [69, 65, 60], 'C': [67, 64, 60], 'Gm': [67, 62, 58], 'A': [69, 64, 61], 'Dm2': [69, 65, 62]}
LOOP = ['Dm', 'Bb', 'F', 'C']
# shot id -> (score layers, chords, groove, gain dB). Layers: motif (piano), pad, bass, pulse (8th plucks), ost (8th
# strings). Grooves (beats.py): soft | dark | drive | peak | pound. The arc: quiet hook, the dark beat under the pull
# and the shadow, a hard stop, the drive from the decision on, a held title.
PLAN = {
    'open':   ('motif pad', LOOP, None, -5),
    'buzz':   ('motif pad bass', LOOP, None, -5),
    'grab':   ('pad bass pulse', ['Dm', 'Bb'], 'dark', -3),
    'shadow': ('pad bass pulse', ['Dm', 'Dm2', 'Bb', 'A'], 'dark', -2),
    'decide': ('pad', ['A'], None, -2),
    's1':     ('motif pad bass ost', LOOP, 'drive', -1),
    'title':  ('', [], None, -3),
}
M = np.zeros((N, 2)); dr = BX.Drums(N, BPM)
GK = []
for sid, (t0, beats) in sorted(SHOT.items(), key=lambda kv: kv[1][0]):
    layers, prog, groove, gdb = PLAN.get(sid, ('pad', LOOP, None, -4)); b = b0(sid); i = 0
    GK += [(t0, gdb), (t0 + bt(beats) - 0.05, gdb)]
    while b < b0(sid) + beats - 1e-6 and prog:
        ch = prog[i % len(prog)]; nb = min(4, b0(sid) + beats - b)
        if 'motif' in layers:
            for k, (n, off) in enumerate(zip(MOTIF[ch], [0, 1.5, 2])): put(M, piano(n, 1.2, 0.5 * (1 - 0.12 * k)), bt(b + off), 0.9, -0.2 + 0.2 * k)
        if 'pad' in layers: put(M, pad([m + 12 for m in CH[ch]], bt(nb), 0.25, cut=1100), bt(b), 1.0)
        if 'bass' in layers: put(M, sub(ROOT[ch] + 12, bt(nb) - 0.05, 0.22), bt(b), 1.0)
        if 'pulse' in layers:
            for e in range(int(nb * 2)): put(M, pluck(CH[ch][e % 3] + 24, 0.2, 0.32), bt(b + e / 2), 0.8, 0.35 if e % 2 else -0.35)
        if 'ost' in layers:
            for e in range(int(nb * 2)): put(M, ost(CH[ch][e % 3] + 12 + (12 if e % 4 == 3 else 0), 0.28, 0.4), bt(b + e / 2), 0.9, 0.25 if e % 2 else -0.25)
        if groove: dr.groove(b, nb, groove, 0.9, fill=(i % 4 == 3))
        b += 4; i += 1
# the shadow's entrance: a riser into the ignite; the decision: drums enter on the slam (beat 2 of the shot)
put(M, riser(bt(2), 0.5, 150, 2500), SHOT['shadow'][0] + 1.5 - bt(2), 0.6)
put(M, pad([57, 61, 64], bt(2), 0.25, cut=900), bt(b0('decide') - 2), 1.0)
put(M, riser(bt(2), 0.55, 200, 5000), bt(b0('decide') - 2), 0.7)
SLAM = SHOT['decide'][0] + 1.43
dr.hit(SLAM, impact(0.7), 0.6); dr.hit(SLAM, dr.kit.crash(0.9), 0.7, -0.2)
dr.groove(b0('decide') + 2, SHOT['decide'][1] - 2, 'drive', 0.8)
# title: three hits on the chord changes, a held lift
TB = b0('title')
for k, (chs, root) in enumerate([([58, 62, 65], 34), ([60, 64, 67], 36), ([62, 66, 69, 74], 38)]):
    put(M, pad(chs, bt(4) + (1.0 if k == 2 else 0), 0.32, cut=1700, rel=3.0 if k == 2 else 1.4), bt(TB + 4 * k), 1.0)
    put(M, sub(root, bt(4) - 0.05, 0.4), bt(TB + 4 * k), 1.0)
    dr.hit(bt(TB + 4 * k), dr.kit.kick(1.0), 0.8 + 0.1 * k); dr.hit(bt(TB + 4 * k), dr.kit.taiko(0.9), 0.8); dr.hit(bt(TB + 4 * k), dr.kit.crash(0.9), 0.5)
# the hard stop before the decision: the pull's world goes silent for a breath
cut = int((SHOT['decide'][0] - 0.6) * SR); dr.buf[cut: int((SHOT['decide'][0] + 0.2) * SR)] *= 0.0

M = reverb(M, 2.4, 0.3)
DR = dr.bus()
M = BX.pump(M, dr.kicks, depth_db=5.0)

# ------------------------------------------------------------------------------------------------ foley
F = np.zeros((N, 2)); AMB = np.zeros((N, 2))
def noise(d): return rng.standard_normal(int(round(d * SR)))
def env(d, a, r): tt = t_(d); return np.minimum(1, tt / max(a, 1e-4)) * np.minimum(1, (d - tt) / max(r, 1e-4))
def notif(v=1.0):           # the notification chime: the sound of the shadow's bubbles
    tt = t_(0.5); a = np.sin(2 * np.pi * 1760 * tt) * np.exp(-tt / 0.08) + 0.4 * np.sin(2 * np.pi * 3520 * tt) * np.exp(-tt / 0.04)
    b = np.zeros_like(tt); k = int(0.085 * SR); tb = tt[:-k]
    b[k:] = np.sin(2 * np.pi * 2349 * tb) * np.exp(-tb / 0.12) + 0.3 * np.sin(2 * np.pi * 4698 * tb) * np.exp(-tb / 0.05)
    return fade((a + b * 0.55) * v, 0.0005, 0.02)
def buzz(v=1.0):
    d = 0.38; tt = t_(d); x = np.sign(np.sin(2 * np.pi * 165 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * tt))
    return fade(lp(x, 900) * env(d, 0.01, 0.03) * v + bp(noise(d), 300, 3000) * 0.15 * env(d, 0.01, 0.03), 0.001, 0.01)
def rustle(d=0.35, v=1.0): return fade(bp(noise(d), 1200, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * t_(d)))) * env(d, 0.03, 0.12) * v)
def tick(v=1.0): d = 0.03; tt = t_(d); return fade(hp(noise(d), 3000) * np.exp(-tt / 0.002) * v + np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt / 0.004) * 0.4 * v)
def rattle(d, v=1.0):
    out = np.zeros(int(d * SR)); t = 0.0
    while t < d - 0.1:
        c = X.clack(0.8 + rng.random() * 0.5, 0.3 + rng.random() * 0.3); s = int(t * SR); out[s:s + len(c)] += c[:len(out) - s]; t += 0.05 + rng.random() * 0.06
    return out * v
FR = 1 / 24                 # a hit sounds one frame after its picture
SOUND = {
    'ding': lambda t, d: put(F, notif(0.7), t + FR, 1.0, rng.uniform(0.1, 0.5)),
    'click': lambda t, d: put(F, X.click(0.75, 0.9), t + FR, 1.0),
    'page': lambda t, d: put(F, rustle(0.4), t, 0.5),
    'buzz': lambda t, d: put(F, buzz(), t + FR, 0.9, 0.2),
    'whoosh': lambda t, d: put(F, X.whoosh(0.3), t, 0.6),
    'swell': lambda t, d: put(F, riser(0.5, 0.6, 400, 3000), t, 0.5),
    'ignite': lambda t, d: (put(F, riser(1.2, 0.8, 200, 3000), t - 1.2 + FR, 0.6), put(F, X.ignite(1.0), t + FR, 1.1), put(F, impact(0.7), t + FR, 0.8)),
    'creep': lambda t, d: put(F, lp(X.brown(1.6), 300) * env(1.6, 0.6, 0.6), t, 0.5),
    'drop': lambda t, d: (put(F, X.whoosh(0.2, 0.6), t - 0.05, 0.4), put(F, X.clack(1.2, 0.9), t + 0.23, 0.8)),
    'slam': lambda t, d: (put(F, X.thump(1.0, 85), t + FR, 1.2), put(F, X.clack(0.6, 1.0), t + FR, 1.2)),
    'latch': lambda t, d: put(F, X.click(1.1, 0.9), t + FR, 0.9, 0.2),
    'band': lambda t, d: put(F, lp(X.whoosh(0.4), 2500), t, 0.5),
    'twist': lambda t, d: [put(F, tick(0.6), t + k * 0.05, 0.6, 0.3) for k in range(8)],
    'rattle': lambda t, d: (put(F, rattle(d, 0.6), t, 0.42, 0.25), put(F, buzz(0.5), t + 0.2, 0.3, 0.25)),
    'lunge': lambda t, d: (put(F, X.whoosh(0.3), t, 0.5), put(F, X.creak(0.5), t + 0.1, 0.4, -0.2)),
    'lidopen': lambda t, d: (put(F, X.creak(0.7), t, 0.6, 0.2), put(F, X.clack(0.9, 0.5), t + 0.1, 0.5, 0.2)),
}
SILENT = {'line', 'shot', 'roomtone', 'session', 'title'}
for ev in E['ev']:
    if ev['type'] in SOUND: SOUND[ev['type']](ev['t'], ev.get('dur', 0))
    elif ev['type'] not in SILENT: print('no sound for', ev['type'])
put(AMB, lp(X.brown(DUR), 250) * env(DUR, 0.5, 0.8), 0, 0.18)                  # room tone under everything
for k in np.arange(SHOT['decide'][0] + 3.4, DUR - bt(SHOT['title'][1]), BT / 2): put(F, tick(0.25), k, 0.35, 0.45)   # the timer

# ------------------------------------------------------------------------------------------------ the shadow's voice
# each line starts 0.1 s after its bubble pops, or after the previous line ends (never on top of it) unless it is
# marked overlap; each sits about 9 dB over the music under it (floor and ceiling below); the music ducks 6 dB
VOX = np.zeros((N, 2)); spans = []; prev = 0.0
vpath = os.path.join(HERE, 'voice', 'cues.json')
for c in (json.load(open(vpath, encoding='utf-8')) if os.path.exists(vpath) else []):
    w, wsr = sf.read(os.path.join(HERE, 'voice', 'vill', c['id'] + '.wav')); assert wsr == SR
    w = np.stack([X.compress(w[:, i], 0.12, 3.0, 0.003, 0.09) for i in (0, 1)], 1)
    t0 = c['bubble'] + 0.08 if c['overlap'] else max(c['bubble'] + 0.1, prev + 0.06)
    s0 = int(t0 * SR); VOX[s0:s0 + len(w)] += w[: N - s0]
    spans.append((t0, t0 + c['dur'], s0, s0 + len(w), 0.35 if c['fx'] in ('psst', 'whisper') else 1.0)); prev = t0 + c['dur']
    print(f"voice {c['id']} {t0:6.2f}-{t0 + c['dur']:6.2f}  {c['say']}")

# ------------------------------------------------------------------------------------------------ mix
def rms(x): return np.sqrt(np.mean(x ** 2) + 1e-12)
music = M + DR * 1.25
music = np.stack([hp(hp(music[:, i], 45), 45) for i in (0, 1)], 1)
music = music + np.stack([bp(music[:, i], 1500, 5000) for i in (0, 1)], 1) * 0.6        # presence for phone speakers
tg = np.arange(len(music)) / SR; music *= (10 ** (np.interp(tg, [k[0] for k in GK], [k[1] for k in GK]) / 20))[:, None]
hits = [(e['t'] + FR, e['t'] + 0.4) for e in E['ev'] if e['type'] in ('ding', 'slam', 'click')]
music = BX.duck_spans(music, hits, 5.5, pre=0.03, post=0.0, smooth=0.04)              # chimes and hits always speak
music *= 0.1 / rms(music[: int(DUR * SR)])
bed = music.copy()
music = BX.duck_spans(music, [(a, b) for a, b, *_ in spans], 6.0)
for a, b, s0, s1, g in spans:
    seg = VOX[s0:s1]; act = np.abs(seg).max(1) > 1e-4
    if act.any(): VOX[s0:s1] *= np.clip(rms(bed[s0:s1]) * 10 ** (9 / 20), 0.07, 0.24) * g / rms(seg[act])
F *= 0.055 / rms(F[F.any(axis=1)]); AMB *= 0.02 / rms(AMB[AMB.any(axis=1)])
mix = BX.glue(music + F + AMB + VOX)
mix = BX.master(mix, makeup_db=3.6, ceiling=0.70)[: int((DUR + 0.5) * SR)]
fo = int(1.4 * SR); e0 = int((DUR - 1.4) * SR); mix[e0:e0 + fo] *= np.linspace(1, 0, fo)[:, None] ** 1.5; mix[e0 + fo:] = 0
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'mix.wav'), mix.astype(np.float32), SR)
for name, x in [('music', music), ('foley', F), ('voice', VOX)]: sf.write(os.path.join(HERE, 'out', f'stem_{name}.wav'), x[: len(mix)].astype(np.float32), SR)
print('mix ->', os.path.join(HERE, 'mix.wav'), f'{len(mix) / SR:.2f}s  (check: ffmpeg -i mix.wav -af ebur128=peak=true -f null -  aim I -14 +-0.5, LRA <= 10, TP <= -1.5)')
