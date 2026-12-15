#!/usr/bin/env python3
"""
beats.py - tempo + beat grid of a music file, to cut on the beat. Needs only ffmpeg (pure Python, no numpy).
Uses librosa if it happens to be installed (--engine librosa), otherwise a simple onset/autocorrelation tracker
that is reliable for music with a clear pulse (pop, EDM, trailer drums). Check the result by ear/eye.

Usage:
  python beats.py music.mp3                         # BPM, first beat, beat times
  python beats.py music.mp3 --json beats.json       # + downbeats every 4 beats, strongest onsets
  python beats.py music.mp3 --markers 4             # print a VegasBuild "markers" array, one per bar (4 beats)
  python beats.py music.mp3 --start 12 --length 30  # analyse only a section
"""
import argparse
import array
import json
import math
import subprocess
import sys

SR = 22050
HOP = 512  # ~23.2 ms


def decode(path, start, length):
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", str(start)]
    if length:
        cmd += ["-t", str(length)]
    cmd += ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    p = subprocess.run(cmd, capture_output=True)
    raw = p.stdout
    if not raw:
        # show why (Git-Bash/MSYS paths with [ ] or /e/... are not converted for ffmpeg: use E:/... or MSYS_NO_PATHCONV=1)
        sys.stderr.write("ffmpeg could not decode %r: %s\n" % (path, p.stderr.decode("utf-8", "replace").strip()[-400:]))
    a = array.array("h")
    a.frombytes(raw[: len(raw) // 2 * 2])
    return a


def onset_envelope(x):
    n = len(x) // HOP
    env, prev = [], None
    for i in range(n):
        seg = x[i * HOP:(i + 1) * HOP]
        e = math.log10(1e-9 + sum(v * v for v in seg) / HOP)
        env.append(0.0 if prev is None else max(0.0, e - prev))
        prev = e
    # remove local mean (adaptive threshold)
    w = 16
    out = []
    for i in range(n):
        lo, hi = max(0, i - w), min(n, i + w + 1)
        m = sum(env[lo:hi]) / (hi - lo)
        out.append(max(0.0, env[i] - m))
    return out


def tempo(env, lo_bpm, hi_bpm):
    fps = SR / HOP
    best, best_lag = -1, None
    scores = {}
    for lag in range(int(fps * 60 / hi_bpm), int(fps * 60 / lo_bpm) + 1):
        s = sum(env[i] * env[i + lag] for i in range(len(env) - lag)) / max(1, len(env) - lag)
        bpm = 60 * fps / lag
        s *= math.exp(-0.5 * (math.log2(bpm / 120.0) / 0.9) ** 2)  # mild preference around 120 BPM
        scores[lag] = s
        if s > best:
            best, best_lag = s, lag
    # parabolic refinement
    l = best_lag
    if l - 1 in scores and l + 1 in scores:
        a, b, c = scores[l - 1], scores[l], scores[l + 1]
        d = (a - 2 * b + c)
        if d:
            l = l + 0.5 * (a - c) / d
    return 60 * fps / l, l


def phase(env, lag):
    best, best_off = -1, 0
    for off in range(int(math.ceil(lag))):
        s, k = 0.0, 0
        while True:
            i = int(round(off + k * lag))
            if i >= len(env):
                break
            s += env[i]; k += 1
        if s > best:
            best, best_off = s, off
    return best_off


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--length", type=float, default=0)
    ap.add_argument("--min-bpm", type=float, default=60)
    ap.add_argument("--max-bpm", type=float, default=200)
    ap.add_argument("--engine", choices=["auto", "simple", "librosa"], default="auto")
    ap.add_argument("--json")
    ap.add_argument("--markers", type=int, default=0, help="print VegasBuild markers every N beats")
    a = ap.parse_args()

    engine = a.engine
    if engine in ("auto", "librosa"):
        try:
            import librosa  # noqa
            engine = "librosa"
        except ImportError:
            if engine == "librosa":
                sys.exit("librosa not installed")
            engine = "simple"
    if engine == "librosa":
        import librosa
        y, sr = librosa.load(a.file, sr=SR, mono=True, offset=a.start, duration=a.length or None)
        bpm, frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=HOP)
        beats = [float(t) + a.start for t in librosa.frames_to_time(frames, sr=sr, hop_length=HOP)]
        bpm = float(bpm[0] if hasattr(bpm, "__len__") else bpm)
        onsets = []
    else:
        x = decode(a.file, a.start, a.length)
        if not len(x):
            sys.exit("could not decode audio")
        env = onset_envelope(x)
        bpm, lag = tempo(env, a.min_bpm, a.max_bpm)
        off = phase(env, lag)
        hop_s = HOP / SR
        # refine: snap each predicted beat to the local onset peak, then least-squares fit period + offset
        pts = []
        k = 0
        while True:
            c = off + k * lag
            if c >= len(env):
                break
            lo, hi = max(0, int(c - lag / 4)), min(len(env), int(c + lag / 4) + 1)
            i = max(range(lo, hi), key=lambda j: env[j])
            if env[i] > 0:
                pts.append((k, i))
            k += 1
        if len(pts) >= 4:
            mk = sum(p[0] for p in pts) / len(pts); mi = sum(p[1] for p in pts) / len(pts)
            sxx = sum((p[0] - mk) ** 2 for p in pts)
            if sxx:
                lag = sum((p[0] - mk) * (p[1] - mi) for p in pts) / sxx
                off = mi - lag * mk
                while off - lag >= 0:
                    off -= lag
                bpm = 60 * SR / HOP / lag
        n = int((len(env) - off) / lag) + 1
        beats = [round(a.start + (off + k * lag) * hop_s, 3) for k in range(n)]
        top = sorted(range(len(env)), key=lambda i: env[i], reverse=True)[:32]
        onsets = sorted(round(a.start + i * hop_s, 3) for i in top)
    beat_len = 60.0 / bpm
    res = {"file": a.file, "engine": engine, "bpm": round(bpm, 2), "beatSeconds": round(beat_len, 4),
           "barSeconds": round(4 * beat_len, 4), "firstBeat": beats[0] if beats else None,
           "beats": beats, "downbeatsEvery4": beats[::4], "strongOnsets": onsets}
    print("engine %s  BPM %.2f  beat %.3f s  bar(4/4) %.3f s  first beat %.3f s  beats %d" %
          (engine, bpm, beat_len, 4 * beat_len, res["firstBeat"] or 0, len(beats)))
    if a.markers:
        mk = [{"t": t, "label": "bar %d" % (i + 1)} for i, t in enumerate(beats[::a.markers])]
        print(json.dumps({"markers": mk}))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
