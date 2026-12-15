#!/usr/bin/env python3
"""
rank_styles.py — vision-rank the per-beat DEMO look instead of picking it at random.

  python3 rank_styles.py REFINED_WORDS.json TAKE_DIR [N_OPTS]   (needs ANTHROPIC_API_KEY)

For each beat the auto-pick demo (place_styles.add_demo) used to choose a style uniformly at random.
This instead RENDERS every candidate look for the beat — each (style x b-roll-option) combination plus
any full-frame design that covers the beat — as a cheap single `melt` frame (the same throwaway cell the
contact sheet uses), then asks the vision model to rank them HEAD-TO-HEAD by (1) how well the layout +
image fit what the creator is saying and (2) how good they look. The winner per beat is written to
<TAKE>/styles/demo_picks.json, which add_demo reads to place the chosen (style, b-roll-option) — or the
chosen design — for the final reel.

Degrades gracefully: no ANTHROPIC_API_KEY, no Pillow, or DEMO_RANK=0 -> writes nothing and exits 0, so
add_demo falls back to its seeded-random pick exactly as before. Sets up the melt env itself.
"""
import sys, os, json, base64, io, subprocess, tempfile
import lf_trace  # noqa: F401  opt-in Langfuse tracing (no-op unless configured)
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kdenlive_xml as K
import styles as S
from cut_from_words import build_cut
from place_styles import _candidates, _load_inset_crops, _inset_off
# add_styles_cell / _melt_env / _src_at are imported from contact_sheet inside main() — contact_sheet
# imports Pillow at module top, so defer it until after the graceful no-Pillow check.

MODEL = "claude-opus-4-8"
IMG_MAX = 768                                   # downscale cells for the vision call (vertical 9:16)

SYS = """You are an art director choosing the single best LOOK for one moment of a vertical 1080x1920
Instagram Reel. The talking head is the creator; the b-roll is supporting imagery. You are shown several
candidate looks for the SAME moment — each is a (layout x b-roll-image) combination, or a full-frame
design graphic. Rank them HEAD-TO-HEAD by two things, weighted together:
1) CONTENT FIT — does this layout + image actually make sense for what the creator is SAYING right now?
   The b-roll should be on-topic and support the point; a full-frame design fits an explainer/data
   moment; a talking-head-forward layout fits a personal/opinion moment.
2) VISUAL QUALITY — composition and legibility relative to the others: the creator's face/subject isn't
   awkwardly cropped, the b-roll is readable and not mangled by the crop, nothing important is clipped at
   the frame edge, and the whole frame reads cleanly on a phone.
Score each candidate 0-100 (higher = better) with a short concrete reason, and return the index of the
single best one as `winner`. Judge ONLY what you can see in each candidate image."""

SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "winner": {"type": "integer", "description": "index of the single best candidate"},
        "ranking": {"type": "array", "description": "all candidates, best first", "items": {
            "type": "object", "additionalProperties": False,
            "properties": {
                "index": {"type": "integer", "description": "the candidate's [n] index"},
                "score": {"type": "integer", "description": "0-100, higher is better"},
                "reason": {"type": "string", "description": "a few words: why it ranks here"},
            }, "required": ["index", "score", "reason"]}},
    }, "required": ["winner", "ranking"],
}


def _fit(size, m):
    w, h = size
    if max(w, h) <= m:
        return size
    s = m / float(max(w, h))
    return (max(1, round(w * s)), max(1, round(h * s)))


def _img_block(Image, png):
    im = Image.open(png).convert("RGB")
    im = im.resize(_fit(im.size, IMG_MAX))
    buf = io.BytesIO(); im.save(buf, format="PNG")
    data = base64.standard_b64encode(buf.getvalue()).decode()
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}}


def _design_cell(proj_dir, design_path, src_in, tmpdir, tag):
    """One-track cell for a design, placed in the centre band over black exactly as the demo composites
    it (S.design_place_filters), so the ranked frame matches what the demo will show."""
    P = K.Project(proj_dir, "dcell_" + tag)
    m = P.add_media(design_path)
    t = P.add_video_track("design")
    si = min(max(0, src_in), m.info["nframes"] - 1)
    t.place(m, position=0, src_in=si, length=1, filters=S.design_place_filters())
    return P.save(os.path.join(tmpdir, f"dcell_{tag}.kdenlive"))


def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    refined, take = sys.argv[1], sys.argv[2].rstrip("/")
    n_opts = int(sys.argv[3]) if len(sys.argv) > 3 else int(os.environ.get("STYLE_OPTS", "3"))
    broll_dir = os.path.join(take, "broll")
    out_dir = os.path.join(take, "styles"); os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "demo_picks.json")
    plan_path = os.path.join(broll_dir, "broll_plan.json")

    if os.environ.get("DEMO_RANK") == "0":
        print("DEMO_RANK=0 -> skipped style ranking (demo uses seeded random)"); return
    if not os.path.isfile(plan_path):
        print("no broll_plan.json; nothing to rank"); return
    try:
        from PIL import Image
    except Exception:
        print("Pillow not available -> skipped style ranking (demo uses seeded random)"); return
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("no ANTHROPIC_API_KEY -> skipped style ranking (demo uses seeded random)"); return
    import anthropic
    from plan_broll import call_json
    from contact_sheet import add_styles_cell, _melt_env, _src_at   # needs Pillow (checked above)
    client = anthropic.Anthropic()

    plan = json.load(open(plan_path))
    beats = plan["beats"]
    designs = plan.get("designs", [])
    beat_by_i = {b["i"]: b for b in beats}

    P, _ = build_cut(refined, take, "rank")
    v1 = P.v1_clips

    def slot(bt):
        i0, i1 = bt["seg_first"], bt["seg_last"]
        ss = v1[i0][0]; se = v1[i1][0] + v1[i1][2]; span = se - ss
        return ss + round(bt["frac0"] * span), ss + round(bt["frac1"] * span)

    from upright_speaker import ensure_upright
    spk_up = ensure_upright(take)
    matte = os.path.join(take, "matte", "subject_matte.mov")
    has_matte = os.path.isfile(matte)
    style_list = [s for s in S.STYLE_ORDER if not (s == "S2" and not has_matte)]
    crops = _load_inset_crops(broll_dir)

    def design_path(dz):                                  # same join add_demo uses
        return os.path.join(broll_dir, dz.get("mov") or dz.get("mp4") or "")

    # ---- enumerate candidates per beat (style x option, + covering designs) ----------------------------
    by_beat = {}                                         # beat i -> [cand dicts]
    cells = []                                           # flat render queue: (cand, render-spec)
    for bt in beats:
        if bt["seg_last"] >= len(v1):
            continue
        r0, r1 = slot(bt)
        if r1 - r0 <= 0:
            continue
        mid = (r0 + r1) // 2
        src_in = _src_at(v1, mid)
        opts = _candidates(bt, broll_dir)[:n_opts] or [(None, None, "cover")]   # speaker-only if no b-roll
        cands = []
        for style in style_list:
            spk_src = matte if S.STYLE_SPK_SRC[style] == "matte" else spk_up
            for k, (kind, path, fit) in enumerate(opts):
                ox, oy = _inset_off(crops, broll_dir, path) if (style == "S3" and path) else (0.5, S.BR_OFF)
                label = f"{S.STYLE_NAME[style]} + " + (kind if kind else "speaker only")
                c = {"kind": "style", "style": style, "opt": k, "design_key": None,
                     "label": label, "png": None}
                cands.append(c)
                cells.append((c, ("style", spk_src, path, fit, style, src_in, oy, ox)))
        # designs covering this beat compete as full-frame candidates
        for dz in designs:
            if not (dz.get("start_beat", 0) <= bt["i"] <= dz.get("end_beat", -1)):
                continue
            dp = design_path(dz)
            if not os.path.isfile(dp):
                continue
            dstart = slot(beat_by_i[dz["start_beat"]])[0]
            di = max(0, r0 - dstart)
            key = dz.get("mov") or dz.get("mp4")
            c = {"kind": "design", "style": None, "opt": None, "design_key": key,
                 "label": "design: " + (dz.get("concept", "") or key)[:50], "png": None}
            cands.append(c)
            cells.append((c, ("design", dp, di)))
        if cands:
            by_beat[bt["i"]] = cands

    if not cells:
        json.dump({}, open(out_path + ".tmp", "w")); os.replace(out_path + ".tmp", out_path)
        print(f"no placeable beats -> wrote empty {out_path}"); return

    env, melt = _melt_env()
    tmp = tempfile.mkdtemp(prefix="rank_")

    def render(item):
        c, spec = item
        tag = f"{id(c):x}"
        if spec[0] == "style":
            _, spk_src, path, fit, style, src_in, oy, ox = spec
            kd = add_styles_cell(take, spk_src, path, fit, style, src_in, tmp, tag, off=oy, off_x=ox)
        else:
            _, dp, di = spec
            kd = _design_cell(take, dp, di, tmp, tag)
        png = os.path.join(tmp, f"{tag}.png")
        subprocess.run([melt, kd, "in=0", "out=0", "-consumer", f"avformat:{png}"],
                       env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        c["png"] = png if os.path.isfile(png) else None

    print(f"rendering {len(cells)} candidate frames across {len(by_beat)} beats...")
    list(ThreadPoolExecutor(max_workers=8).map(render, cells))

    # ---- one vision ranking call per beat -------------------------------------------------------------
    picks = {}
    for i in sorted(by_beat):
        cands = [c for c in by_beat[i] if c["png"]]
        if not cands:
            print(f"  beat{i:2}: no rendered candidates -> random fallback"); continue
        beat_text = beat_by_i[i].get("text", "")
        content = [{"type": "text", "text": f'Vertical 1080x1920 reel. At this moment the creator says: '
                    f'"{beat_text}". Candidate looks for THIS moment (each is one layout x b-roll image, '
                    f'or a full-frame design). Rank them head-to-head.'}]
        for idx, c in enumerate(cands):
            content.append({"type": "text", "text": f"[{idx}] {c['label']}"})
            content.append(_img_block(Image, c["png"]))
        content.append({"type": "text", "text": "Return the winner index and a ranking of all candidates."})
        try:
            v = call_json(client, SYS, SCHEMA, content)
        except Exception as e:
            print(f"  beat{i:2}: rank error ({type(e).__name__}) -> random fallback"); continue
        ranking = v.get("ranking", [])
        w = v.get("winner", 0)
        if not isinstance(w, int) or not (0 <= w < len(cands)):
            w = 0
        win = cands[w]
        score = next((r.get("score") for r in ranking if r.get("index") == w), None)
        reason = next((r.get("reason", "") for r in ranking if r.get("index") == w), "")
        # best STYLE candidate too — add_demo uses it when a design doesn't end up owning this beat's span
        best_style = None
        for r in sorted(ranking, key=lambda x: -(x.get("score") or 0)):
            ix = r.get("index")
            if isinstance(ix, int) and 0 <= ix < len(cands) and cands[ix]["kind"] == "style":
                best_style = {"style": cands[ix]["style"], "opt": cands[ix]["opt"]}; break
        if best_style is None:
            sc = next((c for c in cands if c["kind"] == "style"), None)
            if sc:
                best_style = {"style": sc["style"], "opt": sc["opt"]}
        picks[str(i)] = {"kind": win["kind"], "style": win["style"], "opt": win["opt"],
                         "design_key": win["design_key"], "label": win["label"],
                         "best_style": best_style, "score": score, "reason": reason,
                         "ranking": [{"label": cands[r["index"]]["label"] if isinstance(r.get("index"), int)
                                      and 0 <= r["index"] < len(cands) else "?",
                                      "score": r.get("score"), "reason": r.get("reason", "")}
                                     for r in ranking]}
        print(f"  beat{i:2}: {win['label']}"
              + (f" ({score})" if score is not None else "") + f"  — {(reason or '')[:60]}")

    tmpf = out_path + ".tmp"
    json.dump(picks, open(tmpf, "w"), indent=1)
    os.replace(tmpf, out_path)
    print(f"wrote {out_path}: ranked {len(picks)}/{len(by_beat)} beats")


if __name__ == "__main__":
    main()
