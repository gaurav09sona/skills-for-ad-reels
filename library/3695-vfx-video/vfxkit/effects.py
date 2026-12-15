"""Pixel effects — the per-layer / per-comp effect stack (like AE effects).

Every effect is a function ``fx(img) -> img`` operating on a float32 RGBA array
of shape ``(H, W, 4)`` with values in ``[0, 1]`` and *straight* (non-premultiplied)
alpha. They are pure and deterministic.

Use the small factory helpers (``blur(...)``, ``glow(...)``, ...) to build a
closure you can append to ``layer.effects`` or ``comp.effects``.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

Effect = Callable[[np.ndarray], np.ndarray]


def _split(img):
    return img[..., :3], img[..., 3:4]


def _clip01(x):
    return np.clip(x, 0.0, 1.0)


# --- blur / glow ---------------------------------------------------------

def blur(radius: float = 6.0, downsample: int = 1) -> Effect:
    """Gaussian blur (radius ≈ sigma in px). Blurs RGB and alpha together.

    For large radii set ``downsample`` (e.g. 4) to blur on a smaller buffer —
    much faster, visually identical for soft glows/bokeh."""
    def fx(img):
        if radius <= 0:
            return img
        ds = max(1, int(downsample))
        if ds == 1:
            out = img.copy()
            for c in range(4):
                out[..., c] = gaussian_filter(img[..., c], sigma=radius, mode="nearest")
            return out
        h, w = img.shape[:2]
        small = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA")
        small = small.resize((max(1, w // ds), max(1, h // ds)), Image.BILINEAR)
        sm = np.asarray(small, np.float32) / 255.0
        for c in range(4):
            sm[..., c] = gaussian_filter(sm[..., c], sigma=radius / ds, mode="nearest")
        big = Image.fromarray((np.clip(sm, 0, 1) * 255).astype(np.uint8), "RGBA").resize((w, h), Image.BILINEAR)
        return np.asarray(big, np.float32) / 255.0
    return fx


def alpha_mask(mask) -> Effect:
    """Multiply the layer's alpha by a static ``(H, W)`` mask in ``[0, 1]``.

    Use it to confine an effect to a shape — e.g. a moving highlight that only
    shows ON the text (mask = the word's alpha)."""
    m = np.asarray(mask, dtype=np.float32)
    def fx(img):
        out = img.copy()
        out[..., 3] *= m
        return out
    return fx


def glow(threshold: float = 0.65, radius: float = 14.0, intensity: float = 0.9,
         downsample: int = 4) -> Effect:
    """Bloom: extract bright pixels, blur them, screen-add back. Great for neon/light.

    Bloom is low-frequency, so the blur is done on a ``downsample``× smaller
    buffer and scaled back up — ~16× faster than blurring at full resolution,
    visually identical. Set ``downsample=1`` for a slow, exact blur.
    """
    def fx(img):
        rgb, a = _split(img)
        lum = rgb.max(axis=-1, keepdims=True)
        mask = _clip01((lum - threshold) / max(1e-5, 1 - threshold))
        bright = rgb * mask
        h, w = bright.shape[:2]
        ds = max(1, int(downsample))
        if ds > 1:
            small = Image.fromarray((_clip01(bright) * 255).astype(np.uint8), "RGB")
            small = small.resize((max(1, w // ds), max(1, h // ds)), Image.BILINEAR)
            sm = np.asarray(small, np.float32) / 255.0
            for c in range(3):
                sm[..., c] = gaussian_filter(sm[..., c], sigma=radius / ds, mode="nearest")
            big = Image.fromarray((_clip01(sm) * 255).astype(np.uint8), "RGB").resize((w, h), Image.BILINEAR)
            bright = np.asarray(big, np.float32) / 255.0
        else:
            for c in range(3):
                bright[..., c] = gaussian_filter(bright[..., c], sigma=radius, mode="nearest")
        bright *= intensity
        out_rgb = 1 - (1 - rgb) * (1 - _clip01(bright))  # screen blend
        return np.concatenate([_clip01(out_rgb), a], axis=-1)
    return fx


def directional_blur(angle_deg: float = 0.0, length: float = 20.0, samples: int = 16) -> Effect:
    """Motion blur along a direction (angle in degrees, length in px)."""
    cache = {}
    def fx(img):
        if length <= 0:
            return img
        th = np.deg2rad(angle_deg)
        dx, dy = np.cos(th), np.sin(th)
        h, w = img.shape[:2]
        if "g" not in cache:
            cache["g"] = np.mgrid[0:h, 0:w].astype(np.float32)
        yy, xx = cache["g"]
        acc = np.zeros_like(img)
        for i in range(samples):
            s = (i / (samples - 1) - 0.5) * length
            coords = [yy + dy * s, xx + dx * s]
            for c in range(4):
                acc[..., c] += map_coordinates(img[..., c], coords, order=1, mode="nearest")
        return acc / samples
    return fx


# --- color ---------------------------------------------------------------

def exposure(ev: float = 0.0) -> Effect:
    """Stops of exposure (ev). +1 doubles brightness."""
    gain = 2.0 ** ev
    def fx(img):
        rgb, a = _split(img)
        return np.concatenate([_clip01(rgb * gain), a], axis=-1)
    return fx


def contrast(amount: float = 1.2, pivot: float = 0.5) -> Effect:
    def fx(img):
        rgb, a = _split(img)
        return np.concatenate([_clip01((rgb - pivot) * amount + pivot), a], axis=-1)
    return fx


def saturation(amount: float = 1.3) -> Effect:
    w = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    def fx(img):
        rgb, a = _split(img)
        lum = (rgb * w).sum(axis=-1, keepdims=True)
        return np.concatenate([_clip01(lum + (rgb - lum) * amount), a], axis=-1)
    return fx


def tint(color=(1.0, 0.85, 0.6), amount: float = 0.3) -> Effect:
    col = np.asarray(color, dtype=np.float32)
    def fx(img):
        rgb, a = _split(img)
        return np.concatenate([_clip01(rgb * (1 - amount) + col * amount), a], axis=-1)
    return fx


# --- lens / film ---------------------------------------------------------

def vignette(amount: float = 0.6, softness: float = 0.5) -> Effect:
    """Darken edges. ``amount`` 0..1 strength, ``softness`` controls falloff.

    The radial mask only depends on the frame size, so it is computed once and
    reused for every frame (big speedup on multi-frame renders).
    """
    cache = {}
    def fx(img):
        h, w = img.shape[:2]
        if "m" not in cache:
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            cx, cy = (w - 1) / 2, (h - 1) / 2
            r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / np.sqrt(2)
            cache["m"] = _clip01(1 - amount * np.clip((r - softness) / max(1e-5, 1 - softness), 0, 1) ** 2)[..., None]
        out = img.copy()
        out[..., :3] *= cache["m"]
        return out
    return fx


def grain(amount: float = 0.05, seed: int = 0, mono: bool = True, animate: bool = False) -> Effect:
    """Film grain. Deterministic via ``seed``. Static by default (cached); set
    ``animate=True`` only if you genuinely want shimmering grain (recomputed each
    call from the same seed, so two renders still match)."""
    cache = {}
    def fx(img):
        h, w = img.shape[:2]
        if animate or "n" not in cache:
            rng = np.random.default_rng(seed if not animate else None)
            shape = (h, w, 1) if mono else (h, w, 3)
            cache["n"] = rng.standard_normal(shape).astype(np.float32) * amount
        out = img.copy()
        out[..., :3] = _clip01(out[..., :3] + cache["n"])
        return out
    return fx


def chromatic_aberration(shift: float = 4.0) -> Effect:
    """Radial RGB split (lens dispersion). ``shift`` in px at the edges."""
    cache = {}
    def fx(img):
        h, w = img.shape[:2]
        if "c" not in cache:
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            cx, cy = (w - 1) / 2, (h - 1) / 2
            nx, ny = (xx - cx) / cx, (yy - cy) / cy
            cache["R"] = [yy + ny * shift, xx + nx * shift]
            cache["B"] = [yy - ny * shift, xx - nx * shift]
            cache["c"] = True
        out = img.copy()
        out[..., 0] = map_coordinates(img[..., 0], cache["R"], order=1, mode="nearest")
        out[..., 2] = map_coordinates(img[..., 2], cache["B"], order=1, mode="nearest")
        return out
    return fx


def displace_sine(amp: float = 8.0, wavelength: float = 120.0, phase: float = 0.0,
                  axis: int = 0) -> Effect:
    """Sinusoidal warp (heat-haze / wobble). ``axis=0`` displaces rows, ``1`` columns."""
    cache = {}
    def fx(img):
        h, w = img.shape[:2]
        if "co" not in cache:
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            k = 2 * np.pi / max(1e-5, wavelength)
            if axis == 0:
                xx = xx + amp * np.sin(k * yy + phase)
            else:
                yy = yy + amp * np.sin(k * xx + phase)
            cache["co"] = [yy, xx]
        out = np.empty_like(img)
        for c in range(4):
            out[..., c] = map_coordinates(img[..., c], cache["co"], order=1, mode="nearest")
        return out
    return fx


def drop_shadow(dx: float = 0.0, dy: float = 12.0, radius: float = 14.0,
                opacity: float = 0.55, color=(0, 0, 0)) -> Effect:
    """Composite a blurred, offset copy of the layer's alpha behind it."""
    col = np.asarray(color, dtype=np.float32)
    def fx(img):
        a = img[..., 3]
        sa = gaussian_filter(a, sigma=radius, mode="constant")
        sa = np.roll(np.roll(sa, int(round(dy)), axis=0), int(round(dx)), axis=1) * opacity
        shadow = np.zeros_like(img)
        shadow[..., :3] = col
        shadow[..., 3] = sa
        # composite original over shadow (straight alpha "over")
        from .comp import composite_over
        return composite_over(shadow, img)
    return fx
