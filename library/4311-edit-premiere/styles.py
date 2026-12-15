#!/usr/bin/env python3
"""
styles.py — the 3 per-beat STYLE layouts (geometry presets) + the slot -> (avfilter.crop, qtblend)
parameter math. place_styles.py builds the timeline bands from these; everything stays LIVE (real
filters), so each layer is movable/tweakable in Kdenlive.

All geometry is in the 1080x1920 project frame. Sources arrive UPRIGHT already (speaker via
upright_speaker.py / the RVM matte; b-roll photos are normal images), so styling is just cover-crop +
scale/position — no rotation here. Tune the constants below from rendered frames.

The 3 styles (from the user's sketch):
  S1 thirds — b-roll cover-cropped to the TOP TWO thirds; speaker FOOTAGE cover-cropped to the BOTTOM
              third (they abut); text overlays the lower area.
  S2 cutout — b-roll FULL-FRAME background (cover); speaker CUTOUT (RVM matte) scaled ~66% and
              bottom-anchored (~33% from the bottom); text low.
  S3 inset  — speaker FOOTAGE full-frame background; b-roll INSET cover-cropped ~880x495, centered
              ~33% from the bottom; text above the head.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kdenlive_xml as K

W, H = K.WIDTH, K.HEIGHT                       # 1080 x 1920

# --- vertical cover-crop offsets (0=top, 0.5=center, 1=bottom) -----------------
SPK_OFF = 0.38                                 # speaker panel: lower value = more headroom (show higher)
BR_OFF = 0.5                                   # b-roll: center crop

# --- S1 thirds ----------------------------------------------------------------
S1_SPK_H = 768                                 # talking-head panel height (40% of 1920)
S1_BR_SLOT = (0, 0, W, H - S1_SPK_H)          # top 60% (b-roll)
S1_SPK_SLOT = (0, H - S1_SPK_H, W, S1_SPK_H)  # bottom 40% (talking head)
# --- S2 cutout ----------------------------------------------------------------
S2_BR_SLOT = (0, 0, W, H)                      # full-frame background (cover)
S2_SPK_SCALE = 0.66                            # cutout scale
S2_SPK_CY = 1286                               # cutout vertical center (~33% from bottom) [unused if bottom-anchored]
S2_SPK_ANCHOR_BOTTOM = True                    # anchor the cutout to the frame bottom (feet at the edge)
# --- S3 inset -----------------------------------------------------------------
S3_BR_W, S3_BR_H = 880, 495                    # inset size (~16:9)
S3_BR_SLOT = ((W - S3_BR_W) // 2, 1286 - S3_BR_H // 2, S3_BR_W, S3_BR_H)   # centered, ~33% from bottom

STYLE_ORDER = ["S1", "S2", "S3"]
STYLE_NAME = {"S1": "thirds", "S2": "cutout", "S3": "inset"}

# Per-style CAPTION placement (the user's spec), as ASS Style overrides applied to each finalized
# style file's sidecar so the (still-editable) subtitle lands in the right spot for that layout:
#   ASS Alignment = numpad (2=bottom-center, 5=middle-center, 8=top-center); MarginV = px from that edge.
#   thirds -> 30% from top (y~576) | cutout -> 30% from top (y~576) | inset -> 20% from top (y~384)
STYLE_TEXT = {
    "thirds": {"Alignment": 8, "MarginV": 576},    # 30% from top (top 60% b-roll, bottom 40% head)
    "cutout": {"Alignment": 8, "MarginV": 576},    # 30% from top (b-roll full-frame background)
    "inset":  {"Alignment": 8, "MarginV": 384},    # 20% from top (talking-head full-frame background)
}
# demo: a beat showing a full-frame DESIGN diagram puts its caption dead-center
DESIGN_TEXT = {"Alignment": 5, "MarginV": 0}
# Designs render NATIVELY at 1080x960 (a "short" overlay video authored for that exact canvas — see the
# plan_broll TEMPLATE). At placement they're composited into the vertical MIDDLE of the 1080x1920 frame
# (DESIGN_BAND, a 1080x960 rect at y=480..1440) so the top + bottom 25% stay empty. No crop needed — the
# source is already 960 tall; qtblend just offsets it down by 480 and the area around it stays transparent.
DESIGN_BAND = (0, H // 4, W, H // 2)                 # (0, 480, 1080, 960) centered band
# z-order of (speaker, broll) WITHIN a band, bottom -> top
STYLE_ZORDER = {"S1": ["spk", "broll"], "S2": ["broll", "spk"], "S3": ["spk", "broll"]}
# speaker source per style: 'upright' opaque footage, or 'matte' (RVM cutout with alpha)
STYLE_SPK_SRC = {"S1": "upright", "S2": "matte", "S3": "upright"}


def cover_filters(media, slot, off=0.5, off_x=0.5):
    """Cover-crop `media` into the slot, fully LIVE and in fixed profile coords:
      1) qtblend scales the source (preserving aspect) so it COVERS the slot, panned horizontally by
         `off_x` (0=left .. 1=right) and vertically by `off` (0=top .. 1=bottom) for framing;
      2) qtcrop masks the overflow to the slot rectangle (transparent outside).
    Both work in 1080x1920 profile coords, so it's resolution-independent and avoids avfilter.crop's
    frame-size change (which would make qtblend's rect go relative to the crop and mis-place insets)."""
    sx, sy, slw, slh = slot
    sw, sh = media.info["width"], media.info["height"]
    scale = max(slw / sw, slh / sh)            # cover: fill the slot, overflow allowed
    dw = round(sw * scale)
    dh = round(sh * scale)
    x = round(sx - (dw - slw) * off_x)         # pan horizontally (0.5 = centered)
    y = round(sy - (dh - slh) * off)           # pan vertically: off picks which band shows
    return [K.qtblend_rect(f"{x} {y} {dw} {dh} 1", distort=False),
            K.qtcrop(slot)]


def cover_source_box(src_w, src_h, slot, off_x=0.5, off_y=0.5):
    """The SOURCE-pixel rectangle (x0, y0, x1, y1) that a cover-crop into `slot` actually shows, at the
    given pan. Mirror of cover_filters' math in source space, so a PIL preview crop matches exactly what
    qtblend+qtcrop will render — used by inset_crops.py to show the model the real inset framing."""
    _, _, slw, slh = slot
    scale = max(slw / src_w, slh / src_h)
    cw, ch = slw / scale, slh / scale          # visible source region (slot's aspect)
    x0 = (src_w - cw) * off_x
    y0 = (src_h - ch) * off_y
    return (round(x0), round(y0), round(x0 + cw), round(y0 + ch))


def scale_pos_filters(media, scale, cx, cy, anchor_bottom=False):
    """[qtblend] that scales the WHOLE media by `scale` (no crop — keeps the full cutout) and positions
    it: centered horizontally on cx, vertically centered on cy (or bottom-anchored to the frame)."""
    sw, sh = media.info["width"], media.info["height"]
    w = round(sw * scale)
    h = round(sh * scale)
    x = round(cx - w / 2.0)
    y = (H - h) if anchor_bottom else round(cy - h / 2.0)
    return [K.qtblend_rect(f"{x} {y} {w} {h} 1", distort=False)]


def speaker_filters(style, media):
    if style == "S1":
        return cover_filters(media, S1_SPK_SLOT, off=SPK_OFF)
    if style == "S2":
        return scale_pos_filters(media, S2_SPK_SCALE, W / 2.0, S2_SPK_CY,
                                 anchor_bottom=S2_SPK_ANCHOR_BOTTOM)
    if style == "S3":
        return []                              # upright source already fills 1080x1920 -> place as-is
    return []


def broll_slot(style):
    return {"S1": S1_BR_SLOT, "S2": S2_BR_SLOT, "S3": S3_BR_SLOT}[style]


def _pos_override(an, mv):
    r"""Inline ASS override `{\anN\pos(x,y)}` — \an sets the anchor (numpad), \pos puts it at (x,y) in
    1080x1920. an 8 = from top (y=mv), 2 = from bottom (y=H-mv), 5 = vertical center."""
    x = W // 2
    y = H // 2 if an == 5 else (mv if an == 8 else H - mv)
    return r"{\an%d\pos(%d,%d)}" % (an, x, y)


def ass_pos_override(style_key):
    """Caption override at THIS style's text spot (STYLE_TEXT), for the demo's mixed-style text track
    where each beat needs its own position (a single Style line can't vary per event)."""
    tx = STYLE_TEXT[STYLE_NAME[style_key]]
    return _pos_override(tx["Alignment"], tx["MarginV"])


def design_pos_override():
    """Caption override for a demo beat showing a full-frame design diagram — dead-center (DESIGN_TEXT)."""
    return _pos_override(DESIGN_TEXT["Alignment"], DESIGN_TEXT["MarginV"])


def design_place_filters():
    """Place a NATIVE 1080x960 design clip into the CENTRE of the 1080x1920 frame (DESIGN_BAND, y=480),
    so the top + bottom 25% stay empty. qtblend offsets the 960-tall source down by 480 at full size (no
    scale/crop — the source already IS the band); the area outside keeps the .mov's alpha (video/black
    shows through). Used for designs in BOTH the options palette (_add_designs) and the demo."""
    x, y, w, h = DESIGN_BAND
    return [K.qtblend_rect(f"{x} {y} {w} {h} 1", distort=False)]


def broll_filters(style, media, fit="cover", off=BR_OFF, off_x=0.5):
    """cover = cover-crop the photo to fill the slot (photos/screenshots), panned by off/off_x;
    contain = fit the WHOLE asset inside the slot preserving aspect (CSS object-fit: contain), centered,
    transparent (->black) around it — no crop. thirds (S1), cutout (S2, b-roll = full-frame background)
    AND inset (S3) all use contain so the whole image shows; logos / text cards rely on it too (cropping
    would ruin them). (Inset scales-to-fit rather than cropping, so off/off_x no longer cut the image.)"""
    if style in ("S1", "S2", "S3"):
        fit = "contain"                        # all beats: fit the whole image, black around (no crop)
    sx, sy, slw, slh = broll_slot(style)
    if fit == "contain":
        return [K.qtblend_rect(f"{sx} {sy} {slw} {slh} 1", distort=False)]
    return cover_filters(media, broll_slot(style), off=off, off_x=off_x)
