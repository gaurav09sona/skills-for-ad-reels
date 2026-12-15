#!/usr/bin/env python3
"""
cut_from_words.py — Stage 3e (Kdenlive). Silence/filler/flubbed-retake removal from word timestamps,
with pro pacing: asymmetric padding, L-cuts (audio rings under the next shot on a 2nd track), and
optional alternating punch-in to disguise the jump cuts. Emits "<NAME> cut.kdenlive".

  python3 cut_from_words.py REFINED_WORDS.json TAKE_DIR [NAME]

keep_segments()/FILLERS/the CONFIG below are PURE (no NLE) and are imported by broll_segments.py and
caption_reel.py as the single source of truth for the cut, so the b-roll/captions land on exactly the
same clips. Frame model: project = source fps = 29.97, so a source frame index == a timeline frame
index (round(t*FPS)); video is laid contiguously (zero gaps), audio is pinned under its video clip
and extended for the L-cut onto an alternating A1/A2 track so tails don't collide.
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# ---- CONFIG (verbatim from the DaVinci edit-reels skill) ----
GAP        = 0.55    # keep more natural pauses -> less rushed
LEAD_PAD   = 0.10
TAIL_PAD   = 0.14
REMOVAL_PAD = -0.03  # NEGATIVE: trim 30ms INTO the kept word at a correct_takes removal boundary
MIN_SEG    = 0.12    # drop keep-segments shorter than this (flash-frame islands)
L_OVERLAP  = 0.12
PUNCH      = 1.0     # 1.0 = no punch-in / no zoom jumping
FILLERS = {"um","uh","umm","uhh","uhm","erm","er","ah","mm","hmm","uh-huh","[uh]","[um]"}


def keep_segments(words_json):
    data = json.load(open(words_json))
    words = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            if w.get("start") is not None and w.get("end") is not None:
                t = w["word"].strip().lower().strip(".,!?…\"'")
                words.append([float(w["start"]), float(w["end"]), t, bool(w.get("cut_before"))])
    words.sort(key=lambda x: x[0])
    words = [w for w in words if w[2] not in FILLERS]
    if not words:
        return []

    runs = []
    for s, e, _, cut in words:
        force = cut
        if runs and not force and s - runs[-1][1] <= GAP:
            runs[-1][1] = e
        else:
            if runs and force:
                runs[-1][3] = True
            runs.append([s, e, cut, False])

    segs = []
    for s, e, sc, ec in runs:
        lead = REMOVAL_PAD if sc else LEAD_PAD
        tail = REMOVAL_PAD if ec else TAIL_PAD
        segs.append([max(0.0, s - lead), e + tail, sc])

    merged = [segs[0]]
    for s, e, sc in segs[1:]:
        if not sc and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e, sc])
    return [[s, e] for s, e, _ in merged if e - s >= MIN_SEG]


def build_cut(words_json, take, name):
    """Build the core cut Project: A1/A2 alternating audio + contiguous, transformed V1. Returns
    (Project, segs). The same V1 timing (stashed on P.v1_clips as [(position, src_in, length)...])
    is reused by captions / b-roll / subject-cutout so every layer lands on the same clips."""
    import kdenlive_xml as K
    segs = keep_segments(words_json)
    if not segs:
        raise SystemExit("No speech found.")
    meta = json.load(open(os.path.join(take, ".sync", "sync.json")))

    proxy_map = {}
    pmf = os.path.join(take, "proxy", "proxy_map.json")
    if os.path.isfile(pmf):                              # edit off low-res proxies when they exist
        proxy_map = json.load(open(pmf))
    P = K.Project(take, name + " cut", proxy_map=proxy_map)
    ninja = P.add_media(meta["ninja"])
    audio = P.add_media(meta["synced_wav"])
    vid_dur = ninja.info["nframes"] / K.FPS
    a_max = audio.info["nframes"]
    segs = [[a, min(b, vid_dur)] for a, b in segs if a < vid_dur]

    a1 = P.add_audio_track("A1")
    a2 = P.add_audio_track("A2")
    v1 = P.add_video_track("V1")

    l_frames = round(L_OVERLAP * K.FPS)
    cursor = 0
    P.v1_clips = []
    for i, (a, b) in enumerate(segs):
        s_in = round(a * K.FPS)
        vlen = max(1, round((b - a) * K.FPS))
        zoom = PUNCH if (i % 2 and PUNCH != 1.0) else 1.0
        v1.place(ninja, position=cursor, src_in=s_in, length=vlen,
                 filters=[K.transform(rotation=90, zoom=zoom)])
        alen = vlen + l_frames
        if s_in + alen > a_max:
            alen = max(1, a_max - s_in)
        (a1 if i % 2 == 0 else a2).place(audio, position=cursor, src_in=s_in, length=alen)
        P.v1_clips.append((cursor, s_in, vlen))
        cursor += vlen
    P.cut_total = cursor
    return P, segs


def main():
    words_json, take = sys.argv[1], sys.argv[2].rstrip("/")
    name = sys.argv[3] if len(sys.argv) > 3 else "Reel " + os.path.basename(take)
    P, segs = build_cut(words_json, take, name)
    out = P.save(os.path.join(take, name + " cut.kdenlive"))
    total = sum(b - a for a, b in segs)
    print(f"wrote {out}")
    print(f"  {len(segs)} segments ~{total:.1f}s | contiguous V1, L-cut {L_OVERLAP}s on A1/A2, "
          f"punch-in {PUNCH}x alt")


if __name__ == "__main__":
    main()
