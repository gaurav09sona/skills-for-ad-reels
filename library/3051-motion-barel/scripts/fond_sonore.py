"""Premixed music bed: synthesized music + SFX timed to the voice, automatically ducked under the voice.

Phrase starts (pop, click, beep, ding): the list always begins with 0 (start of the shot), then one time per silence longer than 0.18 s, and ends with the END of the shot
(silencedetect emits a last "silence_end" at the end of the file): "fin" = end of the shot, offset included.
Reads <project>/audio_meta.json (voices[]: frame, path, duration_s; durations = shot durations).
Writes the stereo WAV (default <project>/assets/bgm/fond.wav) and updates audio_meta.json (bgm host, volume 1.0, sfx []).
Settings from an optional JSON file (--config), default = settings proven in production (100 s ad, version 2):
  bpm, montee (shot where kick and bass come in), revelation (shot of the impact and the groove), arpege (shot where the arpeggio comes in),
  calme (stripped-down shot), whoosh [shots], pop {shot: "start:end" slice of the list of phrase starts}, clic [shots],
  bip {shot: count}, ding [[shot, "fin" (last phrase) or phrase index, offset s]], musique_sous_voix_db (12; RMS level of the music at rest = this value minus 3 dB, i.e. 9 dB under the voice for 12), attenuation_musique_db (10), attenuation_bruitages_db (8).
Usage: python -I fond_sonore.py <project> [--config settings.json] [--sortie assets/bgm/fond.wav] [--sans-maj]
Local computation (numpy, ffmpeg); writes only the output and audio_meta.json.
"""
import argparse, json, os, re, subprocess, sys, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("projet"); ap.add_argument("--config"); ap.add_argument("--sortie", default="assets/bgm/fond.wav")
ap.add_argument("--sans-maj", action="store_true", help="do not modify audio_meta.json")
a = ap.parse_args()
DEF = {"bpm": 112, "montee": 2, "revelation": 3, "arpege": 4, "calme": 12,
       "whoosh": [2, 4, 5, 6, 9, 11, 12, 13], "pop": {"2": "0:4", "4": "1:7", "12": "0:2"}, "clic": [6, 7, 8],
       "bip": {"10": 6}, "ding": [[8, "fin", 1.3], [11, 1, 0.6]],
       "musique_sous_voix_db": 12, "attenuation_musique_db": 10, "attenuation_bruitages_db": 8}
C = dict(DEF)
if a.config: C.update(json.load(open(a.config, encoding="utf-8")))
proj = a.projet; SR = 48000; rng = np.random.default_rng(1354)
meta_p = os.path.join(proj, "audio_meta.json"); meta = json.load(open(meta_p, encoding="utf-8"))
voices = sorted(meta["voices"], key=lambda v: v["frame"])
durs = [v["duration_s"] for v in voices]; NF = len(durs)
starts = np.concatenate([[0], np.cumsum(durs)])[:-1]
TOTAL = float(sum(durs)); N = int(TOTAL * SR) + SR
F = {v["frame"]: float(s) for v, s in zip(voices, starts)}
g = lambda k: F.get(min(max(int(C[k]), 1), NF), 0.0)
BUILD, LOGO, QUIET, END = g("montee"), g("revelation"), g("calme"), F[voices[-1]["frame"]]
ARP = g("arpege")

def save(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def ff(x, fn):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X * fn(f), len(x))
lp = lambda x, fc: ff(x, lambda f: 1 / np.sqrt(1 + (f / fc) ** 4))
hp = lambda x, fc: ff(x, lambda f: 1 - 1 / np.sqrt(1 + (f / fc) ** 4))
def env(n, at, de):
    e = np.ones(n); na = max(1, int(at * SR)); e[:na] = np.linspace(0, 1, na); e[na:] = np.exp(-np.arange(n - na) / (de * SR)); return e
def add(buf, t0, x, gain=1.0):
    i = int(t0 * SR); j = min(len(buf), i + len(x))
    if 0 <= i < len(buf): buf[i:j] += gain * x[: j - i]

# music (A minor: Am, F, C, G)
beat = 60 / C["bpm"]; bar = 4 * beat; nb = int(TOTAL / bar) + 2
roots = [110.0, 87.31, 130.81, 98.0]
chords = [[220.0, 261.63, 329.63, 440.0], [174.61, 220.0, 261.63, 349.23], [196.0, 261.63, 329.63, 392.0], [196.0, 246.94, 293.66, 392.0]]
pad, bass, arp, kick, snare, hat = (np.zeros(N) for _ in range(6))
for b in range(nb):
    s = b * bar; n = int((bar + 0.3) * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for f0 in chords[b % 4]:
        for det in (-0.12, 0.12): x += 2 * ((tt * f0 * (1 + det / 100)) % 1) - 1
    add(pad, s, x * np.minimum(1, tt / 0.35) * np.minimum(1, (n / SR - tt) / 0.3) / 8)
    for k in range(8):
        t0 = s + k * beat / 2
        if t0 < BUILD: continue
        n2 = int(beat / 2 * SR * 0.9); t2 = np.arange(n2) / SR; f0 = roots[b % 4]
        add(bass, t0, (np.sin(2 * np.pi * f0 * t2) + 0.3 * (2 * ((t2 * f0) % 1) - 1)) * env(n2, 0.005, 0.18) * 0.5)
    seq = [c * 2 for c in chords[b % 4]] + [chords[b % 4][i] * 2 for i in (2, 1, 0, 2)]
    for k in range(16):
        t0 = s + k * beat / 4
        if not (ARP <= t0 < END - 1.0): continue
        n3 = int(0.22 * SR); t3 = np.arange(n3) / SR
        add(arp, t0, (2 * ((t3 * seq[k % 8]) % 1) - 1) * env(n3, 0.002, 0.06) * 0.18)
pad, bass, arp = lp(pad, 1400), lp(bass, 500), lp(arp, 3500)
kn = int(0.35 * SR); kt = np.arange(kn) / SR
K = np.sin(2 * np.pi * (45 * kt + 75 * 0.04 * (1 - np.exp(-kt / 0.04)))) * env(kn, 0.002, 0.12)
S = hp(rng.standard_normal(int(0.25 * SR)), 1500) * env(int(0.25 * SR), 0.002, 0.07) * 0.6
H = hp(rng.standard_normal(int(0.06 * SR)), 7000) * env(int(0.06 * SR), 0.001, 0.015) * 0.35
for i in range(int(TOTAL / beat) + 1):
    s = i * beat; full = LOGO <= s < END - 1.5
    if BUILD <= s < LOGO and i % 2 == 0: add(kick, s, K, 0.6)
    if full and not (QUIET <= s < QUIET + 2 * bar and i % 2): add(kick, s, K, 0.9)
    if full and i % 4 in (1, 3): add(snare, s, S)
    if BUILD <= s < END - 1.5:
        add(hat, s + beat / 2, H)
        if full: add(hat, s, H, 0.5)
mono = 0.55 * pad + 0.5 * bass + 0.8 * kick + 0.45 * snare + 0.5 * hat
if LOGO > BUILD:
    rn = int((LOGO - BUILD) * SR); rt = np.arange(rn) / SR
    add(mono, BUILD, hp(rng.standard_normal(rn), 2000) * (rt / max(rt[-1], 1e-6)) ** 2.2 * 0.35)
inn = int(2.5 * SR); it = np.arange(inn) / SR
impact = (np.sin(2 * np.pi * 50 * it) * env(inn, 0.003, 0.5) + lp(rng.standard_normal(inn), 900) * env(inn, 0.002, 0.25)) * 0.8
add(mono, LOGO, impact); add(mono, END + 0.05, impact * 0.7)
music = np.stack([mono + 0.35 * np.roll(arp, int(0.011 * SR)), mono + 0.35 * arp], 1)

# voice: ducking guide and phrase starts
def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, "<i2").astype(float) / 32768
def onsets(p):
    r = subprocess.run(["ffmpeg", "-i", p, "-af", "silencedetect=n=-35dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    return [0.0] + [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r)]
vg = np.zeros(N); ons = {}
for v, s0 in zip(voices, starts):
    pth = os.path.join(proj, v["path"]); add(vg, s0, load(pth)); ons[v["frame"]] = onsets(pth)
blk = 48; nblk = N // blk
pk = np.abs(vg[: nblk * blk]).reshape(nblk, blk).max(1)
ev = np.zeros(nblk); e = 0.0; ka = np.exp(-1 / 30.0); kr = np.exp(-1 / 350.0)
for i in range(nblk):
    k = ka if pk[i] > e else kr; e = k * e + (1 - k) * pk[i]; ev[i] = e
speak = np.clip(ev / (np.percentile(ev[ev > 1e-3], 60) if (ev > 1e-3).any() else 1), 0, 1)
speak = np.pad(np.repeat(speak, blk), (0, N - nblk * blk))
loud = np.abs(vg) > 0.01
vr = np.sqrt(np.mean(vg[loud] ** 2)) if loud.any() else 0.1
dB = lambda x: 10 ** (x / 20)

# SFX
def whoosh(d=0.7):
    n = int(d * SR); tt = np.arange(n) / SR; x = lp(rng.standard_normal(n), 2500) * np.sin(np.pi * tt / d) ** 2; return x / np.max(np.abs(x))
def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * (900 - 2500 * tt) * tt) * env(n, 0.001, 0.03)
def clic():
    n = int(0.05 * SR); x = hp(rng.standard_normal(n), 3000) * env(n, 0.0005, 0.006); return x / np.max(np.abs(x))
def ding():
    n = int(1.2 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * 1318.5 * tt) + 0.5 * np.sin(2 * np.pi * 1975.5 * tt)) / 1.5 * env(n, 0.002, 0.35)
def bip():
    n = int(0.09 * SR); tt = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * 1200 * tt)) * env(n, 0.001, 0.025) * 0.6
lib = {"whoosh": whoosh(), "pop": pop(), "clic": clic(), "ding": ding(), "bip": bip()}
gain = {"whoosh": -14, "pop": -16, "clic": -16, "ding": -15, "bip": -18}
cues = []
for f in C["whoosh"]:
    if f in F: cues.append((F[f] - 0.25, "whoosh"))
for f, sl in C["pop"].items():
    f = int(f)
    if f in F:
        d0, d1 = (int(x) for x in sl.split(":"))
        cues += [(F[f] + t, "pop") for t in ons[f][d0:d1]]
for f in C["clic"]:
    if f in F: cues += [(F[f] + t - 0.05, "clic") for t in ons[f][1:]]
for f, nmax in C["bip"].items():
    f = int(f)
    if f in F: cues += [(F[f] + t, "bip") for t in ons[f][:int(nmax)]]
for f, idx, off in C["ding"]:
    if f in F and ons[f]:
        t = ons[f][-1] if idx == "fin" else ons[f][min(int(idx), len(ons[f]) - 1)]
        cues.append((F[f] + t + off, "ding"))
sfx = np.zeros(N)
for t, nm in cues: add(sfx, max(0.0, t), lib[nm], dB(gain[nm]))

# mix: music (N - 3) dB under the voice at rest (measured RMS level: 9.0 dB for N = 12), ducked a further 10 dB while speaking; SFX ducked
m = music[:N]
m = m * (vr / np.sqrt(np.mean(m ** 2))) * dB(-(C["musique_sous_voix_db"] - 3))
mix = m * (dB(-C["attenuation_musique_db"]) ** speak)[:, None] + (sfx * dB(-C["attenuation_bruitages_db"]) ** speak)[:, None] * 0.9
mix = mix[: int(TOTAL * SR)]
tt = np.arange(len(mix)) / SR
mix *= (np.minimum(1, tt / 0.4) * np.clip((TOTAL - tt) / 2.5, 0, 1))[:, None]
pk2 = np.max(np.abs(mix))
if pk2 > 0.95: mix *= 0.95 / pk2
out = os.path.join(proj, a.sortie); os.makedirs(os.path.dirname(out), exist_ok=True)
save(out, mix)
if not a.sans_maj:
    meta["bgm"] = {"path": a.sortie.replace("\\", "/"), "volume": 1.0, "source": "host"}; meta["sfx"] = []
    json.dump(meta, open(meta_p, "w", encoding="utf-8"), indent=1)
print(f"music bed {TOTAL:.2f} s; {len(cues)} SFX; reveal at {LOGO:.2f} s → {out}")
