"""Cue sheet for a music track: tempo, beat and bar grid, sections, peak moment, ending, edit points, loudness.

Motion-Barel's own code (10/10/2026). Local computation (system ffmpeg, numpy). Writes only the two sheets next to the file
(or into --sortie): <name>.calage.json and <name>.calage.md; never modifies the music.
Usage: python -I calage_musique.py track.wav [--sortie folder] [--bpm 92] [--mesure 4]
Tempo: preferred range 80 to 160 BPM; outside that range, double or half is kept only if the grid proves it. The sheet gives the confidence
(élevée, moyenne, faible: high, medium, low) and the plausible neighboring octaves ("tempo_alternatifs_bpm"). With no clear pulse (silence, continuous sound, noise, speech), the script
refuses to invent a tempo: pass --bpm. A tempo of 160 to 200 BPM is read as its half unless you pass it: check by ear.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("musique"); ap.add_argument("--sortie"); ap.add_argument("--bpm", type=float, help="known tempo, otherwise estimated")
ap.add_argument("--mesure", type=int, default=4, help="beats per bar")
a = ap.parse_args()
SR = 22050; HOP = 512; FPS = SR / HOP
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "quiet", "-i", a.musique, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
if not len(x): sys.exit("cannot read: " + a.musique)
if len(x) < 4 * SR: sys.exit("file too short (under 4 s) for a cue sheet")
DUR = len(x) / SR; n = len(x) // HOP
fr = x[: n * HOP].reshape(n, HOP)
rms_db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
spec = np.abs(np.fft.rfft(fr * np.hanning(HOP), axis=1))
freqs = np.fft.rfftfreq(HOP, 1 / SR)
low_db = 20 * np.log10(np.sqrt((spec[:, freqs < 150] ** 2).mean(1)) + 1e-9)
flux = np.maximum(np.diff(np.log1p(spec), axis=0), 0).sum(1)
flux = np.maximum(flux - np.convolve(flux, np.ones(16) / 16, "same"), 0)

# 1. tempo: onset "comb" over 50 to 215 BPM (best mean of the flux on a regular grid, all phases),
#    octave decided by the preferred range 80 to 160 BPM, then by comparing the scores at double and half
fx = np.arange(len(flux)); BPMS = np.arange(50, 215.01, 0.5)
def peigne(f, b):
    p = FPS * 60 / b; K = int((len(f) - 2) / p) - 1
    if K < 4: return 0.0
    t = np.arange(0, p, 0.5)[:, None] + np.arange(K)[None, :] * p; i = np.floor(t).astype(int)
    return float(np.maximum(f[i], f[i + 1]).mean(1).max())     # half-frame tolerance on each onset
def courbe(f): return np.array([peigne(f, b) for b in BPMS]) / (f.mean() + 1e-9)
confiance = "donné"; alternatives = []
if a.bpm:
    bpm = a.bpm
else:
    if DUR < 6: sys.exit("track too short (under 6 s) to estimate a tempo: pass --bpm")
    if flux.max() < 2: sys.exit("no onset detected (silence or continuous sound): tempo cannot be estimated, pass --bpm if you know it")
    # curve averaged over at most 8 windows of 40 s spread through the track (a drifting tempo or an edit does not destroy the grid)
    L = int(40 * FPS); E = np.mean([courbe(flux[s0:s0 + L]) for s0 in np.linspace(0, max(0, len(flux) - L), min(8, max(1, len(flux) // L))).astype(int)], axis=0)
    gm = lambda b: float(E[(BPMS >= b * 0.985) & (BPMS <= b * 1.015)].max())      # score near b (+/-1.5%)
    pref = (BPMS >= 80) & (BPMS <= 160)
    bpm = float(BPMS[pref][np.argmax(E[pref])])
    if bpm / 2 >= BPMS[0] and gm(bpm / 2) >= 1.7 * gm(bpm): bpm /= 2        # the fast grid is missing every other pulse: take the half
    contraste = gm(bpm) / float(np.median(E))                                     # pulse sharpness (measured: noise 1.3; voice alone 2.1; 34 real tracks 1.4 to 3.6)
    if contraste < 1.35:                                                          # only noise is refused: the contrast does not separate a voice from soft music
        sys.exit(f"no clear pulse (silence, continuous sound, noise or speech alone; contrast {contraste:.1f}): tempo cannot be estimated, pass --bpm if you know it")
    confiance = "élevée" if contraste >= 5 else "moyenne" if contraste >= 3.2 else "faible"
    if DUR < 10 and confiance != "faible": confiance = "faible"
    alternatives = [round(o, 1) for o in (bpm / 2, bpm * 2) if BPMS[0] <= o <= BPMS[-1] and gm(o) >= 0.65 * gm(bpm)]

# 2. refine tempo and phase over the whole track: the grid that best fits the onsets, to 0.01 BPM
#    (the comb above is good to within half a frame, i.e. several BPM near 200: the refinement window is proportional)
def score(b, ph):
    t = np.arange(ph, len(flux) - 1, FPS * 60 / b); return np.interp(t, fx, flux).sum() / len(t)
def meilleur(bs):
    best = (-1.0, bs[0], 0.0)
    for b in bs:
        for ph in np.arange(0, FPS * 60 / b, 0.25):
            s = score(b, ph)
            if s > best[0]: best = (s, b, ph)
    return best
if a.bpm:
    best = meilleur([bpm])
else:
    larg = max(1.5, 1.2 * bpm * bpm / (FPS * 60))
    best = meilleur(np.arange(bpm - larg, bpm + larg + 0.001, 0.1)); best = meilleur(np.arange(best[1] - 0.15, best[1] + 0.1501, 0.02))
    bpm = round(float(best[1]), 2)
period = FPS * 60 / bpm
beats = (np.arange(best[2], len(flux), period) + 1.5) / FPS   # flux[i] describes frame i+1 (+1), whose center is at +0.5 frame

# 3. downbeats: the position (0..mesure-1) where the low end is loudest
def lowat(t): i = int(t * FPS); return low_db[i:i + 3].mean() if i < len(low_db) else -120
pos_score = [np.mean([lowat(t) for t in beats[k::a.mesure]]) for k in range(a.mesure)]
k0 = int(np.argmax(pos_score))
bars = beats[k0::a.mesure]

# 4. energy per bar and sections (energy breaks of more than 3 dB between 2-bar blocks)
def seg_db(t0, t1):
    i0, i1 = int(t0 * FPS), int(t1 * FPS); return float(rms_db[i0:max(i1, i0 + 1)].mean())
bar_db = [seg_db(bars[i], bars[i + 1]) for i in range(len(bars) - 1)]
sections = []; start = 0.0; cur = None
blocks = [(bars[i], bars[min(i + 2, len(bars) - 1)], np.mean(bar_db[i:i + 2])) for i in range(0, len(bar_db) - 1, 2)]
for t0, t1, e in blocks:
    if cur is None: cur = e; continue
    if abs(e - cur) > 3.0:
        sections.append({"debut_s": round(start, 2), "fin_s": round(t0, 2), "energie_db": round(cur, 1)}); start = t0; cur = e
    else:
        cur = 0.7 * cur + 0.3 * e
sections.append({"debut_s": round(start, 2), "fin_s": round(DUR, 2), "energie_db": round(cur if cur is not None else -60, 1)})
med = np.median([s["energie_db"] for s in sections])
for i, s in enumerate(sections):
    d = s["fin_s"] - s["debut_s"]
    voisins = [sections[j]["energie_db"] for j in (i - 1, i + 1) if 0 <= j < len(sections)]
    if i == 0 and len(sections) > 1 and s["energie_db"] < sections[1]["energie_db"] - 2: s["role"] = "introduction"
    elif i == len(sections) - 1 and d < 8: s["role"] = "fin"
    elif len(voisins) == 2 and s["energie_db"] < min(voisins) - 4: s["role"] = "cassure"
    elif s["energie_db"] >= med + 1 or (voisins and s["energie_db"] >= max(voisins)): s["role"] = "temps fort"
    else: s["role"] = "corps"

# 5. peak moment: biggest energy rise (low end included) on a bar boundary, excluding the last 2 seconds
rise = []
for i in range(2, len(bar_db) - 2):
    if bars[i] > DUR - 4: break
    rise.append((np.mean(bar_db[i:i + 2]) - np.mean(bar_db[i - 2:i]) + 0.5 * (lowat(bars[i] + 0.1) - lowat(bars[i] - 0.4)), bars[i]))
moment_fort = round(float(max(rise)[1]), 2) if rise else None
# priority: the start of the first "temps fort" (high-energy) section after an intro (where the groove kicks in)
if len(sections) > 1 and sections[0].get("role") == "introduction" and sections[1].get("role") == "temps fort":
    moment_fort = sections[1]["debut_s"]

# 6. ending: start of the final decay and tail silence
tail_i = len(rms_db) - 1
while tail_i > 0 and rms_db[tail_i] < rms_db.max() - 45: tail_i -= 1
fin_son = tail_i / FPS
j = tail_i
while j > 0 and rms_db[j] < np.percentile(rms_db, 60) - 6: j -= 1
fin_decroissance = j / FPS

# 7. edit points: downbeats at the start of a section or every 8 bars, before the ending
raccords = sorted({round(float(t), 2) for t in bars[::8] if 4 < t < fin_decroissance - 4} |
                  {s["debut_s"] for s in sections if 4 < s["debut_s"] < fin_decroissance - 4})

# 8. loudness
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.musique, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
lufs = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r); peak = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)
fiche = {"fichier": os.path.basename(a.musique), "duree_s": round(DUR, 2), "tempo_bpm": round(bpm, 2), "temps_par_mesure": a.mesure,
         "mesure_s": round(60 / bpm * a.mesure, 3), "premier_temps_s": round(float(beats[0]), 3), "premier_temps_de_mesure_s": round(float(bars[0]), 3),
         "sections": sections, "moment_fort_s": moment_fort, "fin_decroissance_s": round(fin_decroissance, 2), "fin_du_son_s": round(fin_son, 2),
         "confiance_tempo": confiance, "tempo_alternatifs_bpm": alternatives, "points_de_raccord_s": raccords, "sonie_lufs": float(lufs[-1]) if lufs else None, "crete_dbtp": float(peak[-1]) if peak else None,
         "mesures_s": [round(float(t), 3) for t in bars]}
dest = a.sortie or os.path.dirname(os.path.abspath(a.musique)); os.makedirs(dest, exist_ok=True)
base = os.path.join(dest, os.path.splitext(os.path.basename(a.musique))[0])
json.dump(fiche, open(base + ".calage.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
mmss = lambda t: f"{int(t // 60)}:{t % 60:05.2f}".replace(".", ",")
md = [f"# Cue sheet: {fiche['fichier']}", "",
      f"- Duration: {mmss(DUR)} · tempo: {bpm:.1f} BPM · one bar ({a.mesure} beats) = {fiche['mesure_s']:.2f} s",
      f"- Tempo confidence: {confiance}" + (" (uncertain tempo: confirm by ear, or pass --bpm)" if confiance == "faible" else "") + (f"; the neighboring octave ({' or '.join(str(t) for t in alternatives)} BPM) is also plausible: confirm by ear" if alternatives else ""),
      f"- Loudness: {fiche['sonie_lufs']} LUFS · peak: {fiche['crete_dbtp']} dBFS",
      f"- Peak moment (time the reveal to it): {mmss(moment_fort) if moment_fort is not None else 'not found'}",
      f"- Ending: the decay starts around {mmss(fin_decroissance)}, the sound stops at {mmss(fin_son)}", "",
      "## Sections", "", "| Start | End | Energy (dB) | Role |", "|---|---|---|---|"]
md += [f"| {mmss(s['debut_s'])} | {mmss(s['fin_s'])} | {s['energie_db']} | {s['role']} |" for s in sections]
md += ["", "## Edit points (bar starts)", "", ", ".join(mmss(t) for t in raccords),
       "", "To shorten: cut on an edit point and jump (0.3 s crossfade) to a bar start one or two sections before the end, so you keep the track's real ending."]
open(base + ".calage.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md[:8]))
print("→", base + ".calage.md / .json")
