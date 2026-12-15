#!/usr/bin/env python3
"""
hits.py - find the hits / combos / kills in a gameplay capture, so a montage can put them on the beat.
Standard library + ffmpeg. Two detectors, combined by default:
  audio: sharp onsets of the game's own sound (hurt / hit sounds) - the most reliable when the capture has audio
  video: spikes in the centre of the frame (damage tint = strongly red pixels, flashes, sudden motion)

  python hits.py clip.mp4 -o clip.hits.json            # hits [[t, strength]], combos [{start, end, hits, kill}]
  python hits.py clip.mp4 --mode video --box 0.3 0.15 0.4 0.7 --red 0   # no red cue (red armour) -> motion/flash only
  python hits.py clip.mp4 --show                        # print the timeline

Combos = hits closer than --gap s (default 1.0); the kill = the last hit of a combo (or the strongest).
Use them in `beatmap.py montage` (clips with "hits" / "hitsFile") or as `sync: {src: <hit>, at: <beat>}` by hand.
Check the result by eye: menus, inventory screens and explosions also spike.
"""
import argparse
import array
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def audio_hits(path, start=0.0, length=0.0):
    import beatmap as B
    try:
        x = B.decode_band(path, "highpass=f=300", start, length)
    except Exception:
        return []
    if len(x) < B.SR:
        return []
    db = B.rms_db(x)
    if max(db) < -60:
        return []                       # silent / no audio stream
    hop = B.HOP / float(B.SR)
    return [(round(start + i * hop, 3), s) for i, s in B.onsets(db, 0.12, k=2.0)]


def video_hits(path, start=0.0, length=0.0, box=(0.3, 0.15, 0.4, 0.7), fps=60.0, red=1.0, motion=1.0, flash=1.0):
    bw, bh = 64, 60
    cmd = ["ffmpeg", "-v", "error", "-threads", "2"]
    if start:
        cmd += ["-ss", str(start)]
    if length:
        cmd += ["-t", str(length)]
    x, y, w, h = box
    cmd += ["-i", path, "-an", "-vf", "fps=%s,crop=iw*%s:ih*%s:iw*%s:ih*%s,scale=%d:%d:flags=area,format=rgb24" % (
        fps, w, h, x, y, bw, bh), "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (bw * bh * 3)
    if n < 10:
        return []
    size = bw * bh * 3
    reds, lum, mot = [], [], []
    prev = None
    for k in range(n):
        f = raw[k * size:(k + 1) * size]
        r_ = f[0::3]; g_ = f[1::3]; b_ = f[2::3]
        reds.append(sum(1 for a, b, c in zip(r_, g_, b_) if a > 150 and b < 90 and c < 90))
        lum.append(sum(g_) / float(len(g_)))
        if prev is not None:
            mot.append(sum(abs(a - b) for a, b in zip(g_[::3], prev[::3])) / float(len(g_) // 3))
        else:
            mot.append(0.0)
        prev = g_

    def rises(v):
        d = [0.0] + [max(0.0, v[i] - v[i - 1]) for i in range(1, len(v))]
        s = sorted(d)
        ref = s[int(len(s) * 0.97)] or 1.0
        return [min(2.0, x / ref) for x in d]
    sc = [red * a + flash * b + motion * 0.6 * c for a, b, c in zip(rises(reds), rises(lum), rises(mot))]
    s_ = sorted(sc)
    thr = max(0.8, s_[int(len(s_) * 0.95)])
    gap = int(0.15 * fps)
    out, last = [], -gap
    for i in range(1, n - 1):
        if sc[i] > thr and sc[i] >= sc[i - 1] and sc[i] >= sc[i + 1]:
            if i - last >= gap:
                out.append([i, sc[i]]); last = i
            elif sc[i] > out[-1][1]:
                out[-1] = [i, sc[i]]; last = i
    mx = max([v for _, v in out] or [1.0])
    return [(round(start + i / fps, 3), round(v / mx, 3)) for i, v in out]


def merge(a_hits, v_hits, tol=0.12):
    """audio and video hits that agree reinforce each other; lone ones are kept weaker"""
    out = []
    used = set()
    for t, s in a_hits:
        near = [j for j, (tv, sv) in enumerate(v_hits) if abs(tv - t) <= tol and j not in used]
        if near:
            used.add(near[0])
            out.append((t, min(1.0, 0.6 * s + 0.6 * v_hits[near[0]][1])))
        else:
            out.append((t, 0.7 * s))
    out += [(t, 0.6 * s) for j, (t, s) in enumerate(v_hits) if j not in used]
    return sorted(out)


def combos(hits, gap=1.0, min_hits=2):
    out, cur = [], []
    for t, s in hits:
        if cur and t - cur[-1][0] > gap:
            if len(cur) >= min_hits:
                out.append(cur)
            cur = []
        cur.append((t, s))
    if len(cur) >= min_hits:
        out.append(cur)
    return [{"start": c[0][0], "end": c[-1][0], "hits": [t for t, _ in c], "kill": c[-1][0],
             "strongest": max(c, key=lambda x: x[1])[0]} for c in out]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip")
    ap.add_argument("-o", "--out")
    ap.add_argument("--mode", choices=["auto", "audio", "video"], default="auto")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--length", type=float, default=0.0)
    ap.add_argument("--box", nargs=4, type=float, default=[0.3, 0.15, 0.4, 0.7], help="x y w h fractions watched by video mode")
    ap.add_argument("--fps", type=float, default=60.0)
    ap.add_argument("--red", type=float, default=1.0, help="weight of the red damage-tint cue (0 when the targets are red anyway)")
    ap.add_argument("--min-strength", type=float, default=0.25)
    ap.add_argument("--gap", type=float, default=1.0, help="max seconds between hits of one combo")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args(argv)
    ah = audio_hits(a.clip, a.start, a.length) if a.mode in ("auto", "audio") else []
    vh = video_hits(a.clip, a.start, a.length, tuple(a.box), a.fps, a.red) if a.mode in ("auto", "video") else []
    hits = merge(ah, vh) if (ah and vh) else (ah or vh)
    hits = [(t, round(s, 3)) for t, s in hits if s >= a.min_strength]
    res = {"clip": os.path.basename(a.clip), "mode": a.mode, "sources": {"audio": len(ah), "video": len(vh)},
           "hits": hits, "combos": combos(hits, a.gap)}
    if a.out:
        json.dump(res, open(a.out, "w", encoding="utf-8"), indent=0)
    print("%s: %d hits (%d audio, %d video), %d combos" % (res["clip"], len(hits), len(ah), len(vh), len(res["combos"])))
    if a.show or not a.out:
        print("hits: " + " ".join("%.2f" % t for t, _ in hits))
        for c in res["combos"]:
            print("combo %.2f-%.2f  %d hits  kill %.2f" % (c["start"], c["end"], len(c["hits"]), c["kill"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
