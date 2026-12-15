"""Beat analysis for the maxx toolkit (librosa, ISC). Run through `toolkit.mjs beats …` (the cache venv).

  beats.py grid <audio> [--out grid.json]       tempo, phase, downbeats, sections and their energy
  beats.py check <score.wav> <timeline.json>    does the edit land on the score? (render.mjs --score writes both)
  beats.py prep <in> <out.wav> <max_s>          a sound effect made ready for the score (toolkit.mjs sfx take)

Prints a few lines; the full grid goes to --out. Times are seconds of the audio.
Method after video-shotcraft's music-beat-sync.md: fit a straight line through librosa's beat
times (its tempo scalar can be off 2%+), check half/double tempo against the kick, then phase
the bar on the kick.
"""
import json
import sys

import numpy as np
import librosa
from scipy.signal import butter, sosfilt

FPS = 60
TIGHT, LOOSE = 0.050, 0.100  # 3 and 6 frames at 60 fps


def band_onsets(y, sr, lo, hi):
    sos = butter(4, [lo, min(hi, sr / 2 - 1)], btype="band", fs=sr, output="sos")
    env = librosa.onset.onset_strength(y=sosfilt(sos, y), sr=sr)
    return env, librosa.times_like(env, sr=sr)


def fit_grid(beats):
    i = np.arange(len(beats))
    (T, t0), *_ = np.linalg.lstsq(np.vstack([i, np.ones_like(i)]).T, beats, rcond=None)
    res = beats - (t0 + i * T)
    return T, t0, float(np.abs(res).max())


def kick_score(T, t0, kenv, ktimes, dur):
    """Share of kick energy that sits on the grid (vs between beats)."""
    grid = np.arange(t0 % T, dur, T)
    on = np.interp(grid, ktimes, kenv).sum()
    off = np.interp(grid + T / 2, ktimes, kenv).sum()
    return on / max(on + off, 1e-9)


def grid(path):
    y, sr = librosa.load(path, sr=None, mono=True)
    dur = len(y) / sr
    _, beats = librosa.beat.beat_track(y=y, sr=sr, tightness=400, units="time")
    if len(beats) < 8:
        raise SystemExit(f"only {len(beats)} beats found in {path}: too short or no pulse")
    T, t0, resid = fit_grid(beats)
    kenv, ktimes = band_onsets(y, sr, 40, 160)
    # half / double tempo: keep the candidate where the kick lands on the beat most
    cands = [(kick_score(T * m, t0, kenv, ktimes, dur), T * m) for m in (0.5, 1, 2) if 50 <= 60 / (T * m) <= 200]
    _, T = max(cands)
    bpm = 60 / T
    beat_times = np.arange(t0 % T, dur, T)
    # bar phase: the beat (of 4) carrying the most kick is the downbeat
    k = [np.interp(beat_times[p::4], ktimes, kenv).sum() for p in range(4)]
    phase = int(np.argmax(k))
    downbeats = beat_times[phase::4]
    # sections from beat-synchronous timbre + harmony, 3–6 of them
    frames = librosa.time_to_frames(beat_times, sr=sr)
    feat = np.vstack([librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), librosa.feature.chroma_cqt(y=y, sr=sr)])
    sync = librosa.util.sync(feat, frames)
    n = int(np.clip(round(dur / 8), 3, 6))
    bounds = librosa.segment.agglomerative(sync, min(n, sync.shape[1] - 1))
    btimes = [float(beat_times[min(b, len(beat_times) - 1)]) for b in bounds] + [dur]
    rms = librosa.feature.rms(y=y)[0]
    rtimes = librosa.times_like(rms, sr=sr)
    peak = rms.max() or 1
    sections = [{"from": round(a, 3), "to": round(b, 3), "energy": round(float(rms[(rtimes >= a) & (rtimes < b)].mean() / peak), 2)}
                for a, b in zip(btimes[:-1], btimes[1:]) if b - a > 0.2]
    return {
        "bpm": round(bpm, 2), "beat": round(T, 5), "t0": round(float(t0 % T), 4), "residual_ms": round(resid * 1000),
        "duration": round(dur, 3), "beats": [round(float(b), 3) for b in beat_times],
        "downbeats": [round(float(b), 3) for b in downbeats], "sections": sections,
    }


def nearest(x, arr):
    arr = np.asarray(arr)
    j = int(np.argmin(np.abs(arr - x)))
    return float(arr[j]), j


def check(score, timeline):
    tl = json.load(open(timeline))
    if tl.get("bpm"):  # our own score: its grid is exact (bars from 0), no need to guess it
        T = 60 / tl["bpm"]
        beats = list(np.arange(0, tl["END"] + T, T))
        downs = beats[::4]
        print(f"score: {tl['bpm']} BPM (from the score), {len(downs)} bars")
    else:
        g = grid(score)
        beats, downs = g["beats"], g["downbeats"]
        print(f"score: {g['bpm']} BPM (measured, fit ±{g['residual_ms']} ms), {len(downs)} bars")
    out, bad = [], 0
    events = []
    for s in tl["scenes"][1:]:
        events.append((s["at"], f"cut into {s['id']}", beats, "beat"))
        if s.get("lift"):  # the differentiator lands harder on a bar; a note, since moving it costs a scene length
            b, _ = nearest(s["at"], downs)
            if abs(s["at"] - b) > TIGHT and abs(s["at"] - nearest(s["at"], beats)[0]) <= TIGHT:
                near = sorted(downs, key=lambda x: abs(x - s["at"]))[:2]
                out.append(f"  note: the lift cut into {s['id']} at {s['at']:.2f}s is on a beat, not a downbeat (bars at {', '.join(f'{x:.2f}' for x in sorted(near))}). Move it there only if both scenes' lengths allow")
    for t, kind in tl.get("cues", []):
        events.append((t, f"cue {kind}", beats, "beat"))
    for t, what, grid_, name in sorted(events):
        b, j = nearest(t, grid_)
        d = t - b
        if abs(d) <= TIGHT:
            continue
        bad += 1
        tag = "loose" if abs(d) <= LOOSE else "off"
        out.append(f"  {tag}: {what} at {t:.2f}s is {d * 1000:+.0f} ms ({d * FPS:+.1f} f) from the {name} at {b:.2f}s. Fix: move it to {b:.2f}")
    # What is actually heard: the strongest onset within 150 ms of each cut should be on the cut
    # (a recorded whoosh with a late swell, or a synth hit pushed off by a long attack, shows here).
    y, sr = librosa.load(score, sr=None, mono=True)
    env = librosa.onset.onset_strength(y=y, sr=sr)
    times = librosa.times_like(env, sr=sr)
    for s in tl["scenes"][1:]:
        if s.get("wipe") == "glide":  # a glide is silent by design: the music carries it
            continue
        w = (times > s["at"] - 0.15) & (times < s["at"] + 0.15)
        if w.any():
            hit = float(times[w][np.argmax(env[w])])
            if abs(hit - s["at"]) > TIGHT:
                bad += 1
                out.append(f"  heard: the cut into {s['id']} at {s['at']:.2f}s sounds at {hit:.2f}s ({(hit - s['at']) * 1000:+.0f} ms). Fix: shift that sound, or its sample's hit")
    print("\n".join(out) if out else "  clean: every cut and cue is within 3 frames of the beat, and sounds on it")
    if out and not bad:
        print("  (notes only: every cut and cue is on the beat)")
    return bad


def prep(src, dst, max_s):
    """Trim the lead-in, cap the length, fade the tail, peak at -0.1 dBFS, 48 kHz mono 16-bit.
    Prints {dur, hit}: hit = seconds to the loudest moment (a whoosh's swell), so the score can
    land it on the cut."""
    import soundfile as sf
    y, sr = librosa.load(src, sr=48000, mono=True)
    _, (a, b) = librosa.effects.trim(y, top_db=40)
    y = y[a:b][: int(max_s * 48000)]
    if len(y) < 480:
        raise SystemExit(f"{src}: nothing left after trimming silence")
    fade = min(len(y) // 4, int(0.03 * 48000))
    y[-fade:] *= np.linspace(1, 0, fade)
    y = y / (np.abs(y).max() or 1) * 0.989
    env = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    hit = float(librosa.frames_to_time(int(np.argmax(env)), sr=48000, hop_length=256))
    sf.write(dst, y, 48000, subtype="PCM_16")
    print(json.dumps({"dur": round(len(y) / 48000, 3), "hit": round(hit, 3)}))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("grid", "check", "prep"):
        print(__doc__)
        sys.exit(1)
    if a[0] == "grid":
        r = grid(a[1])
        if "--out" in a:
            json.dump(r, open(a[a.index("--out") + 1], "w"))
        print(f"{r['bpm']} BPM (beat {r['beat']}s, first {r['t0']}s, fit ±{r['residual_ms']} ms{' — tempo drifts: fit per section' if r['residual_ms'] > 15 else ''}), {len(r['downbeats'])} bars, {r['duration']}s")
        print("sections: " + " · ".join(f"{s['from']:.1f}–{s['to']:.1f}s e{s['energy']}" for s in r["sections"]))
    elif a[0] == "prep":
        prep(a[1], a[2], float(a[3]))
    else:
        check(a[1], a[2])
