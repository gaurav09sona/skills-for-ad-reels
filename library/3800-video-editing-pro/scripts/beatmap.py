#!/usr/bin/env python3
"""
beatmap.py - beat-locked editing: a musical map of a song (beat grid, kicks, snares, hats, energy per beat,
intensity sections, drops, breaks) and generators that turn it into an edit: effects on the accents with an
intensity curve, impact SFX, and cut grids / montages whose cut density rises in the drops.
Standard library + ffmpeg only (librosa is used for the beat grid when it is installed).

  python beatmap.py analyze music.mp3 -o music.beatmap.json [--start 12 --length 60]
  python beatmap.py show music.beatmap.json                     # sections, drops, accents as a table
  python beatmap.py fx music.beatmap.json --preset pvp -o fx.json [--at 0 --offset 12 --from 0 --to 30]
        -> {"effects": [...], "sfx": [...]}: an effects track's items + audio events (paste or use "auto" in a job)
  python beatmap.py cuts music.beatmap.json --from 0 --to 30    # cut times: sparse in quiet parts, dense in drops
  python beatmap.py words music.beatmap.json "ONE VS FOUR | NO MERCY" -o story.words.json --from 1.7
        -> story captions on the beat for edits without speech (song lyrics: lyrics.py instead)
  python beatmap.py montage music.beatmap.json clips.json -o tracks.json [--preset pvp]
        clips.json: [{"file": "fight1.mp4", "in": 3.0, "out": 9.5, "hits": [4.1, 4.6, 5.2], "kill": 5.2, "combo": true}, ...]
        or  --hits clip.hits.json --clip clip.mp4 (combos found by hits.py become the long takes)
        -> a video track: combos as long takes at 1x with the kill on a strong beat, cuts between fights on the grid

Time bases: every time in the map is in the MUSIC FILE. In a job, a music event {start S, offset O} plays file time
t at timeline time S + t - O: pass --offset S-O (or let a job's effects "auto" item find the music event).
Map format: docs/beat-editing.md.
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
import beats as B  # noqa: E402

SR = 22050
HOP = 256                      # ~11.6 ms: precise enough to put a flash on the right frame at 60 fps
BANDS = {                      # name -> ffmpeg filter isolating it
    "kick": "lowpass=f=130,lowpass=f=130",
    "snare": "highpass=f=1200,lowpass=f=5000",
    "hat": "highpass=f=7000",
    "full": "anull",
}


def decode_band(path, flt, start, length):
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", str(start)]
    if length:
        cmd += ["-t", str(length)]
    cmd += ["-i", path, "-vn", "-af", "aformat=channel_layouts=mono," + flt, "-ar", str(SR), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    a = array.array("h")
    a.frombytes(raw[: len(raw) // 2 * 2])
    return a


def rms_db(x):
    n = len(x) // HOP
    out = []
    for i in range(n):
        seg = x[i * HOP:(i + 1) * HOP]
        s = 0
        for v in seg:
            s += v * v
        out.append(10 * math.log10(1e-3 + s / HOP / (32768.0 * 32768.0)))
    return out


def onsets(db, min_gap, k=1.5):
    """log-energy flux + adaptive threshold (local mean + k * local std over +-0.4 s) + peak picking.
    -> [(frame, strength 0..1)]"""
    n = len(db)
    flux = [0.0] + [max(0.0, db[i] - db[i - 1]) + 0.5 * max(0.0, db[i] - db[i - 2]) if i > 1 else 0.0 for i in range(1, n)]
    w = int(0.4 * SR / HOP)
    pref = [0.0]
    pref2 = [0.0]
    for v in flux:
        pref.append(pref[-1] + v); pref2.append(pref2[-1] + v * v)
    peaks = []
    gap = int(min_gap * SR / HOP)
    last = -gap
    for i in range(1, n - 1):
        lo, hi = max(0, i - w), min(n, i + w + 1)
        m = (pref[hi] - pref[lo]) / (hi - lo)
        sd = math.sqrt(max(0.0, (pref2[hi] - pref2[lo]) / (hi - lo) - m * m))
        if flux[i] > m + k * sd and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1] and flux[i] > 1.0:
            if i - last >= gap:
                peaks.append([i, flux[i]]); last = i
            elif flux[i] > peaks[-1][1]:
                peaks[-1] = [i, flux[i]]; last = i
    if not peaks:
        return []
    vals = sorted(p[1] for p in peaks)
    ref = vals[int(len(vals) * 0.95)] if len(vals) > 3 else vals[-1]
    return [(i, min(1.0, v / ref)) for i, v in peaks]


def pct(vals, q):
    s = sorted(vals)
    return s[min(len(s) - 1, max(0, int(q * (len(s) - 1))))] if s else 0.0


def analyze(path, start=0.0, length=0.0, engine="auto"):
    hop_s = HOP / float(SR)
    dbs = {b: rms_db(decode_band(path, f, start, length)) for b, f in BANDS.items()}
    n = min(len(v) for v in dbs.values())
    if n < 50:
        raise RuntimeError("could not decode enough audio from %s" % path)
    # --- beat grid (beats.py tracker, or librosa when installed)
    grid = None
    if engine in ("auto", "librosa"):
        try:
            import librosa
            y, sr = librosa.load(path, sr=SR, mono=True, offset=start, duration=length or None)
            bpm, fr = librosa.beat.beat_track(y=y, sr=sr, hop_length=512)
            bt = [float(t) + start for t in librosa.frames_to_time(fr, sr=sr, hop_length=512)]
            grid = (float(bpm[0] if hasattr(bpm, "__len__") else bpm), bt, "librosa")
        except Exception:
            grid = None
    if grid is None:
        x = B.decode(path, start, length)
        env = B.onset_envelope(x)
        bpm, lag = B.tempo(env, 70, 180)
        off = B.phase(env, lag)
        bh = B.HOP / float(B.SR)
        bt = [round(start + (off + k * lag) * bh, 4) for k in range(int((len(env) - off) / lag) + 1)]
        grid = (bpm, bt, "simple")
    bpm, beat_t, eng = grid
    # --- accents per band
    acc = {}
    for b, gap in (("kick", 0.12), ("snare", 0.12), ("hat", 0.06), ("full", 0.10)):
        acc[b] = [(round(start + i * hop_s, 4), round(s, 3)) for i, s in onsets(dbs[b][:n], gap)]
    # --- tempo check against the drum accents: the autocorrelation tracker can lock on a wrong tempo (e.g. 120.5
    # instead of 130 on half-time trap). Every BPM 70-180 (0.25 steps) and phase is scored by how much kick/snare
    # strength lands on its grid; the beats are rebuilt from the winner when it explains the drums clearly better.
    drums = [(t, s) for t, s in acc["kick"] if s > 0.3] + [(t, s) for t, s in acc["snare"] if s > 0.3]
    cands = []
    if len(drums) >= 8 and eng != "librosa":
        dur_s = n * hop_s
        top = sorted(drums, key=lambda x: -x[1])[:24]

        def score(b_, ph):
            per = 60.0 / b_
            tot = 0.0
            for t, s in drums:
                d = ((t - ph) / per) % 1.0
                d = min(d, 1 - d) * per
                tot += s * math.exp(-(d / 0.025) ** 2)
            return tot / math.sqrt(dur_s / per)
        best = {}
        b_ = 70.0
        while b_ <= 180.0:
            sc = max((score(b_, t), t) for t, _ in top)
            best[round(b_, 2)] = sc
            b_ += 0.25
        ranked = sorted(best.items(), key=lambda kv: -kv[1][0])
        for k, v in ranked:          # distinct candidates (> 2 BPM apart) for the confidence figure
            if all(abs(k - c["bpm"]) > 2 for c in cands):
                cands.append({"bpm": k, "score": round(v[0], 3)})
            if len(cands) >= 5:
                break
        old = max((score(bpm, t), t) for t, _ in top)
        nb, (ns, nph) = ranked[0]
        if ns > old[0] * 1.15 and abs(nb - bpm) > 0.5:
            per = 60.0 / nb
            # least-squares refinement of period + phase on the drum hits that sit on this grid (0.25 BPM steps -> exact)
            pts = []
            for t, s_ in drums:
                k = round((t - nph) / per)
                if abs(t - (nph + k * per)) < 0.035:
                    pts.append((k, t))
            if len(pts) >= 6:
                mk = sum(q[0] for q in pts) / float(len(pts)); mt = sum(q[1] for q in pts) / float(len(pts))
                sxx = sum((q[0] - mk) ** 2 for q in pts)
                if sxx > 0:
                    per = sum((q[0] - mk) * (q[1] - mt) for q in pts) / sxx
                    nph = mt - per * mk
                    nb = round(60.0 / per, 2)
            k0 = math.ceil((start - nph) / per)
            beat_t = [round(nph + k * per, 4) for k in range(k0, int((start + dur_s - nph) / per) + 1)]
            eng += "+drum-grid (%.2f -> %.2f BPM)" % (bpm, nb)
            bpm = nb
    conf = round(cands[0]["score"] / max(1e-6, cands[1]["score"]), 2) if len(cands) > 1 else None
    spb = 60.0 / bpm
    # kicks/snares need body in their band: drop weak ones relative to the band's loudness at that moment
    # --- energy per beat (full band, 0..1 between the 10th and 97th percentile) and low-band energy
    def mean_db(arr, t0, t1):
        i0, i1 = max(0, int((t0 - start) / hop_s)), min(n, int((t1 - start) / hop_s))
        if i1 <= i0:
            return arr[min(n - 1, max(0, i0))]
        return 10 * math.log10(sum(10 ** (arr[i] / 10.0) for i in range(i0, i1)) / (i1 - i0))
    def avg_db(arr, t0, t1):   # arithmetic mean of the dB values (a loud tail does not dominate like a power mean)
        i0, i1 = max(0, int((t0 - start) / hop_s)), min(n, int((t1 - start) / hop_s))
        return sum(arr[i0:i1]) / (i1 - i0) if i1 > i0 else arr[min(n - 1, max(0, i0))]
    ext = beat_t + [beat_t[-1] + spb] if beat_t else []
    e_full = [mean_db(dbs["full"], a, b) for a, b in zip(ext, ext[1:])]
    e_low = [mean_db(dbs["kick"], a, b) for a, b in zip(ext, ext[1:])]
    lo, hi = pct(e_full, 0.10), pct(e_full, 0.97)
    norm = [max(0.0, min(1.0, (v - lo) / max(1e-6, hi - lo))) for v in e_full]
    lo2, hi2 = pct(e_low, 0.10), pct(e_low, 0.97)
    norm_low = [max(0.0, min(1.0, (v - lo2) / max(1e-6, hi2 - lo2))) for v in e_low]
    # --- sections: bar-smoothed intensity -> low / mid / high, runs shorter than 2 bars merged
    sm = []
    for i in range(len(norm)):
        a, b = max(0, i - 2), min(len(norm), i + 2)
        sm.append(0.6 * sum(norm[a:b]) / (b - a) + 0.4 * sum(norm_low[a:b]) / (b - a))
    lv = ["high" if v > 0.62 else ("mid" if v > 0.36 else "low") for v in sm]
    sections = []
    for i, l in enumerate(lv):
        if sections and sections[-1]["level"] == l:
            sections[-1]["beats"] += 1
        else:
            sections.append({"level": l, "beat": i, "beats": 1})
    changed = True
    while changed and len(sections) > 1:
        changed = False
        for k, s in enumerate(sections):
            if s["beats"] < 8:
                j = k - 1 if k > 0 else k + 1
                sections[j]["beats"] += s["beats"]
                if j > k:
                    sections[j]["beat"] = s["beat"]
                sections.pop(k)
                changed = True
                break
        k = 1
        while k < len(sections):
            if sections[k]["level"] == sections[k - 1]["level"]:
                sections[k - 1]["beats"] += sections[k]["beats"]; sections.pop(k)
            else:
                k += 1
    for s in sections:
        s["start"] = ext[s["beat"]]
        s["end"] = ext[min(len(ext) - 1, s["beat"] + s["beats"])]
        s["energy"] = round(sum(sm[s["beat"]:s["beat"] + s["beats"]]) / max(1, s["beats"]), 3)
    # --- drops: low-band + full energy jump (next 2 bars vs previous 2 bars), into a mid/high section
    drops, breaks = [], []
    for i in range(8, len(sm) - 4):
        before = sum(sm[i - 8:i]) / 8.0
        after = sum(sm[i:i + 8]) / 8.0 if i + 8 <= len(sm) else sum(sm[i:]) / max(1, len(sm) - i)
        if after - before > 0.28 and after > 0.55:
            drops.append((i, after - before))
        if before - after > 0.3 and before > 0.55:
            breaks.append((i, before - after))

    def thin(lst, sep=16):
        out = []
        for i, v in sorted(lst, key=lambda x: -x[1]):
            if all(abs(i - j) >= sep for j, _ in out):
                out.append((i, v))
        return sorted(out)
    kick_t = [t for t, _ in acc["kick"]]

    kicks_s = acc["kick"]

    def snap(i):
        """the drop = the beat (within +-2 of the energy jump, which peaks a beat or two early) with the strongest kick,
        favouring a beat right after a near-silent gap (the classic pre-drop cut) and a loud-section start;
        the time is the kick itself when one sits within 70 ms of that beat"""
        best, bj = -1e9, i
        sec_starts = set(s["beat"] for s in sections if s["level"] != "low")
        # 1) the first beat that sits on the loud plateau (within 2.5 dB of the next two bars) while the beat before is
        #    clearly quieter: risers/swells climb for a beat or two before the drop, the drop is where they arrive
        for j in range(max(1, i - 3), min(len(beat_t) - 1, i + 7)):
            t = beat_t[j]
            here = avg_db(dbs["full"], t, t + spb / 2)        # the first half of the beat must already be loud
            plateau = avg_db(dbs["full"], t, t + 8 * spb)
            before = avg_db(dbs["full"], t - spb, t)
            if here >= plateau - 2.5 and before <= here - 4:
                near = [k for k, st in kicks_s if abs(k - t) < 0.07]
                return (min(near, key=lambda k: abs(k - t)) if near else t), j
        for j in range(max(1, i - 3), min(len(beat_t), i + 4)):
            t = beat_t[j]
            ks = [st for k, st in kicks_s if abs(k - t) < 0.07]
            gap = mean_db(dbs["full"], t - 0.3, t - 0.04) < mean_db(dbs["full"], t, t + 0.3) - 12
            lo_ = norm_low[max(0, j - 4):j] or [0.0]
            hi_ = norm_low[j:j + 4] or [0.0]
            full_lo = norm[max(0, j - 4):j] or [0.0]
            full_hi = norm[j:j + 4] or [0.0]
            contrast = (sum(hi_) / len(hi_) - sum(lo_) / len(lo_)) + (sum(full_hi) / len(full_hi) - sum(full_lo) / len(full_lo))
            sc = 1.5 * contrast + 0.5 * (max(ks) if ks else 0.0) + (0.4 if gap else 0.0) + (0.15 if j in sec_starts else 0.0)                 - 0.05 * abs(j - i)
            if sc > best:
                best, bj = sc, j
        t = beat_t[bj]
        near = [k for k, st in kicks_s if abs(k - t) < 0.07]
        return (min(near, key=lambda k: abs(k - t)) if near else t), bj
    drop_list = []
    for i, v in thin(drops):
        t, j = snap(i)
        drop_list.append({"t": round(t, 4), "beat": j, "jump": round(v, 3)})
    # one answer per event: a loud section that starts within 4 beats of a drop starts ON the drop
    for d_ in drop_list:
        for k, s_ in enumerate(sections):
            if s_["level"] != "low" and abs(s_["beat"] - d_["beat"]) <= 4 and k > 0:
                prev = sections[k - 1]
                prev["beats"] += d_["beat"] - s_["beat"]
                s_["beats"] -= d_["beat"] - s_["beat"]
                s_["beat"] = d_["beat"]
                s_["start"] = prev["end"] = round(d_["t"], 4)
    break_list = [{"t": round(beat_t[i], 4), "beat": i, "fall": round(v, 3)} for i, v in thin(breaks)]
    return {
        "file": os.path.basename(path), "start": start, "engine": eng, "bpm": round(bpm, 2), "beatSeconds": round(spb, 4),
        "tempoConfidence": conf, "tempoCandidates": cands,
        "beats": [round(t, 4) for t in beat_t], "downbeats": [round(t, 4) for t in beat_t[(drop_list[0]["beat"] % 4 if drop_list else 0)::4]],
        "energy": [round(v, 3) for v in sm], "sections": sections, "drops": drop_list, "breaks": break_list,
        "kicks": acc["kick"], "snares": acc["snare"], "hats": acc["hat"], "onsets": acc["full"],
        "duration": round(n * hop_s, 3),
    }


# ------------------------------------------------------------------ helpers on a map

def level_at(m, t):
    for s in m["sections"]:
        if s["start"] <= t < s["end"]:
            return s["level"]
    return "low"


def energy_at(m, t):
    bt = m["beats"]
    if not bt:
        return 0.5
    i = max(0, min(len(bt) - 1, int(round((t - bt[0]) / m["beatSeconds"]))))
    return m["energy"][min(i, len(m["energy"]) - 1)] if m["energy"] else 0.5


def in_drop_bar(m, t, bars=1):
    return any(0 <= t - d["t"] < bars * 4 * m["beatSeconds"] + 1e-3 for d in m["drops"])


# ------------------------------------------------------------------ FX presets

PRESETS = {
    # weights per section level, which accents trigger what, and the drop package
    "subtle": dict(desc="drops + downbeat pushes only (talking content, vlogs, product)",
                   level={"low": 0.0, "mid": 0.4, "high": 0.8}, downbeat="zoom-small", kick=None, snare=None,
                   drop=["flash-soft", "punch"], grade=None, drift=True, sfx_drop=["impact"], sfx_snare=None),
    "montage": dict(desc="gaming / sports montage: punches on downbeats, rgb on snares in high parts, big drops",
                    level={"low": 0.25, "mid": 0.6, "high": 1.0}, downbeat="punch", kick=None, snare="rgb",
                    drop=["flash", "punch", "shake", "rgb"], grade=None, drift=True, sfx_drop=["impact", "hit"],
                    sfx_snare=None, riser=True),
    "pvp": dict(desc="PvP / combo edit: long takes, every kick in high parts moves the frame, snares glitch/rgb, "
                     "drops flash + shake + colour change (hue cycles per section)",
                level={"low": 0.3, "mid": 0.65, "high": 1.0}, downbeat="punch", kick="shake-small", snare="rgb-glitch",
                drop=["flash", "punch", "shake", "glitch"], grade="cycle", drift=True, edge=True,
                sfx_drop=["impact", "boom"], sfx_snare="hit", riser=True),
    "trailer": dict(desc="trailer / server trailer: slow pushes, hits only on big accents, flash + boom on drops",
                    level={"low": 0.0, "mid": 0.35, "high": 0.8}, downbeat="push", kick=None, snare=None,
                    drop=["flash", "punch"], grade=None, drift=True, sfx_drop=["boom"], sfx_snare=None, riser=True),
    "kinetic": dict(desc="lyric / kinetic text videos: gentle beat pulses, no shake",
                    level={"low": 0.2, "mid": 0.5, "high": 0.8}, downbeat="pulse", kick=None, snare=None,
                    drop=["flash-soft", "punch"], grade=None, drift=False, sfx_drop=[], sfx_snare=None),
}
CYCLE = ["#00E5FF", "#3D7BFF", "#A23DFF", "#FF2DAA", "#FF3B30"]   # no yellow/green: on skin/grass they read as a sick cast


def gen_fx(m, preset="montage", t_from=None, t_to=None, offset=0.0, intensity=1.0, curve=None, sfx=True, max_per_beat=1,
           accents=False, skip=()):
    """map -> (effect items, sfx events) on the TIMELINE (file time + offset). Rules:
    - section level scales every effect (quiet parts stay calm, drops hit hardest), times `intensity` and an
      optional `curve` [[t, k], ...] (timeline seconds) for a hand-drawn build-up;
    - at most one accent effect per beat (+ the drop package), so effects never pile up into mush;
    - drops: package (flash/punch/shake/rgb/glitch), riser SFX into it, impact/boom on it;
    - colour accents (pvp) only with accents=True; `skip` [[t0, t1], ...] keeps ranges free (intro, kill grade, end card);
    - no static stretches: a slow drift zoom covers bars where nothing else happens (preset drift)."""
    P = PRESETS[preset]
    spb = m["beatSeconds"]
    lo = t_from if t_from is not None else -1e9
    hi = t_to if t_to is not None else 1e9
    T = lambda t: round(t + offset, 4)
    inside = lambda t: lo <= t + offset < hi and not any(float(a_) <= t + offset < float(b_) for a_, b_ in skip)

    def k_at(t):
        k = P["level"][level_at(m, t)] * intensity
        if curve:
            tt = t + offset
            pts = sorted(curve)
            if tt <= pts[0][0]:
                k *= pts[0][1]
            elif tt >= pts[-1][0]:
                k *= pts[-1][1]
            else:
                for (a, va), (b, vb) in zip(pts, pts[1:]):
                    if a <= tt <= b:
                        k *= va + (vb - va) * (tt - a) / max(1e-9, b - a)
                        break
        return k
    fx, sx, used = [], [], {}

    def beat_idx(t):
        return int(round((t - m["beats"][0]) / spb)) if m["beats"] else 0

    def put(t, items, big=False):
        bi = beat_idx(t)
        if not big and used.get(bi, 0) >= max_per_beat:
            return
        used[bi] = used.get(bi, 0) + 1
        fx.extend(items)
    for d in m["drops"]:
        t = d["t"]
        if not inside(t):
            continue
        k = max(0.8, k_at(t)) * 1.15
        pk = []
        for name in P["drop"]:
            if name == "flash":
                pk.append({"fx": "flash", "start": T(t), "length": 0.18, "intensity": min(1.0, 0.9 * k)})
            elif name == "flash-soft":
                pk.append({"fx": "flash", "start": T(t), "length": 0.25, "intensity": min(0.8, 0.5 * k)})
            elif name == "punch":
                pk.append({"fx": "zoom", "start": T(t), "length": min(0.45, spb), "from": 1 + 0.28 * k, "to": 1.0, "ease": "out"})
            elif name == "shake":
                pk.append({"fx": "shake", "start": T(t), "length": 0.5, "amp": 30 * k, "freq": 13, "decay": 6})
            elif name == "rgb":
                pk.append({"fx": "rgb-split", "start": T(t), "length": 0.3, "amount": 14 * k})
            elif name == "glitch":
                pk.append({"fx": "glitch", "start": T(t) + 0.02, "length": 0.12, "amount": 14 * k})
        put(t, pk, big=True)
        if sfx:
            for s in P.get("sfx_drop") or []:
                sx.append({"sfx": s, "start": T(t) - 0.01, "length": 3.0 if s == "boom" else 1.8, "gainDb": -7 if s != "hit" else -9})
            if P.get("riser"):
                rl = min(4 * spb * 2, 4.0)
                if inside(t - rl):
                    sx.append({"sfx": "riser", "start": T(t - rl), "length": rl, "gainDb": -12, "fadeOut": 0.05})
    if P.get("grade") == "cycle" and accents:
        # colour accents, never a wash that stays on: a tint for one bar from each drop / loud-section start (fading),
        # then the base grade returns; the colour changes from accent to accent
        starts = sorted(set([s["start"] for s in m["sections"] if s["level"] != "low"] + [d["t"] for d in m["drops"]]))
        for ci, a in enumerate(t for t in starts if inside(t)):
            fx.append({"fx": "tint", "start": T(a), "length": round(min(4 * spb, 2.0), 4), "color": CYCLE[ci % len(CYCLE)],
                       "amount": 0.5, "saturation": 0.9})
    if P.get("edge"):
        for d in m["drops"]:          # speed look only on the impact (half a bar), never held for a whole section
            if inside(d["t"]):
                fx.append({"fx": "edge-blur", "start": T(d["t"]), "length": round(2 * spb, 4), "amount": 0.7, "inner": 0.42})
    # downbeats, kicks, snares
    for i, t in enumerate(m["beats"]):
        if not inside(t) or in_drop_bar(m, t, 0.5):
            continue
        k = k_at(t)
        if k <= 0.05:
            continue
        if i % 4 == 0 and P.get("downbeat"):
            kind = P["downbeat"]
            if kind == "punch":
                put(t, [{"fx": "zoom", "start": T(t), "length": min(0.35, spb * 0.9), "from": 1 + 0.12 * k, "to": 1.0}])
            elif kind == "zoom-small":
                put(t, [{"fx": "zoom", "start": T(t), "length": min(0.4, spb), "from": 1 + 0.05 * k, "to": 1.0}])
            elif kind == "pulse":
                put(t, [{"fx": "zoom", "start": T(t), "length": spb * 0.8, "from": 1 + 0.04 * k, "to": 1.0},
                        {"fx": "exposure", "start": T(t), "length": spb * 0.6, "from": 0.35 * k, "to": 0}])
            elif kind == "push" and level_at(m, t) != "low":
                put(t, [{"fx": "zoom", "start": T(t), "length": 4 * spb, "from": 1.0, "to": 1 + 0.06 * k, "ease": "inout"}])
    if P.get("kick"):
        for t, st in m["kicks"]:
            if not inside(t) or in_drop_bar(m, t, 0.5) or level_at(m, t) != "high" or st < 0.45:
                continue
            k = k_at(t) * st
            put(t, [{"fx": "shake", "start": T(t), "length": 0.22, "amp": 10 + 10 * k, "freq": 16, "decay": 14}])
    if P.get("snare"):
        flip = 0
        for t, st in m["snares"]:
            if not inside(t) or in_drop_bar(m, t, 0.5) or level_at(m, t) == "low" or st < 0.5:
                continue
            k = k_at(t) * st
            if P["snare"] == "rgb" or (P["snare"] == "rgb-glitch" and flip % 2 == 0):
                put(t, [{"fx": "rgb-split", "start": T(t), "length": 0.16, "amount": 5 + 8 * k}])
            else:
                put(t, [{"fx": "glitch", "start": T(t), "length": 0.1, "amount": 8 + 8 * k}])
            flip += 1
            if sfx and P.get("sfx_snare") and level_at(m, t) == "high" and st > 0.8:
                sx.append({"sfx": P["sfx_snare"], "start": T(t), "length": 0.45, "gainDb": -14})
    if P.get("drift"):
        # no static stretches: bars with no effect get a slow 1.00 -> 1.03 push (alternating in/out)
        bar = 4 * spb
        for j, t in enumerate(m["beats"][::4]):
            if not inside(t):
                continue
            bi = beat_idx(t)
            if any(used.get(bi + q, 0) for q in range(4)):
                continue
            a, b = (1.0, 1.03) if j % 2 == 0 else (1.03, 1.0)
            fx.append({"fx": "zoom", "start": T(t), "length": round(bar, 4), "from": a, "to": b, "ease": "linear"})
    fx.sort(key=lambda x: x["start"])
    sx.sort(key=lambda x: x["start"])
    return fx, sx


# ------------------------------------------------------------------ cuts and montages

DENSITY = {  # beats per shot by section level (montage / pvp / trailer)
    "montage": {"low": 4, "mid": 2, "high": 1, "drop": 0.5},
    "pvp": {"low": 8, "mid": 4, "high": 2, "drop": 1},
    "trailer": {"low": 8, "mid": 4, "high": 2, "drop": 1},
    "subtle": {"low": 8, "mid": 8, "high": 4, "drop": 2},
    "kinetic": {"low": 8, "mid": 4, "high": 2, "drop": 2},
}


MIN_SHOT = {"low": 2.0, "mid": 1.2, "high": 0.75, "drop": 0.38}   # seconds; from the reference study (real cuts)


def cut_grid(m, t_from, t_to, preset="montage", offset=0.0):
    """cut times (timeline) from t_from to t_to: shot length follows the section level, halves in the first
    bar after a drop. Every cut is on a beat (or half-beat inside drops)."""
    dens = DENSITY.get(preset, DENSITY["montage"])
    spb = m["beatSeconds"]
    grid = []
    for t in m["beats"]:
        grid.append(t)
        grid.append(t + spb / 2)
    grid = sorted(g + offset for g in grid)
    out, t = [t_from], t_from
    while t < t_to - 1e-3:
        ft = t - offset
        key = "drop" if in_drop_bar(m, ft, 1) else level_at(m, ft)
        nb = dens[key]
        while nb * spb < MIN_SHOT[key] - 1e-3:   # fast tempos: double the beats per shot (a shot must stay readable)
            nb *= 2
        target = t + nb * spb
        nxt = min((g for g in grid if g > t + 0.2), key=lambda g: abs(g - target), default=t_to)
        t = min(nxt, t_to)
        out.append(round(t, 4))
    return out


def combo_clips(hits_json, file, pre=0.6, post=0.7, **extra):
    """a hits.py result -> montage clips: one long-take combo clip per detected combo (kill = last hit)"""
    import json as _j
    d = _j.load(open(hits_json, encoding="utf-8")) if isinstance(hits_json, str) else hits_json
    out = []
    for c in d.get("combos", []):
        out.append(dict({"file": file, "in": max(0.0, c["start"] - pre), "out": c["kill"] + post, "combo": True,
                         "hits": c["hits"], "kill": c["kill"]}, **extra))
    return out


def montage(m, clips, t_from, t_to, preset="montage", offset=0.0, fps=60):
    """clips -> video events, combo-centric:
    - a `combo` clip is a long take at 1x (never cut inside a fight); its `kill` (source s) lands on the strongest
      accent (drop > downbeat kick > kick) near where it would fall, and the take ends on the next beat after it;
    - other clips fill the cut grid between fights (density follows the section); a clip with `hit` / `hits` is
      offset so its hits land on accents inside the slot (best match over the allowed offsets);
    - clips: [{file, in, out, combo, hits, kill, hit, focus, hud, crop, backdrop, punch, name}] (see hits.py)."""
    cuts = cut_grid(m, t_from, t_to, preset, offset)
    acc = [(t + offset, s) for t, s in m["kicks"] if s > 0.4] + [(t + offset, 0.8 * s) for t, s in m["snares"] if s > 0.6]
    acc += [(d["t"] + offset, 3.0) for d in m["drops"]] + [(b + offset, 0.9) for b in m.get("downbeats", [])]
    acc.sort()
    beats_tl = [b + offset for b in m["beats"]]

    def score_hits(hs, shift, t0, t1):
        sc = 0.0
        for h in hs:
            x = h - shift
            if t0 <= x < t1:
                best = max([w * math.exp(-((x - a) / 0.045) ** 2) for a, w in acc if abs(a - x) < 0.2] or [0.0])
                sc += best
        return sc
    evs, ci, t, k = [], 0, t_from, 1
    while t < t_to - 1e-3 and clips:
        c = clips[ci % len(clips)]
        cin, cout = float(c.get("in", 0)), float(c.get("out", c.get("in", 0) + 4))
        hs = [float(h) for h in (c.get("hits") or ([c["hit"]] if c.get("hit") is not None else []))]
        off = cin
        if c.get("combo"):
            kill = float(c.get("kill", hs[-1] if hs else cout - 0.5))
            nominal = t + (kill - cin)
            cand = [(a, w) for a, w in acc if abs(a - nominal) <= 0.6 * m["beatSeconds"] * 2 and a > t + 0.2]
            target = max(cand, key=lambda aw: aw[1] - abs(aw[0] - nominal))[0] if cand else nominal
            off = max(0.0, kill - (target - t))
            after = cout - kill
            end = min((b for b in beats_tl if b >= target + max(0.3, after) - 1e-3), default=t_to)
            while k < len(cuts) and cuts[k] <= end - 1e-3:
                k += 1
        else:
            while k < len(cuts) and cuts[k] <= t + 0.2:      # after a long take: the next grid cut ahead
                k += 1
            end = cuts[k] if k < len(cuts) else t_to
            k += 1
            if hs:
                L_ = end - t
                best, bo = -1.0, cin
                o_ = cin
                while o_ + L_ <= cout + 1e-6:
                    sc = score_hits(hs, o_ - t, t, end)
                    if sc > best + 1e-6:
                        best, bo = sc, o_
                    o_ += 1.0 / fps
                off = bo
        end = min(end, t_to)
        L = round(end - t, 4)
        if off + L > cout + 0.01 and not c.get("loop") and not c.get("combo"):
            off = max(cin, cout - L)
        ev = {"file": c["file"], "start": round(t, 4), "length": L, "offset": round(off, 4), "fit": c.get("fit", "fill")}
        for key in ("focus", "punch", "hud", "crop", "backdrop", "name", "conform", "punches"):
            if key in c:
                ev[key] = c[key]
        if hs:      # impact punches on the hits that land inside the shot (event-relative)
            ev.setdefault("punches", [{"t": round(h - off, 3), "amount": 1.12, "decay": 0.22} for h in hs
                                      if 0 <= h - off < L][:8])
        evs.append(ev)
        t = end
        ci += 1
    return {"type": "video", "name": "MONTAGE (%s, beat-locked)" % preset, "events": evs}


def beat_words(m, text, t_from, every=1.0, offset=0.0, hold=1.0):
    """story text for edits without speech, laid on the beat grid: one word per `every` beats starting on the first
    beat at/after t_from (timeline); "|" starts a new caption line and leaves one beat of rest.
    -> words.json dict (timeline times, captions track offset 0)"""
    spb = m["beatSeconds"]
    grid = [b + offset for b in m["beats"]]
    grid += [grid[-1] + spb * k for k in range(1, 400)] if grid else []
    i = next((k for k, g in enumerate(grid) if g >= t_from - 1e-3), 0)
    out, line = [], 0
    for tok in text.replace("|", " | ").split():
        if tok == "|":
            line += 1
            i += max(1, int(round(every)))
            continue
        t = grid[min(i, len(grid) - 1)]
        out.append({"w": tok, "s": round(t, 3), "e": round(t + spb * every * hold * 0.95, 3), "line": line})
        i += max(1, int(round(every))) if every >= 1 else 1
    return {"words": out, "kind": "beat-words"}


# ------------------------------------------------------------------ CLI

def show(m):
    print("file %s  engine %s  BPM %.2f  beat %.3f s  beats %d  kicks %d  snares %d  hats %d" % (
        m["file"], m["engine"], m["bpm"], m["beatSeconds"], len(m["beats"]), len(m["kicks"]), len(m["snares"]), len(m["hats"])))
    print("sections:")
    for s in m["sections"]:
        print("  %7.2f - %7.2f  %-4s  energy %.2f  (%d beats)" % (s["start"], s["end"], s["level"], s["energy"], s["beats"]))
    if m.get("tempoCandidates"):
        print("tempo candidates: " + ", ".join("%.2f (%.2f)" % (c["bpm"], c["score"]) for c in m["tempoCandidates"]) +
              "   confidence %s (best / runner-up; < 1.1 = check by ear)" % m.get("tempoConfidence"))
    print("downbeats (bar grid anchored on the first drop): " + ", ".join("%.2f" % t for t in m["downbeats"][:8]) + " ...")
    print("drops:  " + ", ".join("%.2f" % d["t"] for d in m["drops"]))
    print("breaks: " + ", ".join("%.2f" % d["t"] for d in m["breaks"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze"); a.add_argument("music"); a.add_argument("-o", "--out")
    a.add_argument("--start", type=float, default=0.0); a.add_argument("--length", type=float, default=0.0)
    a.add_argument("--engine", choices=["auto", "simple", "librosa"], default="auto")
    s = sub.add_parser("show"); s.add_argument("map")
    f = sub.add_parser("fx"); f.add_argument("map"); f.add_argument("-o", "--out")
    f.add_argument("--preset", default="montage", choices=sorted(PRESETS))
    f.add_argument("--offset", type=float, default=0.0, help="timeline time of music-file t=0 (event start - event offset)")
    f.add_argument("--from", dest="t_from", type=float); f.add_argument("--to", dest="t_to", type=float)
    f.add_argument("--intensity", type=float, default=1.0); f.add_argument("--no-sfx", action="store_true")
    c = sub.add_parser("cuts"); c.add_argument("map"); c.add_argument("--from", dest="t_from", type=float, required=True)
    c.add_argument("--to", dest="t_to", type=float, required=True); c.add_argument("--preset", default="montage", choices=sorted(DENSITY))
    c.add_argument("--offset", type=float, default=0.0)
    mo = sub.add_parser("montage"); mo.add_argument("map"); mo.add_argument("clips"); mo.add_argument("-o", "--out", required=True)
    mo.add_argument("--from", dest="t_from", type=float, default=0.0); mo.add_argument("--to", dest="t_to", type=float)
    mo.add_argument("--preset", default="montage", choices=sorted(DENSITY)); mo.add_argument("--offset", type=float, default=0.0)
    bw = sub.add_parser("words", help="story text on the beat grid -> words.json for a captions track")
    bw.add_argument("map"); bw.add_argument("text", help='"ONE VS FOUR | NO MERCY"  (| = new line + one beat rest)')
    bw.add_argument("-o", "--out", required=True); bw.add_argument("--from", dest="t_from", type=float, default=0.0)
    bw.add_argument("--every", type=float, default=1.0, help="beats per word (default 1)")
    bw.add_argument("--offset", type=float, default=0.0)
    sub.add_parser("presets")
    a = ap.parse_args(argv)
    if a.cmd == "presets":
        for k, v in PRESETS.items():
            print("%-8s %s" % (k, v["desc"]))
        return 0
    if a.cmd == "analyze":
        m = analyze(a.music, a.start, a.length, a.engine)
        out = a.out or os.path.splitext(a.music)[0] + ".beatmap.json"
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(m, fh, indent=0)
        show(m)
        print("-> " + out)
        return 0
    m = json.load(open(a.map, encoding="utf-8"))
    if a.cmd == "show":
        show(m)
    elif a.cmd == "fx":
        fx, sx = gen_fx(m, a.preset, a.t_from, a.t_to, a.offset, a.intensity, sfx=not a.no_sfx)
        res = {"effects": fx, "sfx": sx}
        txt = json.dumps(res, indent=1)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(txt)
            print("%d effects, %d sfx -> %s" % (len(fx), len(sx), a.out))
        else:
            print(txt)
    elif a.cmd == "words":
        d = beat_words(m, a.text, a.t_from, a.every, a.offset)
        json.dump(d, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print("%d words on the beat grid -> %s" % (len(d["words"]), a.out))
    elif a.cmd == "cuts":
        print(json.dumps(cut_grid(m, a.t_from, a.t_to, a.preset, a.offset)))
    elif a.cmd == "montage":
        clips = []
        for c in json.load(open(a.clips, encoding="utf-8")):
            if c.get("hitsFile"):          # {"file": clip, "hitsFile": clip.hits.json} -> one long take per combo
                extra = {k: v for k, v in c.items() if k not in ("file", "hitsFile")}
                clips += combo_clips(os.path.join(os.path.dirname(os.path.abspath(a.clips)), c["hitsFile"]), c["file"], **extra)
            else:
                clips.append(c)
        tr = montage(m, clips, a.t_from, a.t_to if a.t_to is not None else a.t_from + 30, a.preset, a.offset)
        json.dump(tr, open(a.out, "w", encoding="utf-8"), indent=1)
        print("%d events -> %s" % (len(tr["events"]), a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
