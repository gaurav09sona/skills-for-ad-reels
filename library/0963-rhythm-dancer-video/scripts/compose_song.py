"""usage: compose_song.py STAGE_DIR [tempo.json]   tempo.json = {"bpm":..,"phase":..,"dur":..} (see detect_tempo.py)
Compose a real J-pop style track on a fixed beat grid matched to the dance tempo.
Outputs STAGE/music.wav + STAGE/cues.json. Key D major, I-V-vi-IV (D A Bm G)."""
import json, os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

STAGE = sys.argv[1]
T = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(STAGE, "tempo.json")))
BPM, PH, DUR = T["bpm"], T["phase"], T["dur"]
SR = 48000
BEAT = 60 / BPM; BAR = BEAT * 4; S16 = BEAT / 4
N = int((DUR + 2) * SR)
rng = np.random.default_rng(7)

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)
def adsr(n, a, d, s, r):
    t = np.arange(n) / SR; L = n / SR
    e = np.where(t < a, t / a, s + (1 - s) * np.exp(-(t - a) / d))
    return e * np.clip((L - t) / r, 0, 1)
def hz(midi): return 440 * 2 ** ((midi - 69) / 12)

# ---------- instruments ----------
def kick():
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t / .03)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .14)
    x += .15 * lp(rng.standard_normal(n), 3000) * env(n, .0005, .003)
    return np.tanh(x * 1.3) * .6
def snare():
    n = int(.25 * SR); t = np.arange(n) / SR
    tone = (np.sin(2 * np.pi * 185 * t) + .5 * np.sin(2 * np.pi * 330 * t)) * env(n, .001, .05)
    nz = bp(rng.standard_normal(n), 1500, 7000) * env(n, .001, .09)
    return (tone * .5 + nz * .55) * .7
def clap():
    n = int(.2 * SR); x = np.zeros(n); nz = bp(rng.standard_normal(n), 900, 4000)
    for k, g in enumerate((1, .7, .5)):
        o = int(k * .009 * SR); x[o:] += nz[:n - o] * env(n - o, .0005, .03 if k < 2 else .09) * g
    return x * .45
def hat(open_=False):
    n = int((.2 if open_ else .05) * SR)
    return hp(rng.standard_normal(n), 8000) * env(n, .0005, .07 if open_ else .012) * (.12 if open_ else .08)
def crash():
    n = int(1.6 * SR)
    return hp(rng.standard_normal(n), 5000) * env(n, .002, .5) * .18
def bass(m, d):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    x = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t) + .12 * np.sin(2 * np.pi * 3 * f * t)
    return hp(x, 45) * adsr(n, .005, .12, .6, .04) * .22
def pluck(m, d, vol=.30):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 6))
    return lp(x, 4500) * env(n, .002, .22) * vol
def pad(ms, d):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in ms:
        for det in (-.08, .08):
            f = hz(m + det); x += 2 * ((f * t) % 1) - 1
    return lp(x, 2500) * adsr(n, .25, 1.0, .8, .3) * .07
def lead(m, d):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    vib = 1 + .004 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / .2, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)
    return lp(x, 6000) * adsr(n, .01, .3, .7, .06) * .30
def bell(m):
    n = int(.8 * SR); t = np.arange(n) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 3.01 * t)) * env(n, .001, .3) * .2

# ---------- arrangement ----------
CH = [(50, [62, 66, 69]), (45, [61, 64, 69]), (47, [62, 66, 71]), (43, [62, 67, 71])]  # D A Bm G
# lead melody, 2 bars per phrase, (step16, midi, len16); four phrases cycle over the progression
MEL = [
    [(0, 74, 3), (4, 76, 2), (6, 78, 4), (12, 76, 2), (14, 74, 2), (16, 73, 4), (22, 76, 2), (24, 73, 6)],
    [(0, 71, 3), (4, 73, 2), (6, 74, 4), (12, 78, 2), (14, 76, 2), (16, 74, 4), (20, 71, 2), (24, 74, 8)],
]
drums = np.zeros(N); inst = np.zeros(N); hits = []
def put(buf, x, t, kind=None):
    o = int(t * SR)
    if o < 0 or o >= len(buf): return
    e = min(len(buf), o + len(x)); buf[o:e] += x[:e - o]
    if kind: hits.append({"t": round(t, 4), "type": kind})

nbars = int((DUR - PH) / BAR) + 1
# section plan in bars (~4.8 bars per 9.9s clip): intro 0-4, groove 5-9, climax 10-14, outro 15-end
def section(b): return "INTRO" if b < 5 else "GROOVE" if b < 10 else "CLIMAX" if b < 15 else "FINISH"
if PH > 0.05:  # pickup bell before first downbeat
    put(inst, bell(81), 0.0)
for b in range(nbars):
    t0 = PH + b * BAR
    if t0 >= DUR: break
    sec = section(b); root, tri = CH[b % 4]
    last = t0 + BAR > DUR - .3
    if b in (5, 10, 15): put(drums, crash(), t0, "crash")
    inst_pad = pad(tri, BAR); put(inst, inst_pad, t0)
    for s in range(16):
        t = t0 + s * S16
        if t >= DUR: break
        # drums
        if sec == "INTRO":
            if s in (0, 8): put(drums, kick(), t, "kick")
            if b >= 3 and s in (4, 12): put(drums, snare(), t, "snare")
            if s % 4 == 2: put(drums, hat(), t)
        elif sec in ("GROOVE", "FINISH"):
            if s in (0, 4, 8, 12): put(drums, kick(), t, "kick")
            if s in (4, 12): put(drums, snare(), t, "snare")
            if s % 2 == 1: put(drums, hat(s % 4 == 3 and s == 15), t)
        else:  # CLIMAX: four on the floor + clap + 16th hats
            if s in (0, 4, 8, 12): put(drums, kick(), t, "kick")
            if s in (4, 12): put(drums, snare(), t, "snare"); put(drums, clap(), t)
            put(drums, hat(s % 4 == 2), t)
        # fill into the next section
        if (b + 1) in (5, 10, 15) and s >= 12: put(drums, snare() * (.5 + .1 * (s - 12)), t, "snare")
        # bass: root on 8ths, octave pop on offbeats
        if sec != "INTRO" and s % 2 == 0:
            m = root + (12 if s in (6, 14) else 0)
            put(inst, bass(m, S16 * 1.8), t)
        # arp plucks
        if sec in ("GROOVE", "CLIMAX") and s % 2 == 0:
            put(inst, pluck(tri[(s // 2) % 3] + 12, S16 * 2), t)
        if sec == "INTRO" and s % 4 == 0:
            put(inst, pluck(tri[(s // 4) % 3] + 12, S16 * 3, .24), t)
    # lead melody in climax and finish (2-bar phrases)
    if sec in ("GROOVE", "CLIMAX", "FINISH") and b % 2 == (10 % 2):
        for st, m, ln in MEL[(b // 2) % 2]:
            t = t0 + st * S16
            if t < DUR - .1: put(inst, lead(m, ln * S16), t, "sparkle" if st in (0, 16) else None)
# final hit on the last downbeat
tf = PH + int((DUR - PH) / BAR) * BAR
put(drums, kick(), min(tf, DUR - .5), "kick"); put(drums, crash(), min(tf, DUR - .5), "crash")
put(inst, pad(CH[0][1], 1.2) * 1.5, min(tf, DUR - .5))

# sidechain the instruments under each kick
duck = np.ones(N)
for h in hits:
    if h["type"] == "kick":
        o = int(h["t"] * SR); n = int(.2 * SR); e = min(N, o + n)
        duck[o:e] = np.minimum(duck[o:e], 1 - .45 * np.exp(-np.arange(e - o) / SR / .06))
mix = drums + inst * duck
mix = mix[:int(DUR * SR)]
fade = int(.4 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
# light stereo width on instruments only
d = int(.008 * SR); wet = (inst * duck)[:len(mix)]
L = mix; R = mix - wet + np.concatenate([np.zeros(d), wet[:-d]])
st = np.stack([L, R], 1); st = np.tanh(st * 1.05); st *= .89 / np.abs(st).max()
with wave.open(f"{STAGE}/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
hits.sort(key=lambda h: h["t"])
secs = []
for name, b0, b1 in (("INTRO", 0, 5), ("GROOVE", 5, 10), ("CLIMAX", 10, 15), ("FINISH", 15, 99)):
    secs.append({"name": name, "start": round(0 if b0 == 0 else PH + b0 * BAR, 3),
                 "end": round(min(DUR, PH + b1 * BAR), 3), "energy": {"INTRO": .5, "GROOVE": .75, "CLIMAX": 1, "FINISH": .7}[name]})
json.dump({"bpm": BPM, "length": DUR, "bar": BAR, "sections": secs, "hits": hits,
           "accents": [h["t"] for h in hits if h["type"] in ("crash",)]}, open(f"{STAGE}/cues.json", "w"), indent=1)
print(f"{BPM:.2f} BPM, {nbars} bars, hits={len(hits)}, sections={[ (s['name'], s['start']) for s in secs]}")
