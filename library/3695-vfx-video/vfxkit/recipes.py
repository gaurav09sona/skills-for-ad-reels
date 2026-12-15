"""High-level recipes — one call = a polished, production-grade result.

These bake in the "polish" (rich layered backgrounds, per-letter kinetic text
with gradient + glow, a sheen that's masked to the letters, Ken Burns, a
cinematic grade, physics trails) so you DON'T have to compose dozens of
primitives correctly. This is the recommended path — especially when you want
reliable, good-looking output without hand-tuning.

Typical full video in ~6 lines::

    import vfxkit as vk
    from vfxkit import recipes as rx, palettes
    def build():
        pal = palettes.get("aurora")
        comp = vk.Composition(1920, 1080, fps=30, duration=8.5, bg=pal.bg_gradient(1920, 1080))
        rx.rich_background(comp, "aurora")
        txt = rx.kinetic_text(comp, "Gorden", palette="aurora")
        rx.text_shine(comp, txt, t0=txt["settle"] + 0.2)
        rx.cinematic_grade(comp)
        return comp
"""
from __future__ import annotations

import os
from typing import Optional

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

from . import effects as fx
from . import palettes
from .easing import ease_out_cubic, spring
from .layer import ImageLayer, Layer, ShapeLayer, TextLayer
from .shapes import find_font, linear_gradient, to_float

_BOLD_FONTS = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Impact.ttf",
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def _bold_font_path(font: Optional[str]) -> Optional[str]:
    if font and os.path.exists(font):
        return font
    return next((p for p in _BOLD_FONTS if os.path.exists(p)), None)


# ----------------------------------------------------------------------------
# Backgrounds
# ----------------------------------------------------------------------------

def rich_background(comp, palette="aurora", *, beams=True, bokeh=True, particles=True,
                    intensity=1.0, seed=0):
    """Add a layered living background: colored bokeh orbs + rotating color-cycling
    god-ray beams + a twinkling particle field. Cheap (blurred layers use ss=1)."""
    pal = palettes.get(palette) if isinstance(palette, str) else palette
    W, H = comp.width, comp.height
    cx, cy = W / 2, H / 2
    rng = np.random.default_rng(seed)

    if bokeh:
        nb = int(20 * intensity)
        P = rng.uniform([0, 0], [W, H], (nb, 2))
        R = rng.uniform(110, 320, nb)
        V = rng.uniform(6, 22, nb)
        Ph = rng.uniform(0, 6.28, nb)
        C = [pal.grad(float(rng.uniform(0, 1))) for _ in range(nb)]

        def draw_bokeh(t, cv):
            for (x, y), r, v, ph, col in zip(P, R, V, Ph, C):
                xx = x + 60 * np.sin(t * 0.12 + ph)
                yy = (y - v * t) % (H + 600) - 300
                cv.disc(xx, yy, r, (*col, 0.16 * intensity))
        comp.add(ShapeLayer(draw_bokeh, blend="screen", ss=1).fx(fx.blur(60, downsample=4)))

    if beams:
        def draw_beams(t, cv):
            n, Lr = 16, max(W, H) * 1.3
            for i in range(n):
                a = t * 0.18 + i * 2 * np.pi / n
                col = pal.grad((i / n + t * 0.05) % 1.0)
                inten = max(0.0, (0.07 + 0.05 * np.sin(t * 0.8 + i)) * intensity)
                p1 = (cx + Lr * np.cos(a - 0.022), cy + Lr * np.sin(a - 0.022))
                p2 = (cx + Lr * np.cos(a + 0.022), cy + Lr * np.sin(a + 0.022))
                cv.polygon([(cx, cy), p1, p2], (*col, inten))
        comp.add(ShapeLayer(draw_beams, blend="screen", ss=1).fx(fx.glow(0.04, 36, 0.9)))

    if particles:
        nP = int(150 * intensity)
        P = rng.uniform([0, 0], [W, H], (nP, 2))
        S = rng.uniform(0.8, 4.0, nP)
        V = rng.uniform(4, 22, nP)
        Ph = rng.uniform(0, 6.28, nP)
        Tw = rng.uniform(0.6, 2.2, nP)
        C = [pal.grad(float(rng.uniform(0, 1))) if rng.random() < 0.5 else (0.85, 0.92, 1.0)
             for _ in range(nP)]

        def draw_particles(t, cv):
            for (x, y), s, v, ph, tw, col in zip(P, S, V, Ph, Tw, C):
                yy = (y - v * t) % H
                xx = x + 14 * np.sin(t * 0.4 + ph)
                a = 0.35 + 0.5 * abs(np.sin(t * tw + ph))
                cv.disc(xx, yy, s, (*col, a * 0.7))
        comp.add(ShapeLayer(draw_particles, blend="screen", ss=2).fx(fx.glow(0.2, 8, 1.0)))
    return comp


# ----------------------------------------------------------------------------
# Kinetic text (per-letter entrance + word-wide gradient + glow)
# ----------------------------------------------------------------------------

def _letter_image(ch, font, ascent, descent, c0, c1, size):
    pad = int(0.18 * size)
    gw = int(round(ImageDraw.Draw(Image.new("RGBA", (8, 8))).textlength(ch, font=font)))
    w, h = gw + 2 * pad, ascent + descent + 2 * pad
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad, pad + ascent), ch, font=font, fill=(255, 255, 255, 255), anchor="ls")
    arr = to_float(img)
    g = linear_gradient(w, h, c0, c1, 0)
    arr[..., :3] = g[..., :3]
    return arr, gw


def kinetic_text(comp, text, *, palette="aurora", size=300, y=None, start=0.4, stagger=0.10,
                 entrance=0.85, font=None, cjk=False, glow=True, shadow=True, halo=True,
                 hold_to=None, fade_out=True):
    """Letters fly in one by one (rise + scale + rotate, spring), filled with a
    word-wide gradient from ``palette``, with per-letter glow + drop shadow and an
    optional soft glow halo behind. Returns a dict with ``mask`` (word alpha),
    ``left/right/total/y`` (layout) and ``settle`` (time the word is fully in)."""
    pal = palettes.get(palette) if isinstance(palette, str) else palette
    W, H = comp.width, comp.height
    cx, cy = W / 2, H / 2
    by = cy if y is None else y
    fpath = _bold_font_path(font)
    fnt = find_font(size, cjk=cjk, path=fpath)
    ascent, descent = fnt.getmetrics()
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    glyph_w = [d.textlength(ch, font=fnt) for ch in text]
    track = 0.04 * size
    total = sum(glyph_w) + track * (len(text) - 1)
    left = cx - total / 2
    n = len(text)
    settle = start + (n - 1) * stagger + entrance
    if hold_to is None:
        hold_to = max(settle + 0.5, comp.duration - 0.9)
    word_mask = np.zeros((H, W), np.float32)

    if halo:
        def draw_halo(t, cv):
            col = pal.grad((np.sin(t * 0.35) + 1) / 2)
            pulse = 0.10 + 0.05 * (0.5 + 0.5 * np.sin(t * 1.0))
            cv.rect(cx - total / 2 - 140, by - size * 0.85, cx + total / 2 + 140, by + size * 0.85,
                    (*col, pulse), radius=240)
        hl = ShapeLayer(draw_halo, blend="screen", ss=1).fx(fx.blur(90, downsample=4))
        hl.opacity.key(start, 0).key(settle + 0.2, 1, "ease_out_cubic")
        if fade_out:
            hl.opacity.key(hold_to, 1).key(comp.duration, 0, "ease_in_cubic")
        comp.add(hl)

    layers = []
    cursor = left
    for i, ch in enumerate(text):
        gw = glyph_w[i]
        f0 = (cursor - left) / total if total else 0
        f1 = (cursor + gw - left) / total if total else 1
        arr, _ = _letter_image(ch, fnt, ascent, descent, pal.grad(f0), pal.grad(f1), size)
        h_, w_ = arr.shape[:2]
        lx = cursor + gw / 2
        x0, y0 = int(round(lx - 0.5 * w_)), int(round(by - 0.5 * h_))
        sx0, sy0 = max(0, -x0), max(0, -y0)
        dx0, dy0 = max(0, x0), max(0, y0)
        cw, chh = min(w_ - sx0, W - dx0), min(h_ - sy0, H - dy0)
        if cw > 0 and chh > 0:
            reg = word_mask[dy0:dy0 + chh, dx0:dx0 + cw]
            np.maximum(reg, arr[sy0:sy0 + chh, sx0:sx0 + cw, 3], out=reg)

        L = Layer(arr, anchor=(0.5, 0.5))
        t0 = start + i * stagger
        L.opacity.key(t0, 0).key(t0 + 0.28, 1, "ease_out_cubic")
        L.scale.key(t0, 0.35).key(t0 + entrance, 1.0, spring(0.42, 9)) \
            .key(hold_to - 2.2, 1.0).key(hold_to - 0.2, 1.035, "ease_in_out_sine").key(hold_to, 1.0, "ease_in_out_sine")
        L.position.key(t0, [lx, by + 0.36 * size]).key(t0 + entrance, [lx, by], spring(0.5, 10))
        L.rotation.key(t0, -14).key(t0 + entrance, 0, "ease_out_back")
        if fade_out:
            L.opacity.key(hold_to, 1).key(comp.duration, 0, "ease_in_cubic")
        if glow:
            L.fx(fx.glow(0.4, 16, 0.7))
        if shadow:
            L.fx(fx.drop_shadow(0, 12, 16, 0.55))
        comp.add(L)
        layers.append(L)
        cursor += gw + track

    return {"layers": layers, "mask": word_mask, "left": left, "right": left + total,
            "total": total, "y": by, "size": size, "settle": settle, "hold_to": hold_to}


def text_shine(comp, txt, *, t0, dur=1.25, strength=1.0):
    """A strong metallic sheen that sweeps ALONG the letters (masked to the word).
    ``txt`` is the dict returned by :func:`kinetic_text`."""
    mask = np.clip(gaussian_filter(txt["mask"], sigma=6) * 1.3, 0, 1)
    by = txt["y"]
    size = txt.get("size", 300)
    band_l = txt["left"] - 360
    band_span = txt["total"] + 720
    half = size * 1.05

    def draw_shine(t, cv):
        st = (t - t0) / dur
        if st < 0 or st > 1:
            return
        xc = band_l + band_span * st
        for off, a in ((-180, .18), (-115, .4), (-60, .8), (-20, 1.0), (20, 1.0),
                       (60, .8), (115, .4), (180, .18)):
            x = xc + off
            cv.polygon([(x, by - half), (x + 26, by - half), (x + 26 - 180, by + half), (x - 180, by + half)],
                       (1, 1, 1, min(1.0, a * strength)))
    comp.add(ShapeLayer(draw_shine, blend="screen", ss=1, start=t0 - 0.05, end=t0 + dur + 0.2)
             .fx(fx.blur(8, downsample=2), fx.alpha_mask(mask), fx.glow(0.45, 26, 1.3)))
    return comp


def tagline(comp, text, *, y=None, t0=None, size=40, color=(0.78, 0.86, 1.0), cjk=True,
            hold_to=None, fade_out=True):
    """A subtitle / tagline that fades in below the hero text."""
    W, H = comp.width, comp.height
    if t0 is None:
        t0 = comp.duration * 0.3
    if hold_to is None:
        hold_to = comp.duration - 0.9
    tag = TextLayer(text, size=size, color=color, cjk=cjk)
    tag.position.const([W / 2, H / 2 + 0.20 * H if y is None else y])
    tag.opacity.key(t0, 0).key(t0 + 0.7, 1, "ease_out_cubic")
    if fade_out:
        tag.opacity.key(hold_to, 1).key(comp.duration, 0, "ease_in_cubic")
    comp.add(tag)
    return tag


def particle_burst(comp, *, center=None, t0, dur=1.1, n=90, reach=540, color=(1.0, 0.9, 0.7), seed=0):
    """A radial spark burst (great on the beat a title/logo lands)."""
    W, H = comp.width, comp.height
    cx, cy = (W / 2, H / 2) if center is None else center
    rng = np.random.default_rng(seed)
    ang = rng.uniform(0, 2 * np.pi, n)
    spd = rng.uniform(0.4, 1.0, n)

    def draw(t, cv):
        bt = t - t0
        if bt < 0 or bt > dur:
            return
        a = max(0.0, 1 - bt / dur)
        for an, sp in zip(ang, spd):
            r = sp * bt * reach
            cv.disc(cx + r * np.cos(an), cy + r * np.sin(an), 3.0 * a + 1, (*color, a * 0.9))
    comp.add(ShapeLayer(draw, blend="screen", ss=2, start=t0 - 0.05, end=t0 + dur + 0.1).fx(fx.glow(0.2, 10, 1.0)))
    return comp


# ----------------------------------------------------------------------------
# Image -> motion
# ----------------------------------------------------------------------------

def ken_burns(comp, image, *, zoom=(1.18, 1.06), pan=0.02, ease="ease_in_out_sine"):
    """Add a still image with a slow zoom + pan (overscan keeps edges hidden)."""
    if isinstance(image, str):
        img = to_float(Image.open(image).convert("RGBA"))
    else:
        img = np.asarray(image, dtype=np.float32)
        if img.max() > 1.5:
            img = img / 255.0
    ih, iw = img.shape[:2]
    W, H = comp.width, comp.height
    cover = max(W / iw, H / ih)
    layer = ImageLayer(img)
    layer.position.const([W / 2, H / 2])
    layer.scale.key(0, cover * max(zoom)).key(comp.duration, cover * min(zoom), ease)
    mx = pan * W
    layer.position.key(0, [W / 2 - mx, H / 2]).key(comp.duration, [W / 2 + mx, H / 2], ease)
    comp.add(layer)
    return layer


def light_sweep(comp, *, t0, dur=0.9, band=160, color=(1, 1, 1), strength=0.55):
    """A soft full-frame light sweep / leak (screen-blended). For images/cards."""
    W, H = comp.width, comp.height

    def draw(t, cv):
        st = (t - t0) / dur
        if st < 0 or st > 1:
            return
        x = -0.3 * W + 1.6 * W * st
        cv.polygon([(x, 0), (x + band, 0), (x + band - 300, H), (x - 300, H)],
                   (*color, strength))
    comp.add(ShapeLayer(draw, blend="screen", ss=1, start=t0 - 0.05, end=t0 + dur + 0.1).fx(fx.blur(55, downsample=4)))
    return comp


# ----------------------------------------------------------------------------
# Physics trail
# ----------------------------------------------------------------------------

def trail(comp, sample_fn, *, color=(0.4, 0.8, 1.0), seconds=2.6, steps=90, width=3.0,
          glow=True, ss=3, start=0.0, end=1e9):
    """A fading motion trail. ``sample_fn(t) -> (x, y)`` in pixels (usually
    samples a precomputed physics trajectory). Add this BELOW the moving body."""
    def draw(t, cv):
        t_lo = max(start, t - seconds)
        ts = np.linspace(t_lo, t, steps)
        pts = [sample_fn(tt) for tt in ts]
        for i in range(1, len(pts)):
            a = (i / len(pts)) ** 2 * 0.9
            cv.line(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1], (*color, a), width=width * a + 0.5)
    layer = ShapeLayer(draw, ss=ss, start=start, end=end)
    if glow:
        layer.fx(fx.glow(0.3, 14, 0.9))
    comp.add(layer)
    return layer


# ----------------------------------------------------------------------------
# Transitions (scene-to-scene)
# ----------------------------------------------------------------------------

def transition(comp, kind="fade", *, t0, dur=0.6, color=(0, 0, 0), seed=0):
    """A full-frame transition overlay between [t0, t0+dur]; fully covers at the
    midpoint so two scenes can swap invisibly. Put scene-A layers ending around
    t0+dur*0.5 and scene-B layers starting around there, then drop this on top.

    kind: ``fade`` ``flash`` ``wipe_left`` ``wipe_right`` ``wipe_up`` ``wipe_down``
          ``iris`` ``pixel_dissolve`` ``glitch``."""
    W, H = comp.width, comp.height
    col = np.array(list(color)[:3], np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dissolve_map = np.random.default_rng(seed).random((H, W)).astype(np.float32)

    def render(t):
        p = (t - t0) / dur
        out = np.zeros((H, W, 4), np.float32)
        if p < 0 or p > 1:
            return out
        cover = 1 - abs(2 * p - 1)            # 0 -> 1 (mid) -> 0
        if kind == "fade":
            out[..., :3] = col; out[..., 3] = cover
        elif kind == "flash":
            out[..., :3] = 1.0; out[..., 3] = cover ** 2
        elif kind in ("wipe_left", "wipe_right", "wipe_up", "wipe_down"):
            ax = xx if "left" in kind or "right" in kind else yy
            span = W if ax is xx else H
            if p < 0.5:
                edge = 2 * p * span
                m = (ax < edge) if kind in ("wipe_left", "wipe_up") else (ax > span - edge)
            else:
                off = (2 * p - 1) * span
                m = (ax > off) if kind in ("wipe_left", "wipe_up") else (ax < span - off)
            out[..., :3] = col; out[..., 3] = m.astype(np.float32)
        elif kind == "iris":
            maxr = np.hypot(W, H) / 2
            r = maxr * (1 - 2 * p) if p < 0.5 else maxr * (2 * p - 1)
            dist = np.hypot(xx - W / 2, yy - H / 2)
            out[..., :3] = col; out[..., 3] = (dist > r).astype(np.float32)
        elif kind == "pixel_dissolve":
            out[..., :3] = col; out[..., 3] = (dissolve_map < cover).astype(np.float32)
        elif kind == "glitch":
            bands = 24
            a = np.zeros((H, W), np.float32)
            for b in range(bands):
                y0 = int(b * H / bands); y1 = int((b + 1) * H / bands)
                if (dissolve_map[y0 % H, b % W] + p) % 1.0 < cover:
                    a[y0:y1] = 1.0
            out[..., 0] = 1.0 * (dissolve_map > 0.5); out[..., 1] = 0.2; out[..., 2] = 1.0 * (dissolve_map < 0.5)
            out[..., 3] = a * cover
        else:
            out[..., :3] = col; out[..., 3] = cover
        return out

    comp.add(Layer(render, start=t0, end=t0 + dur))
    return comp


# ----------------------------------------------------------------------------
# Pseudo-3D perspective flip-in
# ----------------------------------------------------------------------------

def _persp_coeffs(dst, src):
    """8 PERSPECTIVE coeffs mapping output(dst) -> input(src) for Image.transform."""
    A, B = [], []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); B.append(X)
        A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B.append(Y)
    return np.linalg.solve(np.array(A, float), np.array(B, float))


def flip_in(comp, source, *, t0=0.0, dur=0.9, axis="y", center=None, hold=True,
            focal=3.0, **layer_kw):
    """Real perspective 3D flip entrance: a card rotates from edge-on to facing.
    ``source`` is an image array or path (e.g. ``vk.text_image("FLIP", ...)``).
    ``axis``: ``"y"`` (rotate around vertical) or ``"x"`` (around horizontal)."""
    if isinstance(source, str):
        img = to_float(Image.open(source).convert("RGBA"))
    else:
        img = np.asarray(source, np.float32)
        if img.max() > 1.5:
            img = img / 255.0
    ih, iw = img.shape[:2]
    W, H = comp.width, comp.height
    cx, cy = (W / 2, H / 2) if center is None else center
    hw, hh = iw / 2, ih / 2
    F = focal * max(hw, hh)
    src_corners = [(0, 0), (iw, 0), (iw, ih), (0, ih)]
    src_u8 = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA")

    def render(t):
        p = (t - t0) / dur
        if p < 0:
            return np.zeros((H, W, 4), np.float32)
        ang = np.deg2rad(90 * (1 - ease_out_cubic(min(1.0, p)))) if p < 1 else 0.0
        ca, sa = np.cos(ang), np.sin(ang)
        dst = []
        for lx, ly in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]:
            if axis == "y":
                z = lx * sa; scale = F / (F + z)
                dst.append((cx + lx * ca * scale, cy + ly * scale))
            else:
                z = ly * sa; scale = F / (F + z)
                dst.append((cx + lx * scale, cy + ly * ca * scale))
        coeffs = _persp_coeffs(dst, src_corners)
        warped = src_u8.transform((W, H), Image.PERSPECTIVE, coeffs,
                                  resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0))
        return to_float(warped)

    layer = Layer(render, start=t0, end=(1e9 if hold else t0 + dur), **layer_kw)
    layer.opacity.key(t0, 0).key(t0 + dur * 0.45, 1, "ease_out_cubic")
    comp.add(layer)
    return layer


# ----------------------------------------------------------------------------
# Audio-style equalizer / beat bars
# ----------------------------------------------------------------------------

def equalizer(comp, *, palette="cyber", bars=48, base_y=None, height=380, beat=2.4,
              glow=True, seed=0):
    """A procedural music-style equalizer (rows of bars pulsing on a beat).
    Drive real audio by replacing the amplitude with per-frame FFT/RMS (see
    references/extend.md)."""
    pal = palettes.get(palette) if isinstance(palette, str) else palette
    W, H = comp.width, comp.height
    by = H * 0.5 if base_y is None else base_y
    rng = np.random.default_rng(seed)
    phase = rng.uniform(0, 6.28, bars)
    freq = rng.uniform(0.4, 1.2, bars)

    def draw(t, cv):
        bw = W / bars
        for i in range(bars):
            amp = (np.sin(t * beat + phase[i]) * 0.5 + 0.5) * (0.4 + 0.6 * np.sin(t * freq[i] + i))
            amp = abs(amp)
            bh = 24 + amp * height
            col = pal.grad(i / max(1, bars - 1))
            cv.rect(i * bw + 4, by - bh / 2, (i + 1) * bw - 4, by + bh / 2, (*col, 0.95), radius=6)
    layer = ShapeLayer(draw, ss=2)
    if glow:
        layer.fx(fx.glow(0.4, 14, 0.9))
    comp.add(layer)
    return layer


# ----------------------------------------------------------------------------
# Grade
# ----------------------------------------------------------------------------

def cinematic_grade(comp, *, bloom=(0.62, 26, 0.6), chroma=2.5, vignette=(0.5, 0.35),
                    grain=0.02, seed=5):
    """Comp-wide finishing: bloom + chromatic aberration + vignette + film grain.
    Call LAST. Pass any arg as None/0 to skip it."""
    if bloom:
        comp.fx(fx.glow(*bloom))
    if chroma:
        comp.fx(fx.chromatic_aberration(chroma))
    if vignette:
        comp.fx(fx.vignette(*vignette))
    if grain:
        comp.fx(fx.grain(grain, seed=seed))
    return comp
