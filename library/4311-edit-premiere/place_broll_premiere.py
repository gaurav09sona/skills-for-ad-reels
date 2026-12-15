#!/usr/bin/env python3
"""
place_broll_premiere.py — Phase 2 (Premiere). The live-MCP port of place_broll.py: stack the
fetched/rendered b-roll OPTIONS as named video tracks above V1 (one option-rank per track), composited
with alpha over the talking head.

  python3 place_broll_premiere.py REFINED_WORDS.json TAKE_DIR [NAME]   # reads TAKE/broll/broll_plan.json

This is the kdenlive add_broll() VERBATIM except two import swaps (kdenlive_xml -> premiere_nle, and the
Premiere build_cut), because premiere_nle mirrors kdenlive_xml's Project/Track/Media surface. The one
NLE difference is handled inside premiere_nle: Premiere composites upper video tracks over lower ones
with alpha BY DEFAULT, so the per-track qtblend transition kdenlive needed is unnecessary — transparent
ProRes designs / RGBA logos show the speaker (or lower b-roll) through their alpha automatically; opaque
clips cover full-frame. Review by soloing/hiding tracks.

Timing is the SAME cut V1 clips build_cut() produced (P.v1_clips) — single source of truth. Stills are
baked to frame-exact 1080x1920 ProRes via still_to_video so every clip honors its slot length exactly.
"""
import sys, os, json, shutil, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import premiere_nle as K
from still_to_video import still_to_video
from build_cut_premiere import build_cut

# Designs must occupy >= DESIGN_MIN_S on the EDITED timeline. Beats are authored 3-5s, but their PLACED
# length is the beat span measured on the live (hand-edited) v1_clips via slot(); if the edit trimmed a
# beat's region below the floor, a sub-3s design sliver would result -> drop the design there instead
# (other b-roll options still cover that moment). Mirrors broll_segments.DESIGN_MIN_S.
DESIGN_MIN_S = 3.0
_DESIGN_MIN_FRAMES = round(DESIGN_MIN_S * K.FPS) - 1   # -1f tolerance so an exactly-3.00s beat is kept

# per-beat STILL sources: (track name, path template, ffmpeg mode, plan field that must be set this run)
BEAT_TRACKS = [
    ("bd-screenshot", "screenshots/shot{i:02d}.png", "full", "webpage_url"),
    ("bd-web-image",  "web_images/img{i:02d}.png",   "full", "web_image_query"),
    ("bd-logo",       "logos/logo{i:02d}.png",       "logo", "logo"),
    ("bd-news-card",  "news_cards/news{i:02d}.png",  "full", "news_query"),
    ("bd-news-shot",  "news_shots/news{i:02d}.png",  "full", "news_query"),
]
# ranged DESIGN tracks: (mode, kind, format) -> track name
DESIGN_TRACK = {
    ("generic",  "hyperframes", "mov"): "gen-hf-mov",
    ("generic",  "hyperframes", "mp4"): "gen-hf-mp4",
    ("generic",  "claude",      "mov"): "gen-claude-mov",
    ("generic",  "claude",      "mp4"): "gen-claude-mp4",
    ("grounded", "hyperframes", "mov"): "grnd-hf-mov",
    ("grounded", "hyperframes", "mp4"): "grnd-hf-mp4",
    ("grounded", "claude",      "mov"): "grnd-claude-mov",
    ("grounded", "claude",      "mp4"): "grnd-claude-mp4",
}
# brand-styled ("classic") claude twins get their own two rows (transparent .mov + opaque .mp4),
# collapsing generic/grounded so they read as one "styled claude design" option pair.
STYLED_CLAUDE_TRACK = {"mov": "styled-claude-mov", "mp4": "styled-claude-mp4"}


def design_track(dz, fmt):
    """Route a design entry to its option-track name. Brand-styled claude designs (the styled twins,
    style=='classic') go to the styled-claude rows; everything else by (mode, kind, fmt)."""
    if dz.get("kind") == "claude" and (dz.get("styled_twin") or dz.get("style") == "classic"):
        return STYLED_CLAUDE_TRACK.get(fmt)
    return DESIGN_TRACK.get((dz.get("mode", "generic"), dz["kind"], fmt))


_DESIGN_ORDER = ["gen-hf-mov", "gen-hf-mp4", "gen-claude-mov", "gen-claude-mp4",
                 "styled-claude-mov", "styled-claude-mp4",
                 "grnd-hf-mov", "grnd-hf-mp4", "grnd-claude-mov", "grnd-claude-mp4"]
BROLL_TRACK_ORDER = _DESIGN_ORDER + [nm for nm, _p, _m, _g in BEAT_TRACKS]


def hash_designs(broll_dir, designs):
    """Point each design at a CONTENT-HASHED copy of its .mov/.mp4 (in memory) so placement imports a path
    Premiere has never seen. render_designs overwrites the base names (dXX-...mov) every run, and Premiere
    caches media by path — reusing an old import of an overwritten file yields stale frame counts -> "Error
    retrieving frame N, substituting N-1" + offline-looking clips. A content hash changes whenever the
    bytes change, so a re-render always imports fresh; identical content reuses the same path harmlessly.
    Idempotent: skips already-hashed / missing files. The base files are left in place (render wipes them)."""
    for dz in designs:
        for fmt in ("mov", "mp4"):
            rel = dz.get(fmt)
            if not rel:
                continue
            ap = os.path.join(broll_dir, rel)
            stem, ext = os.path.splitext(rel)
            if "." in os.path.basename(stem) or not os.path.isfile(ap):   # already hashed / missing
                continue
            h = hashlib.sha1()
            with open(ap, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            newrel = f"{stem}.{h.hexdigest()[:8]}{ext}"
            newap = os.path.join(broll_dir, newrel)
            if not os.path.isfile(newap):
                shutil.copy2(ap, newap)
            dz[fmt] = newrel


def add_broll(P, broll_dir):
    """Add the b-roll option tracks to a Project built by build_cut(). Returns (#clips, used tracks)."""
    data = json.load(open(os.path.join(broll_dir, "broll_plan.json")))
    beats = data["beats"]; designs = data.get("designs", [])
    hash_designs(broll_dir, designs)         # fresh import paths -> no stale-media frame errors
    beat_by_i = {b["i"]: b for b in beats}
    design_beat_by_i = {b["i"]: b for b in data.get("design_beats", [])}   # 3-5s design beats (new plans)
    v1 = P.v1_clips

    def slot(bt):
        i0, i1 = bt["seg_first"], bt["seg_last"]
        ss = v1[i0][0]; se = v1[i1][0] + v1[i1][2]; span = se - ss
        return ss + round(bt["frac0"] * span), ss + round(bt["frac1"] * span)

    stillvid = os.path.join(broll_dir, "_stillvid")
    shutil.rmtree(stillvid, ignore_errors=True); os.makedirs(stillvid, exist_ok=True)

    placements = []                                   # (track_name, rec, length, path)
    still_jobs = []                                   # (src, dst, length, mode, track_name, rec)
    for bt in beats:
        if bt["seg_last"] >= len(v1):
            continue
        r0, r1 = slot(bt); length = r1 - r0
        if length <= 0:
            continue
        for nm, tmpl, mode, guard in BEAT_TRACKS:
            if not bt.get(guard):
                continue
            src = os.path.join(broll_dir, tmpl.format(i=bt["i"]))
            if os.path.isfile(src):
                dst = os.path.join(stillvid, f"{nm}_{bt['i']:02d}.mov")
                still_jobs.append((src, dst, length, mode, nm, r0))

    def conv(j):
        src, dst, length, mode, nm, rec = j
        still_to_video(src, length, K.FPS, mode, dst)
        return j
    with ThreadPoolExecutor(max_workers=8) as ex:
        for f in as_completed([ex.submit(conv, j) for j in still_jobs]):
            try:
                src, dst, length, mode, nm, rec = f.result()
                placements.append((nm, rec, length, dst))
            except subprocess.CalledProcessError:
                pass

    # ranged designs (already frame-exact 1080x1920 video) with per-track overlap guard
    # design start key: new plans carry a single 3-5s "beat"; old plans carry start_beat/end_beat.
    def _dsort(d):
        return d["beat"] if "beat" in d else d.get("start_beat", 0)
    last_end = {nm: -1 for nm in _DESIGN_ORDER}
    for dz in sorted(designs, key=_dsort):
        if "beat" in dz:                                   # NEW: one 3-5s design-beat per design
            a = b = design_beat_by_i.get(dz["beat"])
        else:                                              # back-compat: ranged over the ~2s still-beats
            a = beat_by_i.get(dz["start_beat"]); b = beat_by_i.get(dz["end_beat"])
        if not a or not b or b["seg_last"] >= len(v1):
            continue
        rec = slot(a)[0]; end = slot(b)[1]; length = end - rec
        if length < _DESIGN_MIN_FRAMES:        # edit trimmed this beat under 3s -> skip (no sub-3s sliver)
            continue
        for fmt in ("mov", "mp4"):
            nm = design_track(dz, fmt)
            if not nm or rec <= last_end[nm]:
                continue
            path = os.path.join(broll_dir, dz.get(fmt, ""))
            if os.path.isfile(path):
                placements.append((nm, rec, length, path))
                last_end[nm] = rec + length - 1

    # create only the tracks that have content, in review order; then place
    used = [nm for nm in BROLL_TRACK_ORDER if any(p[0] == nm for p in placements)]
    tracks = {nm: P.add_video_track(nm) for nm in used}
    for nm, rec, length, path in sorted(placements, key=lambda p: (BROLL_TRACK_ORDER.index(p[0]), p[1])):
        m = P.add_media(path)
        L = min(length, m.info["nframes"])            # never overrun the source
        tracks[nm].place(m, position=rec, src_in=0, length=L)   # full-frame; no transform
    return len(placements), used


def main():
    words_json, take = sys.argv[1], sys.argv[2].rstrip("/")
    name = sys.argv[3] if len(sys.argv) > 3 else "Reel " + os.path.basename(take)
    broll_dir = os.path.join(take, "broll")

    P, segs = build_cut(words_json, take, name)
    from caption_reel import caption_events
    P.set_subtitle(caption_events(words_json, 14), os.path.join(take, name + ".srt"))
    n, used = add_broll(P, broll_dir)
    P.save()
    print(f"placed {n} b-roll clips on {len(used)} tracks live in Premiere: {', '.join(used)}")
    P.mcp.close()


if __name__ == "__main__":
    main()
