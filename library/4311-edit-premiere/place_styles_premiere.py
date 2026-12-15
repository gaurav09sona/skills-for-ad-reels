#!/usr/bin/env python3
"""
place_styles_premiere.py — Phase 5 (Premiere, STYLES mode). Live-MCP port of place_styles.py: build the
per-beat STYLE option bands + auto-pick demo on ONE live Premiere sequence.

  python3 place_styles_premiere.py REFINED_WORDS.json TAKE_DIR [NAME] [N_OPTS=3]

Near-verbatim port of the kdenlive add_styles/add_demo: premiere_geom mirrors styles.py's
speaker_filters/broll_filters/design_place_filters (now fully LIVE — the MCP position patch makes the
off-center panels real Premiere Motion+Crop, no pre-baking), build_cut_premiere replaces the kdenlive
build_cut, and the kdenlive subtitle tracks become BURNED .ass alpha-overlay tracks (Project.add_text_track)
because SRT can't position captions per-beat. Differences forced by the live model:
  * tracks are hidden via toggle_track_visibility (Project.hide_track) instead of an XML `hidden` attr;
  * V1 is HIDDEN (not deleted) — Premiere can't cheaply drop a populated track, and v1_clips/audio stay;
  * placements pass verify=False (hundreds of clips; the flat reel already proved frame-exactness).
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import premiere_nle as K
import premiere_geom as S
from build_cut_premiere import build_cut

# per-beat photo candidates, in rank order: (kind, path template, plan guard field, fit mode)
RANK = [
    ("web-image",  "web_images/img{i:02d}.png",   "web_image_query", "cover"),
    ("news-shot",  "news_shots/news{i:02d}.png",  "news_query",      "cover"),
    ("screenshot", "screenshots/shot{i:02d}.png", "webpage_url",     "cover"),
    ("logo",       "logos/logo{i:02d}.png",        "logo",            "contain"),
    ("news-card",  "news_cards/news{i:02d}.png",  "news_query",      "contain"),
]


def _candidates(bt, broll_dir):
    out = []
    for kind, tmpl, guard, fit in RANK:
        if not bt.get(guard):
            continue
        p = os.path.join(broll_dir, tmpl.format(i=bt["i"]))
        if os.path.isfile(p):
            out.append((kind, p, fit))
    return out


def _load_inset_crops(broll_dir):
    p = os.path.join(broll_dir, "inset_crops.json")
    try:
        return json.load(open(p))
    except Exception:
        return {}


def _inset_off(crops, broll_dir, path):
    c = crops.get(os.path.relpath(path, broll_dir), {})
    return c.get("off_x", 0.5), c.get("off_y", S.BR_OFF)


def _design_ab(dz, beat_by_i, design_beat_by_i):
    """Bounding beat objects for a design: new single-beat schema -> the 3-5s design-beat for both ends;
    old ranged schema -> the start/end ~2s still-beats. Returns (a, b), either may be None if unresolved."""
    if "beat" in dz:
        db = design_beat_by_i.get(dz["beat"])
        return db, db
    return beat_by_i.get(dz.get("start_beat")), beat_by_i.get(dz.get("end_beat"))


def _still_beats_in(r0, r1, beats, slot, v1):
    """Still-beat indices whose timeline slot overlaps the frame window [r0, r1) (a design's span)."""
    out = []
    for bt in beats:
        if bt["seg_last"] >= len(v1):
            continue
        s, e = slot(bt)
        if min(e, r1) > max(s, r0):
            out.append(bt["i"])
    return out


def _add_designs(P, plan, slot, broll_dir, hidden=True):
    """Full-frame designs on their OWN track per (mode, kind), composited into the centre band."""
    from place_broll_premiere import hash_designs
    designs = plan.get("designs", [])
    hash_designs(broll_dir, designs)         # fresh import paths -> no stale-media frame errors
    beat_by_i = {b["i"]: b for b in plan["beats"]}
    design_beat_by_i = {b["i"]: b for b in plan.get("design_beats", [])}
    v1 = P.v1_clips
    groups = [("grounded", None,          "design-grnd"),
              ("generic",  "hyperframes", "design-gen-hf"),
              ("generic",  "claude",      "design-gen-claude")]
    tracks, n = {}, 0
    for mode, kind, nm in groups:
        last_end = -1
        cand = [d for d in designs if d.get("mode", "generic") == mode
                and (kind is None or d.get("kind") == kind)]

        def _r0(d):
            a, _ = _design_ab(d, beat_by_i, design_beat_by_i)
            return slot(a)[0] if a else 0
        for dz in sorted(cand, key=_r0):
            a, b = _design_ab(dz, beat_by_i, design_beat_by_i)
            if not a or not b or b["seg_last"] >= len(v1):
                continue
            r0 = slot(a)[0]; length = slot(b)[1] - r0
            if length <= 0 or r0 <= last_end:
                continue
            path = os.path.join(broll_dir, dz.get("mov") or dz.get("mp4") or "")
            if not os.path.isfile(path):
                continue
            if nm not in tracks:
                t = P.add_video_track(nm)
                if hidden:
                    P.hide_track(t)
                tracks[nm] = t
            m = P.add_media(path); L = min(length, m.info["nframes"])
            tracks[nm].place(m, position=r0, src_in=0, length=L,
                             filters=S.design_place_filters(), verify=False)
            last_end = r0 + L - 1; n += 1
    return n, list(tracks)


def add_demo(P, take, beats, slot, v1, spk_up, matte, events, styles, broll_dir, seed=7, crops=None):
    """Top 'demo' tracks: one auto-picked look per beat (vision demo_picks.json, else seeded), copied up."""
    import random
    rng = random.Random(seed)
    crops = crops or {}
    plan = json.load(open(os.path.join(broll_dir, "broll_plan.json")))
    from place_broll_premiere import hash_designs
    designs = plan.get("designs", [])
    hash_designs(broll_dir, designs)         # fresh import paths -> no stale-media frame errors
    beat_by_i = {b["i"]: b for b in beats}
    design_beat_by_i = {b["i"]: b for b in plan.get("design_beats", [])}
    default_style = "S3" if "S3" in styles else styles[0]
    ranked = {}
    picks_path = os.path.join(take, "styles", "demo_picks.json")
    if os.path.isfile(picks_path):
        try:
            ranked = {int(k): v for k, v in json.load(open(picks_path)).items()}
        except Exception:
            ranked = {}

    def design_path(dz):
        return os.path.join(broll_dir, dz.get("mov") or dz.get("mp4") or "")

    def design_key(dz):
        return dz.get("mov") or dz.get("mp4")

    def placeable_design(dz):
        a, b = _design_ab(dz, beat_by_i, design_beat_by_i)
        return bool(a and b and b["seg_last"] < len(v1) and slot(b)[1] > slot(a)[0]
                    and os.path.isfile(design_path(dz)))

    def design_span(dz):                       # still-beat indices this design covers (by frame overlap)
        a, b = _design_ab(dz, beat_by_i, design_beat_by_i)
        return _still_beats_in(slot(a)[0], slot(b)[1], beats, slot, v1)

    design_prob = float(os.environ.get("DEMO_DESIGN_PROB", "0.5"))
    order = [dz for dz in designs if placeable_design(dz)]
    rng.shuffle(order)
    claimed = {}
    for dz in order:
        span = design_span(dz)
        if any(i in claimed for i in span):
            continue
        rated = [i for i in span if i in ranked]
        if rated:
            wins = sum(1 for i in rated if ranked[i].get("kind") == "design"
                       and ranked[i].get("design_key") == design_key(dz))
            show = wins * 2 >= len(rated)
        else:
            show = rng.random() < design_prob
        if show:
            for i in span:
                claimed[i] = dz
    beat_look = {}
    for bt in beats:
        i = bt["i"]
        if i in claimed:
            beat_look[i] = ("design", claimed[i])
        elif bt["seg_last"] >= len(v1):
            beat_look[i] = ("style", default_style, 0)
        else:
            bs = (ranked.get(i) or {}).get("best_style")
            if bs and bs.get("style") in styles:
                beat_look[i] = ("style", bs["style"], max(0, int(bs.get("opt") or 0)))
            else:
                beat_look[i] = ("style", rng.choice(styles), 0)

    lo = P.add_video_track("demo·lo")
    hi = P.add_video_track("demo·hi")
    design_tk = P.add_video_track("demo·design")

    def track_for(style, role):
        return hi if S.STYLE_ZORDER[style][1] == role else lo

    def place_speaker(style, r0, r1):
        src = matte if S.STYLE_SPK_SRC[style] == "matte" and matte else spk_up
        nf = src.info["nframes"]
        tk = track_for(style, "spk")
        placed = 0
        for pos, src_in, length in v1:
            a, b = max(pos, r0), min(pos + length, r1)
            if b <= a:
                continue
            si = src_in + (a - pos)
            if si >= nf:
                continue
            L = min(b - a, nf - si)
            if L <= 0:
                continue
            tk.place(src, position=a, src_in=si, length=L,
                     filters=S.speaker_filters(style, src), verify=False)
            placed += 1
        return placed

    n = 0
    def _r0(d):
        a, _ = _design_ab(d, beat_by_i, design_beat_by_i)
        return slot(a)[0] if a else 0
    shown = sorted({id(dz): dz for dz in claimed.values()}.values(), key=_r0)
    for dz in shown:
        a, b = _design_ab(dz, beat_by_i, design_beat_by_i)
        r0 = slot(a)[0]
        m = P.add_media(design_path(dz)); L = min(slot(b)[1] - r0, m.info["nframes"])
        if L > 0:
            design_tk.place(m, position=r0, src_in=0, length=L,
                            filters=S.design_place_filters(), verify=False)
            n += 1
    for bt in beats:
        i = bt["i"]; look = beat_look[i]
        if look[0] != "style" or bt["seg_last"] >= len(v1):
            continue
        _, val, opt = look
        r0, r1 = slot(bt); length = r1 - r0
        if length <= 0:
            continue
        n += place_speaker(val, r0, r1)
        cands = _candidates(bt, broll_dir)
        if cands:
            _, path, fit = cands[opt if opt < len(cands) else 0]
            m = P.add_media(path); L = min(length, m.info["nframes"])
            ox, oy = _inset_off(crops, broll_dir, path) if val == "S3" else (0.5, S.BR_OFF)
            track_for(val, "broll").place(m, position=r0, src_in=0, length=L,
                                          filters=S.broll_filters(val, m, fit=fit, off=oy, off_x=ox),
                                          verify=False)
            n += 1

    names = ["demo·lo", "demo·hi", "demo·design"]
    if events:
        adir = os.path.join(take, "styles"); os.makedirs(adir, exist_ok=True)
        # CAPTIONS: per-beat POSITIONED captions need a ProRes-4444 alpha overlay track, but Premiere does
        # NOT composite our ffmpeg-made 4444 alpha (the RVM matte's identical-codec alpha IS honored — an
        # unresolved Premiere/ProRes quirk), so it renders opaque black over the layout. Default to a NATIVE
        # SRT caption track (centered, renders correctly). STYLE_CAPTIONS=overlay opts into the positioned
        # burned overlay once/if the alpha quirk is solved.
        if os.environ.get("STYLE_CAPTIONS") == "overlay":
            slots = [(slot(bt)[0], slot(bt)[1], bt["i"]) for bt in beats if bt["seg_last"] < len(v1)]
            demo_events = []
            for a, b, text in events:
                best_bi, best_ov = None, 0
                for r0, r1, bi in slots:
                    overlap = min(b, r1) - max(a, r0)
                    if overlap > best_ov:
                        best_ov, best_bi = overlap, bi
                ov = ""
                if best_bi is not None:
                    look = beat_look[best_bi]
                    ov = S.ass_pos_override(look[1]) if look[0] == "style" else S.design_pos_override()
                demo_events.append((a, b, ov + str(text)))
            ass = os.path.join(adir, "text-demo.ass")
            K.write_ass(ass, demo_events)
            P.add_text_track("demo·text", ass, hidden=False)
            names.append("demo·text")
        else:
            P.set_subtitle(events, os.path.join(adir, "demo.srt"))   # native centered SRT
            names.append("demo·srt")
    return n, names


def add_styles(P, take, name, events, n_opts=3, active=None, include_designs=True, include_demo=True,
               palette=False):
    """STYLES on a live Premiere sequence. Default path = the auto-pick DEMO over black (V1 video is
    skipped by build_cut(place_v1_video=False)). The hidden inspection-palette (per-style bands you toggle
    to compare) is gated behind `palette=True` and is DEGRADED on Premiere: the MCP's toggle_track_visibility
    only sets track TARGETING, not the eye, so palette bands can't be hidden under the demo — use palette
    mode only WITHOUT the demo (one STYLE_ACTIVE band visible) or open per-style sequences. The clean
    deliverable is the demo, which already applies the per-beat ranked style options."""
    broll_dir = os.path.join(take, "broll")
    plan = json.load(open(os.path.join(broll_dir, "broll_plan.json")))
    beats = plan["beats"]
    v1 = P.v1_clips
    crops = _load_inset_crops(broll_dir)

    def slot(bt):
        i0, i1 = bt["seg_first"], bt["seg_last"]
        ss = v1[i0][0]; se = v1[i1][0] + v1[i1][2]; span = se - ss
        return ss + round(bt["frac0"] * span), ss + round(bt["frac1"] * span)

    from upright_speaker import ensure_upright
    spk_up = P.add_media(ensure_upright(take))
    matte_path = os.path.join(take, "matte", "subject_matte.mov")
    matte = P.add_media(matte_path) if os.path.isfile(matte_path) else None

    styles = [s for s in S.STYLE_ORDER if not (s == "S2" and matte is None)]
    active = active or os.environ.get("STYLE_ACTIVE") or ("S2" if "S2" in styles else styles[0])
    if active not in styles:
        active = styles[0]

    # styles mode: hide the V1 base track (each band has its own speaker; the clean head lives in the
    # NOTE: V1 video was NOT placed (build_cut place_v1_video=False) so the demo composites over black.
    names, total = [], 0

    # Inspection palette (per-style bands). DEGRADED on Premiere — can't hide tracks — so it's opt-in and
    # meant for palette-only runs (include_demo=False, one STYLE_ACTIVE band). Skipped on the demo path.
    if palette:
        for style in styles:
            hidden = True if include_demo else (style != active)
            spk_src = matte if S.STYLE_SPK_SRC[style] == "matte" else spk_up
            nf = spk_src.info["nframes"]
            band = {}
            for role in S.STYLE_ZORDER[style]:
                if role == "spk":
                    t = P.add_video_track(f"{S.STYLE_NAME[style]}·spk")
                    if hidden:
                        P.hide_track(t)
                    band["spk"] = t; names.append(t.name)
                else:
                    band["broll"] = []
                    for k in range(n_opts):
                        t = P.add_video_track(f"{S.STYLE_NAME[style]}·br{k+1}")
                        if hidden or k > 0:           # show only the top-ranked option by default
                            P.hide_track(t)
                        band["broll"].append(t); names.append(t.name)
            for position, src_in, length in v1:
                if src_in >= nf:
                    continue
                L = min(length, nf - src_in)
                if L <= 0:
                    continue
                band["spk"].place(spk_src, position=position, src_in=src_in, length=L,
                                  filters=S.speaker_filters(style, spk_src), verify=False)
                total += 1
            for bt in beats:
                if bt["seg_last"] >= len(v1):
                    continue
                r0, r1 = slot(bt); length = r1 - r0
                if length <= 0:
                    continue
                for k, (kind, path, fit) in enumerate(_candidates(bt, broll_dir)[:n_opts]):
                    m = P.add_media(path)
                    L = min(length, m.info["nframes"])
                    ox, oy = _inset_off(crops, broll_dir, path) if style == "S3" else (0.5, S.BR_OFF)
                    band["broll"][k].place(m, position=r0, src_in=0, length=L,
                                           filters=S.broll_filters(style, m, fit=fit, off=oy, off_x=ox),
                                           verify=False)
                    total += 1
            if events:
                nm = S.STYLE_NAME[style]
                adir = os.path.join(take, "styles"); os.makedirs(adir, exist_ok=True)
                ass = os.path.join(adir, f"text-{nm}.ass")
                tx = S.STYLE_TEXT[nm]
                K.write_ass(ass, events, K.ass_style_line(tx["Alignment"], tx["MarginV"]))
                P.add_text_track(f"{nm}·text", ass, hidden=hidden)
                names.append(f"{nm}·text")

        if include_designs:
            nd, dn = _add_designs(P, plan, slot, broll_dir, hidden=True)
            total += nd; names += dn

    if include_demo and os.environ.get("DEMO") != "0":
        seed = int(os.environ.get("DEMO_SEED", "7"))
        ndm, dmn = add_demo(P, take, beats, slot, v1, spk_up, matte, events, styles, broll_dir,
                            seed=seed, crops=crops)
        total += ndm; names += dmn

    return total, styles, names


def main():
    words_json, take = sys.argv[1], sys.argv[2].rstrip("/")
    name = sys.argv[3] if len(sys.argv) > 3 else "Reel " + os.path.basename(take)
    n_opts = int(sys.argv[4]) if len(sys.argv) > 4 else 3

    P, segs = build_cut(words_json, take, name, place_v1_video=False)   # STYLES: demo composites over black
    from caption_reel import caption_events
    palette = os.environ.get("STYLE_PALETTE") == "1"                    # opt-in inspection bands (no demo, degraded)
    n, styles, names = add_styles(P, take, name, caption_events(words_json, 14), n_opts=n_opts,
                                  include_demo=not palette, palette=palette)
    P.save()
    nvt = len(P.tracks)
    print(f"built STYLES live in Premiere: {n} clips | styles {styles} x {n_opts} opts | {nvt} tracks | seq {P.seq_id}")
    print(f"  tracks: {', '.join(names)}")
    P.mcp.close()


if __name__ == "__main__":
    main()
