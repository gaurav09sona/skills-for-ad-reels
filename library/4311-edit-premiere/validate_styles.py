#!/usr/bin/env python3
"""
validate_styles.py — Phase 4 (Premiere) STYLE-geometry go/no-go. Renders each layout
(S1 thirds / S2 cutout / S3 inset / design band) into its OWN throwaway Premiere sequence via the
premiere_geom translation of styles.py, exports a frame of each, and writes them to OUT_DIR for
inspection/measurement against the styles.py numeric spec (slot rects). This is the gate that must pass
before porting full STYLES assembly (place_styles_premiere.py).

  python3 validate_styles.py TAKE_DIR [OUT_DIR]

Each style gets a FRESH sequence (one import_fcp_xml each) so there is zero cross-region bleed — Premiere
gives placed stills a long default duration, so sharing tracks across time regions is unsafe. To make the
geometry unambiguous we use two OPAQUE, visually-distinct sources whose dims match the pipeline roles:
  speaker = a 1080x1920 screenshot (frame-aspect, like the upright speaker) — renders DARK,
  b-roll   = a landscape photo (needs real cover/contain math)            — renders as the photo,
plus a synthesized 1080x960 design card (OUT_DIR/design_card.png) with a magenta border to read the band
edges. (The live alpha cutout + real matte were already proven compositing-correct in Phase 2; here we
isolate GEOMETRY, so opaque stand-ins are clearer than the alpha matte.)

NOTE: the plan called for a pixel-diff vs a kdenlive `melt` reference; given Phase 2 was gated by direct
export_frame inspection (and melt-reference generation is heavy + env-fragile), this renders the layouts
for visual/measured comparison against the spec instead.
"""
import sys, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import premiere_nle as PN
import premiere_geom as G
from styles import STYLE_ZORDER, STYLE_NAME


def _first(take, *rels):
    for r in rels:
        for p in sorted(glob.glob(os.path.join(take, r))):
            if os.path.isfile(p):
                return p
    return None


def _export(P, tag, t, out_dir):
    base = os.path.join(out_dir, "style_" + tag)
    for f in glob.glob(base + "*"):
        os.remove(f)
    P.mcp.call("export_frame", sequenceId=P.seq_id, time=t, outputPath=base + ".png", format="png")
    got = sorted(glob.glob(base + "*"), key=os.path.getmtime)
    print(f"  {tag} -> {[os.path.basename(g) for g in got]}")


def render_one(mcp, out_dir, name, place_fn):
    """Fresh sequence per layout; place_fn(P, vlo, vhi) places that layout's clips at time 0."""
    P = PN.Project(out_dir, "STYLEVALIDATE_" + name, mcp=mcp)
    vlo = P.add_video_track("lo")        # lower z (index 0)
    vhi = P.add_video_track("hi")        # upper z (index 1), composites over lo
    place_fn(P, vlo, vhi)
    _export(P, name, 0.5, out_dir)
    return P


def main():
    take = sys.argv[1].rstrip("/")
    out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(take, ".style_validate")
    os.makedirs(out_dir, exist_ok=True)

    spk_src = _first(take, "broll/screenshots/shot*.png")            # opaque 1080x1920 speaker stand-in
    br_src = _first(take, "broll/web_images/img*.png")               # landscape b-roll photo
    design = _first(out_dir, "design_card.png")
    if not spk_src or not br_src:
        raise SystemExit(f"need a 1080x1920 screenshot ({spk_src}) and a b-roll photo ({br_src})")

    mcp = PN.MCPClient()

    def place(track, media, filters):
        track.place(media, position=0, src_in=0, length=120, filters=filters, verify=False)

    def style_placer(style):
        def fn(P, vlo, vhi):
            spk = P.add_media(spk_src)
            br = P.add_media(br_src)
            roles = {"spk": (spk, G.speaker_filters(style, spk)),
                     "broll": (br, G.broll_filters(style, br, fit="cover"))}
            lower, upper = STYLE_ZORDER[style]
            place(vlo, *roles[lower])
            place(vhi, *roles[upper])
        return fn

    def design_placer(P, vlo, vhi):
        dz = P.add_media(design)
        place(vlo, dz, G.design_place_filters())

    print("sources: spk", spk_src.split("/")[-1], "| broll", br_src.split("/")[-1])
    for style in ("S1", "S2", "S3"):
        render_one(mcp, out_dir, f"{style}_{STYLE_NAME[style]}", style_placer(style))
    if design:
        render_one(mcp, out_dir, "design", design_placer)

    mcp.close()
    print(f"wrote style frames to {out_dir}")


if __name__ == "__main__":
    main()
