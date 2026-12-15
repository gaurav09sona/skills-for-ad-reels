"""Layers — a source image + an animated transform + an effect stack.

A :class:`Layer` is the AE "layer": it has a *source* (a static image, or a
function of time), animated transform properties (``position``, ``scale``,
``rotation``, ``opacity``) expressed as :class:`~vfxkit.keyframe.Track`s, an
ordered list of pixel ``effects``, a ``blend`` mode and an active time window.

Convenience subclasses:

* :class:`ImageLayer` — load a file or wrap an array.
* :class:`TextLayer`  — render a string (re-rasterized only once).
* :class:`ShapeLayer` — call ``draw_fn(t, canvas)`` every frame (for physics,
  graphs, particles — anything that changes shape over time).
"""
from __future__ import annotations

from typing import Callable, List, Optional, Sequence, Union

import numpy as np
from PIL import Image

from .keyframe import Track, Value, as_track
from .shapes import Canvas, text_image, to_float

Source = Union[np.ndarray, Image.Image, Callable[[float], np.ndarray]]


def _affine_inverse(w, h, anchor, pos, scale, rot_deg):
    """Output(comp)->input(source) coefficients for PIL Image.transform AFFINE."""
    ax, ay = anchor[0] * w, anchor[1] * h
    sx, sy = scale
    sx = sx if abs(sx) > 1e-6 else 1e-6
    sy = sy if abs(sy) > 1e-6 else 1e-6
    th = np.deg2rad(rot_deg)
    cos, sin = np.cos(th), np.sin(th)
    px, py = pos
    a = cos / sx
    b = sin / sx
    c = ax - a * px - b * py
    d = -sin / sy
    e = cos / sy
    f = ay - d * px - e * py
    return (a, b, c, d, e, f)


class Layer:
    def __init__(self, source: Optional[Source] = None, *, name: str = "",
                 position: Value = None, anchor: Sequence[float] = (0.5, 0.5),
                 scale: Value = 1.0, rotation: Value = 0.0, opacity: Value = 1.0,
                 blend: str = "normal", start: float = 0.0, end: float = 1e9):
        self.source = source
        self.name = name
        self.anchor = tuple(anchor)
        self.blend = blend
        self.start = start
        self.end = end
        self.effects: List[Callable[[np.ndarray], np.ndarray]] = []
        # transform tracks. position left non-explicit => auto-center in comp.
        self.position = as_track(position)
        self.scale = as_track(scale, 1.0)
        self.rotation = as_track(rotation, 0.0)
        self.opacity = as_track(opacity, 1.0)

    # --- effect helpers ---
    def fx(self, *effects) -> "Layer":
        """Append one or more effects (from :mod:`vfxkit.effects`). Chainable."""
        self.effects.extend(effects)
        return self

    def active(self, t: float) -> bool:
        return self.start - 1e-9 <= t < self.end

    # --- source resolution ---
    def _source_array(self, t: float) -> Optional[np.ndarray]:
        s = self.source
        if s is None:
            return None
        if callable(s):
            s = s(t)
        if isinstance(s, Image.Image):
            return to_float(s)
        arr = np.asarray(s, dtype=np.float32)
        if arr.ndim == 3 and arr.shape[2] == 3:  # RGB -> add alpha
            arr = np.concatenate([arr, np.ones((*arr.shape[:2], 1), np.float32)], axis=-1)
        return arr

    def render_into(self, comp_w: int, comp_h: int, t: float) -> Optional[np.ndarray]:
        """Return a comp-sized float RGBA array with this layer drawn into it."""
        arr = self._source_array(t)
        if arr is None:
            return None
        # per-layer effects at native resolution
        for fx in self.effects:
            arr = fx(arr)
        h, w = arr.shape[:2]
        sc = self.scale.value(t)
        scale = (float(sc), float(sc)) if np.isscalar(sc) or np.ndim(sc) == 0 else (float(sc[0]), float(sc[1]))
        rot = float(self.rotation.value(t))
        if self.position._explicit:
            pos = self.position.value(t)
        else:
            pos = np.array([comp_w / 2, comp_h / 2])  # auto-center
        pos = (float(pos[0]), float(pos[1]))
        op = float(np.clip(self.opacity.value(t), 0.0, 1.0))
        if op <= 0:
            return None

        # FAST PATH: pure translation (no scale, no rotation) -> numpy blit.
        # Avoids a PIL resample, so it's faster AND doesn't soften an already
        # supersampled layer. Position snaps to the nearest integer pixel.
        if abs(rot) < 1e-3 and abs(scale[0] - 1) < 1e-3 and abs(scale[1] - 1) < 1e-3:
            ax, ay = self.anchor
            x0 = int(round(pos[0] - ax * w))
            y0 = int(round(pos[1] - ay * h))
            out = np.zeros((comp_h, comp_w, 4), dtype=np.float32)
            sx0, sy0 = max(0, -x0), max(0, -y0)
            dx0, dy0 = max(0, x0), max(0, y0)
            cw = min(w - sx0, comp_w - dx0)
            ch = min(h - sy0, comp_h - dy0)
            if cw > 0 and ch > 0:
                out[dy0:dy0 + ch, dx0:dx0 + cw] = arr[sy0:sy0 + ch, sx0:sx0 + cw]
            if op < 1.0:
                out[..., 3] *= op
            return out

        coeffs = _affine_inverse(w, h, self.anchor, pos, scale, rot)
        src_u8 = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA")
        placed = src_u8.transform((comp_w, comp_h), Image.AFFINE, coeffs,
                                  resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0))
        out = to_float(placed)
        if op < 1.0:
            out[..., 3] *= op
        return out


class ImageLayer(Layer):
    def __init__(self, path_or_array: Union[str, np.ndarray, Image.Image], **kw):
        if isinstance(path_or_array, str):
            src = to_float(Image.open(path_or_array).convert("RGBA"))
        else:
            src = path_or_array
        super().__init__(src, **kw)


class TextLayer(Layer):
    def __init__(self, text: str, *, size: int = 96, color=(1, 1, 1), cjk: bool = False,
                 font_path: str = None, stroke_width: int = 0, stroke_color=(0, 0, 0),
                 gradient=None, **kw):
        arr = text_image(text, size=size, color=color, cjk=cjk, font_path=font_path,
                         stroke_width=stroke_width, stroke_color=stroke_color, gradient=gradient)
        super().__init__(arr, **kw)


class ShapeLayer(Layer):
    """A layer whose pixels are produced by ``draw_fn(t, canvas)`` each frame.

    The canvas is comp-sized and transparent; draw onto it with the
    :class:`~vfxkit.shapes.Canvas` API. Because drawing already happens in comp
    space, leave the transform at its defaults (or use it for extra motion).
    """

    def __init__(self, draw_fn: Callable[[float, Canvas], None], *, size=None, ss: int = 3, **kw):
        self._draw_fn = draw_fn
        self._size = size  # (w, h); filled in at render time if None
        self.ss = max(1, int(ss))  # supersample factor for anti-aliasing
        super().__init__(self._make_source, anchor=(0, 0), **kw)
        if not self.position._explicit:
            self.position.const([0, 0])

    def _make_source(self, t):
        w, h = self._size
        cv = Canvas(w, h, ss=self.ss)
        self._draw_fn(t, cv)
        return cv.array()

    def render_into(self, comp_w, comp_h, t):
        self._size = (comp_w, comp_h)
        return super().render_into(comp_w, comp_h, t)
