#!/usr/bin/env python3
"""
broll_segments.py — Stage 5a. Group the cut reel's speech beats into ~2-second B-roll
segments, snapped to the existing cut points (never mid-word).

The "<project> cut" timeline is one video clip per kept speech run, in order. B-roll wants
a fresh option roughly every 2s, but a b-roll edge must land on a real cut boundary. So we
re-derive the SAME keep-segments cut_from_words.py builds (single source of truth -> same
count + order as the V1 clips), walk them accumulating to ~2s, and emit one b-roll segment
per group plus the transcript text spoken in it. place_broll.py maps each group back to V1
clip indices (seg_first..seg_last) for exact frame timing read live from Resolve.

  python broll_segments.py REFINED_WORDS.json OUT.json [TARGET_S=2.0]

Stdlib only. Reuses keep_segments()/FILLERS from cut_from_words.py (import is Resolve-free).
"""
import sys, os, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut_from_words import keep_segments, FILLERS

TARGET_S = 2.0
DESIGN_TARGET_S = 4.0          # designs: one per beat, grouped to a 3-5s window
DESIGN_MIN_S = 3.0
DESIGN_MAX_S = 5.0


def make_beats(cut_segs, d, C, cut_words, target, lo=None, hi=None):
    """Group cut clips into ~target-second beats snapped to cut boundaries, subdividing any single
    continuous run into ~target sub-slots. Returns [{i, seg_first, seg_last, frac0, frac1, text, dur_s}].
    lo/hi (optional) clamp each subdivided slot's dur_s into [lo, hi] by adjusting the slot count."""
    groups, cur, cur_dur = [], [], 0.0
    for idx in range(len(cut_segs)):
        cur.append(idx); cur_dur += d[idx]
        if cur_dur >= target:
            groups.append(cur); cur, cur_dur = [], 0.0
    if cur:                                     # trailing leftover: fold into last if tiny
        if groups and cur_dur < target * 0.5:
            groups[-1].extend(cur)
        else:
            groups.append(cur)

    # A continuous-speech clip has no internal cut to snap to, so a group can be long; subdivide it
    # into ~target sub-slots in CUT time (b-roll changes over the same underlying video — fine for an
    # overlay). frac0/frac1 = each slot's portion of the [GetStart(first), GetEnd(last)] cut span.
    segments = []
    for g in groups:
        first, last = g[0], g[-1]
        cs0 = C[first]; cdur = C[last + 1] - cs0          # contiguous cut span of the group
        k_slots = max(1, round(cdur / target))
        if hi is not None:                                # keep each slot <= hi seconds (hard cap)
            while cdur / k_slots > hi:
                k_slots += 1
        if lo is not None:                                # grow slots toward >= lo, but never past hi
            while k_slots > 1 and cdur / k_slots < lo and (hi is None or cdur / (k_slots - 1) <= hi):
                k_slots -= 1
        for k in range(k_slots):
            t0 = cs0 + cdur * k / k_slots
            t1 = cs0 + cdur * (k + 1) / k_slots
            segments.append({
                "i": len(segments), "seg_first": first, "seg_last": last,
                "frac0": round(k / k_slots, 4), "frac1": round((k + 1) / k_slots, 4),
                "text": " ".join(t for ct, t in cut_words if t0 - 0.02 <= ct < t1 + 0.02).strip(),
                "dur_s": round(cdur / k_slots, 3)})
    return segments


def _beat_from_span(t0, t1, cut_segs, C, cut_words, i):
    """Express a cut-time span [t0,t1] as a beat {seg_first,seg_last,frac0,frac1,text,dur_s} so
    place_broll's slot() reconstructs it from v1_clips. frac0/frac1 are fractions of the
    [C[seg_first], C[seg_last+1]] span (cut-contiguous), so the span may cross cut clips."""
    def clip_at(t):
        i_ = 0
        for j in range(len(cut_segs)):
            if C[j] <= t + 1e-9:
                i_ = j
            else:
                break
        return i_
    first = clip_at(t0)
    last = max(first, clip_at(t1 - 1e-6))
    ss = C[first]; span = C[last + 1] - ss
    frac0 = (t0 - ss) / span if span > 0 else 0.0
    frac1 = (t1 - ss) / span if span > 0 else 1.0
    return {"i": i, "seg_first": first, "seg_last": last,
            "frac0": round(frac0, 4), "frac1": round(frac1, 4),
            "text": " ".join(t for ct, t in cut_words if t0 - 0.02 <= ct < t1 + 0.02).strip(),
            "dur_s": round(t1 - t0, 3)}


def make_design_beats(cut_segs, d, C, cut_words, lo=DESIGN_MIN_S, hi=DESIGN_MAX_S, target=DESIGN_TARGET_S):
    """Partition the contiguous cut timeline [0,T] into consecutive DESIGN beats, EACH GUARANTEED in
    [lo,hi] seconds. Designs are full-frame overlays, so a beat may freely span cut boundaries — that
    dissolves the per-clip 'dead zone' (a single continuous run of e.g. 5.5s can't be split into [3,5]
    sub-slots, but a whole-timeline partition just lets a beat straddle that boundary). We pick N so the
    equal length T/N lies in [lo,hi] (always feasible for a reel more than a few seconds long), then snap
    interior edges to real cut boundaries ONLY when that keeps every beat — and the remaining tail —
    in range; otherwise the equal partition (in-range by construction) stands."""
    import math
    T = C[-1]
    if T <= 0:
        return []

    def greedy():
        """Walk the cut timeline, closing each beat at a real cut boundary nearest `target` while the
        beat stays in [lo,hi] AND the remaining tail stays splittable (>= lo). Cut mid-clip only when no
        boundary qualifies. Returns edge list, or None if it paints itself into a < lo tail."""
        edges, t = [0.0], 0.0
        while T - t > 1e-6:
            remaining = T - t
            if remaining <= hi + 1e-9:                  # final beat: take the rest if it's long enough
                if remaining >= lo - 1e-9:
                    edges.append(T); return edges
                return None                             # stranded short tail -> let fallback handle it
            cands = [cb for cb in C if t + lo - 1e-9 <= cb <= t + hi + 1e-9 and (T - cb) >= lo - 1e-9]
            if cands:
                end = min(cands, key=lambda cb: abs(cb - (t + target)))   # nearest natural pause
            else:
                end = min(max(t + target, t + lo), t + hi)                # forced mid-clip cut
                if T - end < lo:                        # never strand a < lo tail
                    end = min(max(T - lo, t + lo), t + hi)
            edges.append(end); t = end
        return edges

    edges = greedy()
    if edges is None or any(not (lo - 1e-6 <= edges[k + 1] - edges[k] <= hi + 1e-6)
                            for k in range(len(edges) - 1)):
        N = max(1, round(T / target))                   # guaranteed-in-range equal-partition fallback
        N = max(N, math.ceil(T / hi - 1e-9))
        N = min(N, max(1, math.floor(T / lo + 1e-9)))
        N = max(1, N)
        edges = [T * k / N for k in range(N + 1)]
    return [_beat_from_span(edges[k], edges[k + 1], cut_segs, C, cut_words, k) for k in range(len(edges) - 1)]


def load_words(words_json):
    """Non-filler words in time order: (start, end, original_text)."""
    data = json.load(open(words_json))
    ws = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            if w.get("start") is None or w.get("end") is None:
                continue
            raw = w["word"].strip()
            if raw.lower().strip(".,!?…\"'") in FILLERS:
                continue
            ws.append((float(w["start"]), float(w["end"]), raw))
    ws.sort(key=lambda x: x[0])
    return ws


def main():
    refined, out = sys.argv[1], sys.argv[2]
    target = float(sys.argv[3]) if len(sys.argv) > 3 else TARGET_S

    cut_segs = keep_segments(refined)          # [[s,e], ...] — same order as the V1 clips
    if not cut_segs:
        sys.exit("No speech segments (run the Step 3 cut pipeline first).")
    words = load_words(refined)

    # Work in CUT-TIMELINE time: the cut places clips contiguously (silences removed), so clip i's
    # duration is d[i]=e-s and its cut start is the running sum C[i]. (Original-time spans would
    # include the removed silences between clips -> mid-beat slots landing in deleted gaps.)
    d = [e - s for s, e in cut_segs]
    C = [0.0]
    for di in d:
        C.append(C[-1] + di)
    # each non-filler word's position on the cut timeline = its clip's cut start + offset-in-clip
    cut_words = []
    j = 0
    for ws, _we, t in words:
        while j < len(cut_segs) - 1 and ws >= cut_segs[j][1] - 0.02:
            j += 1
        cut_words.append((C[j] + max(0.0, ws - cut_segs[j][0]), t))

    segments = make_beats(cut_segs, d, C, cut_words, target)
    # Designs want LONGER beats (one design per beat), STRICTLY in [DESIGN_MIN_S, DESIGN_MAX_S]: partition
    # the whole cut timeline so every design beat is guaranteed 3-5s (never the sub-3s slivers the old
    # per-group subdivision produced when a group's span fell in the (5,6)s dead zone). Same schema/fields.
    design_segments = make_design_beats(cut_segs, d, C, cut_words)

    # Hard guard: refuse to emit a design beat outside [DESIGN_MIN_S, DESIGN_MAX_S]. A too-short design is
    # exactly the defect we are fixing — fail loudly rather than ship it.
    bad = [s for s in design_segments if s["dur_s"] < DESIGN_MIN_S - 0.05 or s["dur_s"] > DESIGN_MAX_S + 0.05]
    if bad:
        sys.exit(f"design beats out of [{DESIGN_MIN_S},{DESIGN_MAX_S}]s range: "
                 f"{[s['dur_s'] for s in bad]} (refusing to write {out})")

    json.dump({"n_cut_clips": len(cut_segs), "target_s": target, "segments": segments,
               "design_target_s": DESIGN_TARGET_S, "design_segments": design_segments},
              open(out, "w"), indent=2)
    dd = [s["dur_s"] for s in design_segments]
    print(f"{len(cut_segs)} cut clips -> {len(segments)} still beats (~{target}s) + "
          f"{len(design_segments)} design beats ({DESIGN_MIN_S}-{DESIGN_MAX_S}s, "
          f"actual {min(dd):.2f}-{max(dd):.2f}s) -> {out}")
    for sg in segments:
        span = f"{sg['seg_first']}-{sg['seg_last']}"
        frac = "" if (sg['frac0'] == 0 and sg['frac1'] == 1) else f" @{sg['frac0']}-{sg['frac1']}"
        print(f"  [{sg['i']:02d}] clips {span}{frac} {sg['dur_s']:.1f}s: {sg['text'][:64]}")


if __name__ == "__main__":
    main()
