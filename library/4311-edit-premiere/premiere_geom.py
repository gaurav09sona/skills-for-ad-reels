#!/usr/bin/env python3
"""
premiere_geom.py — Phase 4 (Premiere). Translate the styles.py per-beat STYLE geometry (top-left slot
rects + cover/contain/scale-pos math, authored for kdenlive's qtblend_rect + qtcrop) into Adobe
Premiere's Motion (uniform scale% + center position px) + Crop (% per edge) model.

Empirical model (probed live against Premiere 2026, see PREMIERE_MIGRATION_FEASIBILITY / the plan):
  * set_clip_properties `scale` is NATIVE-PIXEL: scale=100 maps 1 source px -> 1 frame px (a 1080x1920
    source fills exactly; a 626x626 source shows 626x626 centered). So source px -> frame px factor is
    k = scale/100. (A 1024-wide landscape at 100 looks ~full-width only because 1024≈1080 — the SQUARE
    source is what reveals it's native, not contain.)
  * `position` {x,y} is where the source CENTER (the default anchor) lands. Premiere wants it NORMALIZED
    (px/W, py/H; center 0.5,0.5) — premiere_nle._npos() converts; geom works in PIXELS throughout.
    NOTE: requires the local MCP patch that actually emits Position (upstream dropped it silently).
  * crop_clip `top/bottom/left/right` are % of the SOURCE frame; without `zoom` the kept region stays in
    place (transparent outside) — so we crop to the cover region, then Motion-scale/position it.
  * Motion scales the whole (incl. cropped-away/transparent) source about the source center, mapping
    1 source px -> k frame px where k = scale/100. Cover sets k=scov; contain k=sct; scale_pos k=scale.

Public surface MIRRORS styles.py (speaker_filters/broll_filters/broll_slot/design_place_filters and the
ass_* caption-position helpers are reused verbatim from styles) so place_styles_premiere.py reads like
place_styles.py. Each function returns a list of premiere_nle filter dicts (crop()/motion()) that
premiere_nle.Track._apply() applies via crop_clip + set_clip_properties.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import premiere_nle as PN
# Reuse styles.py geometry CONSTANTS + the two pure helpers (cover_source_box, broll_slot) verbatim so
# the layout numbers stay byte-identical to the kdenlive skill; only the FILTER emission differs here.
from styles import (
    W, H, SPK_OFF, BR_OFF,
    S1_SPK_SLOT, S2_BR_SLOT, S2_SPK_SCALE, S2_SPK_CY, S2_SPK_ANCHOR_BOTTOM, S3_BR_SLOT,
    STYLE_ORDER, STYLE_NAME, STYLE_ZORDER, STYLE_SPK_SRC, DESIGN_BAND,
    STYLE_TEXT, DESIGN_TEXT,
    broll_slot, cover_source_box, ass_pos_override, design_pos_override,
)


def _place(media, box_src, slot, k):
    """Given the visible SOURCE-px box (x0,y0,x1,y1) that should fill `slot`, and the source->frame px
    factor k actually used, return (scale%, position{x,y}). scale is NATIVE-pixel (scale=100*k), and Motion
    scales about the source center, so the visible box's source-center maps to slot center =>
    position = slot_center - (box_center - src_center)*k."""
    sw, sh = media.info["width"], media.info["height"]
    x0, y0, x1, y1 = box_src
    bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    sx, sy, slw, slh = slot
    scale = 100.0 * k                       # native-pixel: scale=100 => 1 src px = 1 frame px
    px = (sx + slw / 2.0) - (bcx - sw / 2.0) * k
    py = (sy + slh / 2.0) - (bcy - sh / 2.0) * k
    return scale, {"x": px, "y": py}


def cover(media, slot, off=0.5, off_x=0.5):
    """Cover-crop `media` to fill `slot` (overflow cropped), panned by off_x (0=left..1=right) /
    off (0=top..1=bottom). Premiere analog of styles.cover_filters (qtblend cover + qtcrop)."""
    sw, sh = media.info["width"], media.info["height"]
    box = cover_source_box(sw, sh, slot, off_x=off_x, off_y=off)   # (x0,y0,x1,y1) in source px
    _, _, slw, slh = slot
    scov = max(slw / sw, slh / sh)                                 # cover scale: source px -> frame px
    scale, pos = _place(media, box, slot, k=scov)
    x0, y0, x1, y1 = box
    cr = PN.crop(top=100.0 * y0 / sh, bottom=100.0 * (sh - y1) / sh,
                 left=100.0 * x0 / sw, right=100.0 * (sw - x1) / sw, zoom=False)
    return [cr, PN.motion(scale=scale, position=pos)]


def contain(media, slot):
    """Fit the WHOLE source inside `slot` (CSS object-fit: contain), centered, transparent around it.
    Premiere analog of the qtblend_rect distort=False contain branch (no crop)."""
    sw, sh = media.info["width"], media.info["height"]
    _, _, slw, slh = slot
    sct = min(slw / sw, slh / sh)                                  # contain scale into slot
    box = (0, 0, sw, sh)                                           # whole source visible
    scale, pos = _place(media, box, slot, k=sct)
    return [PN.motion(scale=scale, position=pos)]


def scale_pos(media, scale_native, cx, cy, anchor_bottom=False):
    """Scale the WHOLE media by `scale_native` (relative to native px, like styles.scale_pos_filters) and
    center it on cx, and on cy (or bottom-anchor to the frame). No crop. Used for the S2 cutout."""
    sw, sh = media.info["width"], media.info["height"]
    h = sh * scale_native                                          # rendered height in frame px (k=scale_native)
    scale = 100.0 * scale_native                                   # native-pixel scale
    py = (H - h / 2.0) if anchor_bottom else cy
    return [PN.motion(scale=scale, position={"x": cx, "y": py})]


def design_place_filters():
    """Place a NATIVE 1080x960 design clip into the centre band (DESIGN_BAND, y=480..1440): the source IS
    the band, so scale=100 (contain of a 1080x960 source == 1080x960) centered fills it exactly."""
    x, y, w, h = DESIGN_BAND
    return [PN.motion(scale=100.0, position={"x": x + w / 2.0, "y": y + h / 2.0})]


def speaker_filters(style, media):
    """Mirror styles.speaker_filters: S1 cover into the bottom-third slot; S2 cutout scaled+bottom-anchored;
    S3 upright source already fills 1080x1920 -> place as-is (default scale 100 = fill)."""
    if style == "S1":
        return cover(media, S1_SPK_SLOT, off=SPK_OFF)
    if style == "S2":
        return scale_pos(media, S2_SPK_SCALE, W / 2.0, S2_SPK_CY, anchor_bottom=S2_SPK_ANCHOR_BOTTOM)
    if style == "S3":
        return []
    return []


def broll_filters(style, media, fit="cover", off=BR_OFF, off_x=0.5):
    """Mirror styles.broll_filters: S1/S2/S3 all contain (fit the WHOLE image inside the slot, preserving
    aspect, black/transparent around) — the inset (S3) now scales-to-fit instead of cover-cropping, so the
    whole b-roll image shows over the full-frame talking-head background."""
    if style in ("S1", "S2", "S3"):
        return contain(media, broll_slot(style))
    if fit == "contain":
        return contain(media, broll_slot(style))
    return cover(media, broll_slot(style), off=off, off_x=off_x)
