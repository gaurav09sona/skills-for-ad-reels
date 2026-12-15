#!/usr/bin/env python3
"""
refine_edges.py — snap each word's start/end to the ACTUAL acoustic edge, fixing the
"cuts off a tad of the word" symptom that no model/ensemble removes on its own.

Forced aligners (wav2vec2 / any CTC) put boundaries slightly INSIDE the word (peaky CTC
spike), and asymmetrically (onsets clipped more than offsets). This refines each boundary
against the audio's energy/zero-crossing envelope, with phone-class guards:
  - word-final FRICATIVE/affricate (s z f v sh ch th x): long quiet high-ZCR tail the CTC
    spike misses -> allow the END to EXTEND outward to the energy/ZCR decay.
  - word-initial VOICELESS STOP (p t k c q): silent closure before the burst -> PROTECT the
    start (never snap inward onto the burst; only allow earlier) so the consonant isn't cut.
  - no clear edge in the window (connected speech) -> keep the aligned edge + asymmetric pad.
Asymmetric residual pad (start earlier than end-extend) matches the measured onset>offset bias.

  <venv>/bin/python refine_edges.py WORDS.json AUDIO.wav OUT.json

Runs anywhere with numpy + ffmpeg (no librosa / no g2p). Preserves any extra word keys.
"""
import sys, json, subprocess
import numpy as np

SR        = 16000
HOP       = 0.0025          # 2.5 ms
WIN       = 0.010           # 10 ms RMS window
SEARCH    = 0.060           # +/- search window around the aligned edge (s)
FRIC_EXT  = 0.055           # extra outward search for word-final fricative tails (s)
PAD_START = 0.030           # fallback pad when no clear onset edge (s)
PAD_END   = 0.020           # fallback pad when no clear offset edge (s)  (onset>offset bias)
THR_FRAC  = 0.12            # energy threshold = floor + THR_FRAC*(peak-floor)

FRICATIVES = ("s", "z", "f", "v", "x", "sh", "ch", "ts", "th", "ce", "se", "ze", "ss")
VL_STOPS   = ("p", "t", "k", "c", "q")


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "0", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def envelopes(a):
    hop, win = int(HOP * SR), int(WIN * SR)
    n = max(0, (len(a) - win) // hop + 1)
    rms = np.empty(n, np.float32); zcr = np.empty(n, np.float32)
    for i in range(n):
        seg = a[i * hop:i * hop + win]
        rms[i] = np.sqrt((seg * seg).mean() + 1e-12)
        zcr[i] = np.mean(np.abs(np.diff(np.sign(seg)))) / 2.0
    return rms, zcr


def t2f(t):
    return int(round(t / HOP))


def end_token(w):
    w = w.lower().strip(".,!?…\"'`)]}")
    return w


def main():
    words_json, audio_path, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
    data = json.load(open(words_json))
    a = decode(audio_path)
    rms, zcr = envelopes(a)
    nf = len(rms)

    def edge(lo_t, hi_t, rising):
        """Find the frame in [lo_t,hi_t] where energy crosses the local threshold
        (rising=onset, falling=offset). Returns time, or None if window is flat."""
        lo, hi = max(0, t2f(lo_t)), min(nf, t2f(hi_t))
        if hi - lo < 2:
            return None
        seg = rms[lo:hi]
        floor, peak = np.percentile(seg, 20), seg.max()
        if peak - floor < 1e-4:
            return None                       # flat -> no real edge
        thr = floor + THR_FRAC * (peak - floor)
        above = seg >= thr
        if rising:
            idx = np.argmax(above)            # first frame above thr
            if not above[idx]:
                return None
        else:
            idx = len(above) - 1 - np.argmax(above[::-1])  # last frame above thr
            if not above[idx]:
                return None
        return (lo + idx) * HOP

    out_segs = []
    for seg in data.get("segments", []):
        ws = [w for w in seg.get("words", [])]
        valid = [k for k, w in enumerate(ws) if w.get("start") is not None and w.get("end") is not None]
        new_words = []
        for j, w in enumerate(ws):
            if w.get("start") is None or w.get("end") is None:
                new_words.append(w); continue
            s, e = float(w["start"]), float(w["end"])
            # neighbor edges (original times) — never let a refined edge cross past the
            # MIDPOINT of the gap to an adjacent word, so we can't grab a neighbor's audio.
            order = valid.index(j)
            prev_e = float(ws[valid[order - 1]]["end"]) if order > 0 else s - 1.0
            next_s = float(ws[valid[order + 1]]["start"]) if order < len(valid) - 1 else e + 1.0
            lo_start = (prev_e + s) / 2.0
            hi_end = (e + next_s) / 2.0
            tok = end_token(w["word"]); first = tok[:1]; last2 = tok[-2:]; last1 = tok[-1:]

            # --- START ---
            if first in VL_STOPS:             # protect voiceless-stop closure: only allow earlier
                ns = edge(s - SEARCH, s + 0.005, rising=True)
                ns = min(s, ns) if ns is not None else s - PAD_START
            else:
                ns = edge(s - SEARCH, s + SEARCH * 0.6, rising=True)
                ns = ns if ns is not None else s - PAD_START
            ns = min(ns, s) - 0.010           # never later than aligned, tiny safety lead
            ns = max(ns, lo_start)            # but never cross into the previous word

            # --- END ---
            is_fric = last2 in FRICATIVES or last1 in ("s", "z", "f", "x")
            hi = e + (FRIC_EXT if is_fric else SEARCH)
            ne = edge(e - SEARCH * 0.6, hi, rising=False)
            ne = ne if ne is not None else e + PAD_END
            ne = max(ne, e) + 0.010           # never earlier than aligned, tiny safety tail
            ne = min(ne, hi_end)              # but never cross into the next word

            if ne - ns < 0.04:                # guard against collapse
                ns, ne = max(lo_start, s - PAD_START), min(hi_end, e + PAD_END)
            nw = dict(w); nw["start"] = round(max(0.0, ns), 3); nw["end"] = round(ne, 3)
            new_words.append(nw)
        out_segs.append({"words": new_words})

    json.dump({"segments": out_segs}, open(out_json, "w"))
    # report shift stats
    olds = [(float(w["start"]), float(w["end"])) for s in data["segments"] for w in s["words"] if w.get("start") is not None]
    news = [(float(w["start"]), float(w["end"])) for s in out_segs for w in s["words"] if w.get("start") is not None]
    ds = np.array([n[0] - o[0] for o, n in zip(olds, news)]) * 1000
    de = np.array([n[1] - o[1] for o, n in zip(olds, news)]) * 1000
    print(f"refined {len(news)} words -> {out_json}")
    print(f"start shift: median {np.median(ds):+.0f}ms  | end shift: median {np.median(de):+.0f}ms "
          f"(neg start / pos end = more room around words)")


if __name__ == "__main__":
    main()
