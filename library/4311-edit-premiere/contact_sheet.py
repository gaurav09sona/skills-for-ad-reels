#!/usr/bin/env python3
"""
contact_sheet.py — per-beat montage of every (style x b-roll-option) so you can PICK a look per beat
without scrubbing/soloing tracks in Kdenlive.

  python3 contact_sheet.py REFINED_WORDS.json TAKE_DIR [BEAT[,BEAT...]]

For each beat it renders one representative frame for each style (thirds / cutout / inset) x each ranked
b-roll option (br1..brN), via cheap single-frame `melt` renders of a throwaway 2-track project (the
styled speaker + that one styled b-roll), then tiles them with PIL into <TAKE>/styles/contact/
beatNN.png (rows = styles, cols = options, labelled). Thumbnails cost no timeline tracks, so this can
show more than the N options actually stacked on the timeline. Then in Kdenlive: enable the band/option
you picked (or run `kdl_edit.py finalize`). Sets up the melt env itself; needs PIL (Pillow).
"""
import sys, os, json, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kdenlive_xml as K
import styles as S
from cut_from_words import build_cut
from place_styles import _candidates
from PIL import Image, ImageDraw, ImageFont

CELL_W, CELL_H = 270, 480                       # quarter of 1080x1920


def _melt_env():
    app = os.environ.get("KDENLIVE_APP", "/Applications/kdenlive.app")
    env = dict(os.environ)
    env.setdefault("MELT", f"{app}/Contents/MacOS/melt")
    fw = f"{app}/Contents/Frameworks:{app}/Contents/PlugIns/mlt"
    env["DYLD_FALLBACK_LIBRARY_PATH"] = fw + (":" + env["DYLD_FALLBACK_LIBRARY_PATH"]
                                              if env.get("DYLD_FALLBACK_LIBRARY_PATH") else "")
    env["MLT_REPOSITORY"] = f"{app}/Contents/Resources/mlt"
    env["MLT_DATA"] = f"{app}/Contents/Resources/mlt"
    env["MLT_PROFILES_PATH"] = f"{app}/Contents/Resources/mlt/profiles"
    return env, env["MELT"]


def _font(sz):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf"):
        if os.path.isfile(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def _src_at(v1, F):
    for pos, si, ln in v1:
        if pos <= F < pos + ln:
            return si + (F - pos)
    return v1[-1][1]


def add_styles_cell(proj_dir, spk_media_path, broll_path, broll_fit, style, src_in, tmpdir, tag,
                    off=S.BR_OFF, off_x=0.5):
    """Build a 2-track (styled speaker + styled b-roll) project for one cell and return its path. `off`/
    `off_x` are the b-roll cover-crop center (for S3 inset, pass the vision-tuned offset so the rendered
    crop matches the demo; defaults are centered)."""
    P = K.Project(proj_dir, "cell_" + tag)
    spk = P.add_media(spk_media_path)           # footage (S1/S3) or the matte (S2)
    t_spk = P.add_video_track("spk")
    si = min(src_in, spk.info["nframes"] - 1)
    t_spk.place(spk, position=0, src_in=si, length=1, filters=S.speaker_filters(style, spk))
    if broll_path:
        br = P.add_media(broll_path)
        t_br = P.add_video_track("br")
        t_br.place(br, position=0, src_in=0, length=1,
                   filters=S.broll_filters(style, br, fit=broll_fit, off=off, off_x=off_x))
    return P.save(os.path.join(tmpdir, f"cell_{tag}.kdenlive"))


def main():
    refined, take = sys.argv[1], sys.argv[2].rstrip("/")
    only = set(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    broll_dir = os.path.join(take, "broll")
    plan = json.load(open(os.path.join(broll_dir, "broll_plan.json")))
    beats = plan["beats"]

    P, _ = build_cut(refined, take, "contact")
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
    n_opts = 3

    out_dir = os.path.join(take, "styles", "contact")
    os.makedirs(out_dir, exist_ok=True)
    env, melt = _melt_env()
    tmp = tempfile.mkdtemp(prefix="contact_")

    # collect cells to render: (beat, style, opt_idx, kind, broll_path, fit, src_in, mid)
    cells = []
    for bt in beats:
        if (only and bt["i"] not in only) or bt["seg_last"] >= len(v1):
            continue
        r0, r1 = slot(bt)
        if r1 - r0 <= 0:
            continue
        mid = (r0 + r1) // 2
        src_in = _src_at(v1, mid)
        cands = _candidates(bt, broll_dir)[:n_opts]
        for style in style_list:
            for k in range(n_opts):
                kind, path, fit = cands[k] if k < len(cands) else (None, None, "cover")
                cells.append((bt["i"], style, k, kind, path, fit, src_in))

    def render(cell):
        i, style, k, kind, path, fit, src_in = cell
        tag = f"{i:02d}_{style}_{k}"
        spk_src = matte if style == "S2" else spk_up
        kd = add_styles_cell(take, spk_src, path, fit, style, src_in, tmp, tag)
        png = os.path.join(tmp, f"{tag}.png")
        subprocess.run([melt, kd, "in=0", "out=0", f"-consumer", f"avformat:{png}"],
                       env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return (i, style, k, kind, png if os.path.isfile(png) else None)

    print(f"rendering {len(cells)} cells...")
    results = list(ThreadPoolExecutor(max_workers=8).map(render, cells))

    # group by beat -> tile rows=styles, cols=options
    by_beat = {}
    for i, style, k, kind, png in results:
        by_beat.setdefault(i, {})[(style, k)] = (kind, png)
    text_by_i = {b["i"]: b.get("text", "") for b in beats}

    hdr = 46
    lbl = 24
    fb, fl = _font(26), _font(18)
    made = []
    for i in sorted(by_beat):
        grid = by_beat[i]
        W = CELL_W * n_opts
        Hh = hdr + len(style_list) * (CELL_H + lbl)
        sheet = Image.new("RGB", (W, Hh), (18, 18, 18))
        d = ImageDraw.Draw(sheet)
        d.text((8, 10), f"beat {i}: {text_by_i.get(i,'')[:60]}", font=fb, fill=(240, 240, 240))
        y = hdr
        for style in style_list:
            for k in range(n_opts):
                kind, png = grid.get((style, k), (None, None))
                x = k * CELL_W
                if png:
                    im = Image.open(png).convert("RGB").resize((CELL_W, CELL_H))
                    sheet.paste(im, (x, y + lbl))
                else:
                    d.rectangle([x, y + lbl, x + CELL_W, y + lbl + CELL_H], fill=(30, 30, 30))
                tag = f"{S.STYLE_NAME[style]} · br{k+1}" + (f" ({kind})" if kind else " —")
                d.rectangle([x, y, x + CELL_W, y + lbl], fill=(40, 40, 40))
                d.text((x + 4, y + 3), tag, font=fl, fill=(200, 220, 255))
            y += CELL_H + lbl
        outp = os.path.join(out_dir, f"beat{i:02d}.png")
        sheet.save(outp)
        made.append(outp)
    print(f"wrote {len(made)} contact sheets -> {out_dir}")
    for m in made:
        print("  " + m)


if __name__ == "__main__":
    main()
