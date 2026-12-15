#!/usr/bin/env python3
"""
place_subject_premiere.py — Phase 2 (Premiere). The live-MCP port of place_subject_tracks.py: add the
background-removed talking-head as the TOP video track ("subject-rvm"), mirroring every V1 jump-cut
clip, so the speaker composites back over the b-roll (b-roll fills the frame; the cutout puts the
person on top of it).

  python3 place_subject_premiere.py REFINED_WORDS.json TAKE_DIR [NAME]
    needs TAKE/matte/subject_matte.mov  (run matte_subject.py first)

The matte is the WHOLE take, background removed, already upright 1080x1920, generated from the NINJAU
video — so a matte frame N == NINJAU frame N. Crucially, build_cut_premiere stores the NINJAU frame
(skip-included v_in) in P.v1_clips, so each cutout clip reuses the EXACT src_in/length of its V1 clip
and lands frame-aligned with the speaker beneath it (this is why we fixed v1_clips to carry the skip:
the matte mirror would otherwise desync by ninja_skip_frames on negative-trim takes). Placed with NO
transform (already upright); its alpha lets the b-roll show around the speaker. Added LAST = topmost.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import premiere_nle as K
from build_cut_premiere import build_cut


def add_subject(P, take):
    """Add the subject-rvm cutout track (topmost) to a Project built by build_cut(). Returns #clips."""
    matte = os.path.join(take, "matte", "subject_matte.mov")
    if not os.path.isfile(matte):
        raise SystemExit(f"no matte at {matte} — run matte_subject.py first")
    m = P.add_media(matte)
    nf = m.info["nframes"]
    st = P.add_video_track("subject-rvm")
    n = 0
    for position, src_in, length in P.v1_clips:
        if src_in >= nf:
            continue
        L = min(length, nf - src_in)
        if L <= 0:
            continue
        st.place(m, position=position, src_in=src_in, length=L)   # no transform; already upright + alpha
        n += 1
    return n


def main():
    words_json, take = sys.argv[1], sys.argv[2].rstrip("/")
    name = sys.argv[3] if len(sys.argv) > 3 else "Reel " + os.path.basename(take)

    P, segs = build_cut(words_json, take, name)
    from caption_reel import caption_events
    P.set_subtitle(caption_events(words_json, 14), os.path.join(take, name + ".srt"))
    # b-roll under the cutout (optional — skip cleanly if no plan yet)
    broll_dir = os.path.join(take, "broll")
    nb = 0
    if os.path.isfile(os.path.join(broll_dir, "broll_plan.json")):
        from place_broll_premiere import add_broll
        nb, _ = add_broll(P, broll_dir)
    ns = add_subject(P, take)
    P.save()
    print(f"composed live in Premiere: {ns} cutout clips on subject-rvm (top) | {nb} b-roll clips below")
    P.mcp.close()


if __name__ == "__main__":
    main()
