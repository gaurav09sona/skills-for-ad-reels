#!/usr/bin/env python3
"""
build_cut_premiere.py — Phase 1 (Premiere). The live-MCP port of cut_from_words.build_cut.

Mirrors the Kdenlive build_cut almost line-for-line, but drives a live Premiere sequence through
premiere_nle instead of emitting MLT XML. keep_segments()/CONFIG are imported VERBATIM from
cut_from_words (the single source of truth), so the cut is byte-identical to the Kdenlive/Resolve reels.

  python3 build_cut_premiere.py REFINED_WORDS.json TAKE_DIR [NAME]

Builds: contiguous gap-free V1 (each segment uprighted 90 + scaled to fill 1080x1920) + an L-cut
audio bed alternating A1/A2. Stashes P.v1_clips = [(position, src_in, length)] in frames — the timing
contract every downstream stage (captions / b-roll / cutout / styles) reads. Edits off the proxy when
proxy_map.json exists (faster preview; same frame timing as the original).
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import premiere_nle as PN
from cut_from_words import keep_segments, L_OVERLAP, PUNCH   # verbatim cut logic + CONFIG


def build_cut(words_json, take, name, mcp=None, use_proxy=True, verify_every=15, place_v1_video=True,
              clips=None):
    """Build the core cut on a live Premiere sequence. Returns (Project, segs).
    P.v1_clips = [(position, src_in, length)...] in frames is the timing contract reused downstream.
    place_v1_video=False (STYLES mode) skips the V1 talking-head video + its track (so the demo composites
    over black, since the live MCP can't hide a base track) while still placing audio and populating
    v1_clips — the born video track stays free for the first style/demo track to reuse.
    clips: when given (seg-indexed [(pos, v_in, vlen)] re-derived from a hand-edited timeline), build the
    audio bed + v1_clips from THOSE edited clips instead of keep_segments — so STYLES reels reflect the
    fine-tuned cut. Zero-length entries are deleted segments (self-skip)."""
    segs = keep_segments(words_json)
    if not segs:
        raise SystemExit("No speech found.")
    meta = json.load(open(os.path.join(take, ".sync", "sync.json")))

    proxy_map = {}
    pmf = os.path.join(take, "proxy", "proxy_map.json")
    if use_proxy and os.environ.get("PROXY") and os.path.isfile(pmf):
        proxy_map = json.load(open(pmf))   # only edit off proxies when PROXY=1 (Premiere proxies originals itself)

    P = PN.Project(take, name + " cut", proxy_map=proxy_map, mcp=mcp)
    ninja_path = proxy_map.get(meta["ninja"], meta["ninja"])   # edit off the proxy when present
    ninja = P.add_media(ninja_path)
    audio = P.add_media(meta["synced_wav"])
    skip = int(meta.get("ninja_skip_frames", 0) or 0)
    a_max = audio.info["nframes"]

    # ---- edited-clips path: place the audio bed straight off the hand-edited v1_clips ----
    if clips is not None:
        a1 = P.add_audio_track("A1")
        v1 = P.add_video_track("V1") if place_v1_video else None
        P.v1_clips = []
        for (pos, v_in, vlen) in clips:
            if vlen <= 0:                                 # deleted segment -> keep the sentinel, place nothing
                P.v1_clips.append((pos, v_in, vlen)); continue
            if v1:
                v1.place(ninja, position=pos, src_in=v_in, length=vlen,
                         filters=[PN.transform(rotation=90)], verify=False)
            s_in = max(0, v_in - skip)                    # wav frame = ninja frame - skip
            alen = min(vlen, max(1, a_max - s_in))
            a1.place(audio, position=pos, src_in=s_in, length=alen, verify=False)
            P.v1_clips.append((pos, v_in, vlen))
        P.cut_total = max((p + l for p, _, l in P.v1_clips), default=0)
        return P, segs

    # SYNC: when trim_dji<0 (NINJAU rolled first) sync_audio leaves the wav as the full DJI and sets
    # ninja_skip_frames — wav-frame-0 == NINJAU-frame-skip. The transcript is on the wav, so AUDIO
    # src_in = round(a*fps) but VIDEO src_in must be round(a*fps)+skip. (The kdenlive build_cut omits
    # this, desyncing video by ~skip frames for negative-trim takes.)
    skip = int(meta.get("ninja_skip_frames", 0) or 0)
    vid_dur = (ninja.info["nframes"] - skip) / PN.FPS
    a_max = audio.info["nframes"]
    segs = [[a, min(b, vid_dur)] for a, b in segs if a < vid_dur]

    # STRAIGHT cut by default: audio aligned with video, one audio track + one video track (no J/L cut).
    # Set LCUT=1 to restore the staggered L-cut bed (audio runs L_OVERLAP past the picture, alternating
    # A1/A2) — handy for a finished reel, but it gets in the way of hand-editing the cut on the timeline.
    straight = os.environ.get("LCUT") != "1"
    a1 = P.add_audio_track("A1")
    a2 = P.add_audio_track("A2") if not straight else None
    v1 = P.add_video_track("V1") if place_v1_video else None

    l_frames = 0 if straight else round(L_OVERLAP * PN.FPS)
    cursor = 0
    P.v1_clips = []
    n = len(segs)
    for i, (a, b) in enumerate(segs):
        s_in = round(a * PN.FPS)             # wav-frame == audio src_in
        v_in = s_in + skip                   # NINJAU-frame == video src_in (skip the rolled-first head)
        vlen = max(1, round((b - a) * PN.FPS))
        zoom = PUNCH if (i % 2 and PUNCH != 1.0) else 1.0
        do_verify = (i < 3 or i == n - 1 or i % verify_every == 0)
        if v1:
            v1.place(ninja, position=cursor, src_in=v_in, length=vlen,
                     filters=[PN.transform(rotation=90, zoom=zoom)], verify=do_verify)
        alen = vlen + l_frames               # straight: == vlen (aligned); L-cut: runs past the picture
        if s_in + alen > a_max:
            alen = max(1, a_max - s_in)
        atrack = a1 if straight else (a1 if i % 2 == 0 else a2)
        atrack.place(audio, position=cursor, src_in=s_in, length=alen, verify=False)
        P.v1_clips.append((cursor, v_in, vlen))   # store the NINJAU frame (with skip) for the cutout mirror
        cursor += vlen
        if (i + 1) % 10 == 0 or i == n - 1:
            sys.stderr.write(f"  placed {i+1}/{n} segments\n")
    P.cut_total = cursor
    return P, segs


def main():
    words_json, take = sys.argv[1], sys.argv[2].rstrip("/")
    name = sys.argv[3] if len(sys.argv) > 3 else "Reel " + os.path.basename(take)
    P, segs = build_cut(words_json, take, name)
    P.save()
    total = sum(b - a for a, b in segs)
    print(f"built '{name} cut' live in Premiere: {len(segs)} segments ~{total:.1f}s | "
          f"contiguous V1 ({P.cut_total} frames), L-cut {L_OVERLAP}s A1/A2, seq {P.seq_id}")
    P.mcp.close()


if __name__ == "__main__":
    main()
