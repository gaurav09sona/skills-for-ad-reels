#!/usr/bin/env python3
"""UMD cue map: beat/onset/section CANDIDATES from audio, with an image the agent must open.

Candidates are not truth. Downbeats are ASSUMED (every Nth beat from the first detected beat) because
librosa has no downbeat tracker; they are written with confidence <= 0.3. Verify load-bearing cues by
listening or by a human, then set source to "human-verified" in the cue map.

usage: cue_map.py <audio> --out cues.json --png wave.png [--meter 4]
exit codes: 0 ok, 2 missing dependency, 1 other error
"""
import argparse
import json
import sys

try:
    import librosa
    import numpy as np
except ImportError as e:
    sys.stderr.write("cue_map.py needs the 'librosa' package (pip install librosa matplotlib soundfile): %s\n" % e)
    sys.exit(2)

HOP = 512  # one hop length everywhere; mixing hop lengths is a known tempo-estimation bug


def fit_grid(y, sr):
    """Best even grid over two views of the track: kick and bass only, and the full spectrum. The clearer one wins."""
    fits = [f for f in (fit_band(y, sr, 1, 11), fit_band(y, sr, 1, 400)) if f]
    return max(fits, key=lambda f: f[2]) if fits else None


def fit_band(y, sr, lo_bin, hi_bin):
    """Fit an even beat grid to the attacks in one band. Returns (bpm, first beat, strength, candidates).

    A beat tracker guesses one tempo and can be well off. Here every tempo from 60 to 200 is tried at every phase, and
    scored by how far the attacks on its grid stand above the average. Strength near 0: no steady pulse.
    """
    hop = 128
    low = np.abs(librosa.stft(y, n_fft=1024, hop_length=hop))[lo_bin:hi_bin] ** 2
    db = librosa.power_to_db(low, ref=np.max, top_db=60)
    env = np.maximum(0.0, np.diff(db, axis=1)).mean(axis=0)
    if len(env) < 50 or env.std() < 1e-6:
        return None
    env = np.minimum(env, np.percentile(env, 99.5))
    wide = np.maximum.reduce([env, np.roll(env, 1), np.roll(env, -1), np.roll(env, 2), np.roll(env, -2)])  # about 12 ms either way
    z = (wide - wide.mean()) / (wide.std() + 1e-9)
    rate = sr / hop
    n = len(z)

    def score(bpm):
        period = 60.0 / bpm * rate
        phases = np.arange(0, period, 2.0)
        k = np.arange(int((n - 1 - period) // period) + 1)
        if len(k) < 6:
            return -1.0, 0.0
        s = z[np.round(phases[:, None] + k[None, :] * period).astype(int)].mean(axis=1)
        i = int(np.argmax(s))
        return float(s[i]), float(phases[i])

    coarse = [(score(b)[0], b) for b in np.arange(60, 200.01, 0.25)]
    tops = []
    for s, b in sorted(coarse, reverse=True):
        if all(abs(b - t[1]) > 2 for t in tops):
            tops.append((s, b))
        if len(tops) == 6:
            break
    fine = []
    for _, b in tops:
        s, bb = max((score(x)[0], x) for x in np.arange(b - 0.3, b + 0.301, 0.02))
        fine.append((s, float(bb)))
    fine.sort(reverse=True)
    best = fine[0]
    bpm, strength = best[1], best[0]
    # a half-time kick fits at half speed; count it at the usual speed, on the same attacks
    while bpm < 85:
        bpm *= 2
    phase = score(bpm)[1] if bpm == best[1] else score(best[1])[1]
    period = 60.0 / bpm * rate
    phase -= np.floor(phase / period) * period
    # straighten: a line through the attacks nearest each grid beat removes the last tenth of a percent
    for _ in range(3):
        k = np.arange(int((n - 1 - phase) // period) + 1)
        at, kk, w = [], [], []
        for i in k:
            c = int(round(phase + i * period))
            lo, hi = max(0, c - 4), min(n, c + 5)
            j = lo + int(np.argmax(env[lo:hi]))
            if env[j] > env.mean() + env.std():
                at.append(j); kk.append(i); w.append(env[j])
        if len(at) < 8:
            break
        period, phase = np.polyfit(kk, at, 1, w=w)
        bpm = 60.0 * rate / period
    phase = max(0.0, phase)
    return float(bpm), phase / rate + 512 / sr, strength, [{"bpm": round(b, 2), "strength": round(s, 2)} for s, b in fine[:4]]


def build(path, meter):
    y, sr = librosa.load(path, sr=22050, mono=True)
    duration = float(len(y) / sr)
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP)
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=env, sr=sr, hop_length=HOP)
    tempo = float(np.atleast_1d(tempo)[0])
    grid = fit_grid(y, sr)
    steady = grid is not None and grid[2] >= 1.0  # weak fits fall back to the tracker (starting value)
    info = {"method": "tracker", "trackerBpm": round(tempo, 2), "candidates": grid[3] if grid else []}
    peak = float(env.max()) or 1.0
    beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=HOP)
    cues = []
    if steady:
        tempo = grid[0]
        step = 60.0 / tempo
        beat_times = np.arange(grid[1], duration, step)
        beat_frames = np.minimum(librosa.time_to_frames(beat_times, sr=sr, hop_length=HOP), len(env) - 1)
        info.update({"method": "grid", "firstBeat": round(float(grid[1]), 3), "strength": round(grid[2], 2)})
    for f, t in zip(beat_frames, beat_times):
        cues.append({"t": round(float(t), 3), "role": "beat", "confidence": round(min(0.8, float(env[min(f, len(env) - 1)]) / peak), 2), "source": "tool"})
    for i, t in enumerate(beat_times):
        if i % meter == 0:
            cues.append({"t": round(float(t), 3), "role": "downbeat", "confidence": 0.2, "source": "tool"})
    on_frames = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=HOP)
    for f in on_frames:
        cues.append({"t": round(float(librosa.frames_to_time(f, sr=sr, hop_length=HOP)), 3), "role": "onset", "confidence": round(min(0.8, float(env[min(f, len(env) - 1)]) / peak), 2), "source": "tool"})
    k = int(max(2, min(8, round(duration / 20)))) if duration > 6 else 2
    try:
        mfcc = librosa.feature.mfcc(y=y, sr=sr, hop_length=HOP)
        bounds = librosa.segment.agglomerative(mfcc, k)
        for f in bounds[1:]:
            cues.append({"t": round(float(librosa.frames_to_time(f, sr=sr, hop_length=HOP)), 3), "role": "section", "confidence": 0.3, "source": "tool"})
    except Exception:
        pass  # sections are optional candidates
    cues.sort(key=lambda c: (c["t"], c["role"]))
    how = ("tempo and beats from an even grid fitted to the attacks (the beat tracker said %.1f)" % info["trackerBpm"]
           if steady else "tempo from librosa beat_track, no steady pulse was found")
    note = (how + "; downbeats are assumed: every %d-th beat counted from the first detected beat "
            "(librosa has no downbeat tracker), so confidence is capped at 0.3. Confirm by listening." % meter)
    return y, sr, duration, tempo, cues, note, info


def plot(y, sr, cues, png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(14, 6), sharex=True)
    t = np.arange(len(y)) / sr
    step = max(1, len(y) // 20000)
    a1.plot(t[::step], y[::step], linewidth=0.5, color="#222")
    S = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=sr, hop_length=HOP), ref=np.max)
    a2.imshow(S, aspect="auto", origin="lower", extent=[0, len(y) / sr, 0, sr / 2], cmap="magma")
    style = {"beat": ("#2a9d8f", 0.5, "-"), "downbeat": ("#e63946", 1.6, "-"), "onset": ("#f4a261", 0.4, ":"), "section": ("#ffffff", 1.4, "--")}
    for c in cues:
        col, lw, ls = style[c["role"]]
        for ax in (a1, a2):
            ax.axvline(c["t"], color=col, linewidth=lw, linestyle=ls, alpha=0.8)
    a1.set_title("waveform  |  green=beat  red=assumed downbeat  orange=onset  white dashed=section")
    a2.set_xlabel("seconds")
    fig.tight_layout()
    fig.savefig(png, dpi=110)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--out", required=True)
    ap.add_argument("--png", required=True)
    ap.add_argument("--meter", type=int, default=4)
    a = ap.parse_args()
    try:
        import matplotlib  # noqa: F401
    except ImportError as e:
        sys.stderr.write("cue_map.py needs the 'matplotlib' package for the image: %s\n" % e)
        sys.exit(2)
    try:
        y, sr, duration, tempo, cues, note, info = build(a.audio, a.meter)
        with open(a.out, "w") as f:
            json.dump({"source": a.audio, "duration": round(duration, 3), "tempoBpm": round(tempo, 2), "tempoNote": note, "tempo": info, "cues": cues}, f, indent=2)
        plot(y, sr, cues, a.png)
    except Exception as e:  # noqa: BLE001
        sys.stderr.write("cue_map.py failed: %s\n" % e)
        sys.exit(1)


if __name__ == "__main__":
    main()
