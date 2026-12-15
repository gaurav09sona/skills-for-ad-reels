#!/usr/bin/env python3
"""
compose_reel_premiere.py — assemble the final reel LIVE in Adobe Premiere from whatever layers are ready.
Premiere port of compose_reel.py (drives premiere_nle via the MCP instead of writing a .kdenlive file).

  python3 compose_reel_premiere.py REFINED_WORDS.json TAKE_DIR [NAME] [chars_per_line=14]

PHASE (env) controls the two-phase hand-edit workflow:
  full   (default) — build the cut + all layers in one pass (original behavior).
  cut    — build ONLY a straight cut (video on V1, audio aligned on A1) and STOP, so you can hand-edit
           the timeline (trim / delete / reorder clips). Leaves the sequence active + saved.
  resume — attach to the user-edited ACTIVE sequence, re-derive timing from the live timeline, then add
           captions + b-roll + cutout + styles aligned to the edits (captions + cutout follow trims/
           deletes/reorders; b-roll/styles follow trims+deletes and contiguous-block moves).

Other env toggles: NO_CAPTIONS=1, NO_BROLL=1, NO_MATTE=1, STYLES=1 (per-beat auto-pick demo — builds
STYLE_REELS=5 distinct styled final-reel sequences by default, seeds DEMO_SEED..DEMO_SEED+N-1),
STYLE_OPTS=N, STYLE_PALETTE=1. Requires Premiere open with the CEP bridge. Leaves the project open (saved).
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import premiere_nle as PN
from build_cut_premiere import build_cut
from cut_from_words import keep_segments


def _skip_frames(take):
    try:
        return int(json.load(open(os.path.join(take, ".sync", "sync.json"))).get("ninja_skip_frames", 0) or 0)
    except Exception:
        return 0


def _add_layers(P, take, name, ev, broll_dir, has_plan, styles_mode):
    """Add caption/b-roll/cutout (or the STYLES demo) onto P, which already carries v1_clips/cut_total.
    Shared by PHASE=full (fresh cut) and PHASE=resume (re-derived from the edited timeline)."""
    layers = []
    if styles_mode:
        from place_styles_premiere import add_styles
        n_opts = int(os.environ.get("STYLE_OPTS", "3"))
        palette = os.environ.get("STYLE_PALETTE") == "1"
        n, sty, names = add_styles(P, take, name, ev or [], n_opts=n_opts,
                                   include_demo=not palette, palette=palette)
        layers.append("styles(%dx%d opts, %d clips)" % (len(sty), n_opts, n))
    else:
        if ev is not None:
            # Flat SRT caption track; brand the look via a saved "jakebeau_ captions" Track Style in
            # Premiere (the scripting DOM exposes no caption-styling API — see SKILL.md).
            P.set_subtitle(ev, os.path.join(take, name + ".srt"))
            layers.append("srt(%d)" % len(ev))
        if not os.environ.get("NO_BROLL") and has_plan:
            from place_broll_premiere import add_broll
            n, used = add_broll(P, broll_dir)
            layers.append("broll(%d clips/%d tracks)" % (n, len(used)))
        if not os.environ.get("NO_MATTE") and os.path.isfile(os.path.join(take, "matte", "subject_matte.mov")):
            from place_subject_premiere import add_subject
            ns = add_subject(P, take)
            layers.append("cutout(%d)" % ns)
    return layers


def _build_styled_reels(refined, take, name, ev, broll_dir, has_plan, clips=None):
    """Build STYLE_REELS distinct styled final-reel sequences (one per seed), each composited over black.
    clips=None -> off the fresh transcript cut (PHASE=full); clips=<edited v1_clips> -> off the hand-edited
    timeline (PHASE=resume) so the audio bed + speaker beats + captions reflect the fine-tuned cut."""
    n_reels = int(os.environ.get("STYLE_REELS", "5"))             # default 5 separate styled reels
    base_seed = int(os.environ.get("DEMO_SEED", "1"))             # seeds base_seed .. base_seed+N-1
    for k in range(n_reels):
        os.environ["DEMO_SEED"] = str(base_seed + k)              # add_styles reads DEMO_SEED per build
        sname = f"{name} style {base_seed + k}"
        # demo composites over black -> no V1 base video (audio + v1_clips still built)
        P, _ = build_cut(refined, take, sname, place_v1_video=False, clips=clips)
        layers = _add_layers(P, take, sname, ev, broll_dir, has_plan, True)
        print(f"styled reel {k + 1}/{n_reels} (seed {base_seed + k}): '{sname} cut' | seq {P.seq_id} | "
              + " + ".join(layers))
        P.save()
        P.mcp.close()


def main():
    refined, take = sys.argv[1], sys.argv[2].rstrip("/")
    name = sys.argv[3] if len(sys.argv) > 3 else "Reel " + os.path.basename(take)
    chars = int(sys.argv[4]) if len(sys.argv) > 4 else 14
    phase = (os.environ.get("PHASE") or "full").strip().lower()

    broll_dir = os.path.join(take, "broll")
    has_plan = os.path.isfile(os.path.join(broll_dir, "broll_plan.json"))
    styles_mode = bool(os.environ.get("STYLES")) and has_plan

    # ---- PHASE 1: straight cut only, then stop for hand-editing ----
    if phase == "cut":
        os.environ.pop("LCUT", None)                      # force the straight cut (single A1 to hand-edit)
        P, segs = build_cut(refined, take, name, place_v1_video=True)
        P.save()
        print(f"PHASE 1 (cut): straight cut built '{name} cut' | seq {P.seq_id} | "
              f"{len(segs)} clips on V1, audio aligned on A1.")
        print("  Hand-edit the timeline in Premiere (trim / delete / reorder), leave it ACTIVE, then run "
              "PHASE=resume to add captions / b-roll / cutout / styles.")
        P.mcp.close()
        return

    # ---- PHASE 2: attach to the edited sequence, re-derive timing, add layers ----
    if phase == "resume":
        skip = _skip_frames(take)
        P = PN.Project(take, name, reuse_active=True)
        live = P.rederive_v1_clips(refined, skip)         # sets P.v1_clips (seg-indexed) + cut_total
        edited_clips = list(P.v1_clips)                   # the hand-edited timing, for STYLES reels
        n_orig, n_live = len(keep_segments(refined)), len(live)
        if n_live != n_orig:
            sys.stderr.write(f"[resume] timeline has {n_live} clips vs {n_orig} cut segments — captions & "
                             f"cutout follow the edit; b-roll/styles follow trims+deletes and contiguous "
                             f"moves (beats split by a reorder are dropped, never misplaced).\n")
        ev = None
        if not os.environ.get("NO_CAPTIONS"):
            from caption_reel import caption_events_from_clips
            ev = caption_events_from_clips(refined, live, skip, chars)

        # STYLES: build the N styled reels OFF the edited cut (separate over-black sequences), not onto it.
        if styles_mode:
            P.mcp.close()
            _build_styled_reels(refined, take, name, ev, broll_dir, has_plan, clips=edited_clips)
            return

        layers = ["resume(%d live clips)" % n_live] + _add_layers(P, take, name, ev, broll_dir, has_plan, False)
        P.save()
        print(f"PHASE 2 (resume): layered onto '{name}' | seq {P.seq_id}")
        print("  layers: " + " + ".join(layers))
        P.mcp.close()
        return

    ev = None
    if not os.environ.get("NO_CAPTIONS"):
        from caption_reel import caption_events
        ev = caption_events(refined, chars)

    # ---- STYLES (full): N styled reels off the fresh transcript cut (clips=None) ----
    if styles_mode:
        _build_styled_reels(refined, take, name, ev, broll_dir, has_plan, clips=None)
        return

    # ---- full one-shot (original behavior) ----
    P, segs = build_cut(refined, take, name, place_v1_video=True)
    layers = ["cut(%d clips)" % len(segs)] + _add_layers(P, take, name, ev, broll_dir, has_plan, False)
    P.save()
    print(f"composed '{name}' live in Premiere | seq {P.seq_id}")
    print("  layers: " + " + ".join(layers))
    P.mcp.close()


if __name__ == "__main__":
    main()
