"""Drawing helpers — build RGBA images for layers (text, shapes, per-frame draw).

Two things live here:

* :func:`find_font` / :func:`text_image` — render text to a tight RGBA image
  (used by ``TextLayer``).
* :class:`Canvas` — a thin wrapper over Pillow's ``ImageDraw`` with float-color
  convenience methods (disc, line, polyline, rect, polygon, text). Use it inside
  a layer's ``draw_fn(t, canvas)`` to draw shapes that change every frame
  (e.g. a pendulum, a graph, particles).

Colors are ``(r, g, b)`` or ``(r, g, b, a)`` floats in ``[0, 1]``.
"""
from __future__ import annotations

import os
from typing import Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

Color = Sequence[float]

_FONT_CANDIDATES = [
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
_CJK_CANDIDATES = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]


def find_font(size: int = 64, cjk: bool = False, path: Optional[str] = None) -> ImageFont.FreeTypeFont:
    """Locate a usable TrueType font. Pass ``cjk=True`` for Chinese text."""
    if path and os.path.exists(path):
        return ImageFont.truetype(path, size)
    for p in (_CJK_CANDIDATES if cjk else _FONT_CANDIDATES):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    # last resort: bitmap default (no size control)
    return ImageFont.load_default()


def _rgba(color: Color) -> Tuple[int, int, int, int]:
    c = list(color)
    if len(c) == 3:
        c = c + [1.0]
    return tuple(int(round(max(0.0, min(1.0, v)) * 255)) for v in c)


def to_float(img: Image.Image) -> np.ndarray:
    """PIL RGBA image -> float32 (H, W, 4) in [0, 1]."""
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    return np.asarray(img, dtype=np.float32) / 255.0


def text_image(text: str, size: int = 96, color: Color = (1, 1, 1),
               cjk: bool = False, font_path: Optional[str] = None,
               stroke_width: int = 0, stroke_color: Color = (0, 0, 0),
               padding: int = 8, line_spacing: float = 1.1,
               gradient=None, weight: Optional[str] = None) -> np.ndarray:
    """Render ``text`` (supports ``\\n``) to a tight float RGBA array.

    ``gradient=(c0, c1, angle_deg)`` fills the glyphs with a linear gradient
    (keeps the glyph alpha). ``weight`` is an optional font filename hint
    (e.g. a bold/heavy face) passed through to ``font_path``-style lookup.
    """
    font = find_font(size, cjk=cjk, path=font_path or weight)
    lines = text.split("\n")
    dummy = Image.new("RGBA", (4, 4))
    d = ImageDraw.Draw(dummy)
    widths, heights = [], []
    for ln in lines:
        box = d.textbbox((0, 0), ln, font=font, stroke_width=stroke_width)
        widths.append(box[2] - box[0])
        heights.append(box[3] - box[1])
    line_h = max(heights) if heights else size
    step = int(line_h * line_spacing)
    w = max(widths) + 2 * padding if widths else size
    h = step * len(lines) + 2 * padding
    img = Image.new("RGBA", (max(1, w), max(1, h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = (255, 255, 255, 255) if gradient is not None else _rgba(color)
    y = padding
    for ln in lines:
        d.text((padding, y), ln, font=font, fill=fill,
               stroke_width=stroke_width, stroke_fill=_rgba(stroke_color))
        y += step
    arr = to_float(img)
    if gradient is not None:
        c0, c1, ang = gradient
        g = linear_gradient(arr.shape[1], arr.shape[0], c0, c1, ang)
        arr[..., :3] = g[..., :3]  # paint gradient, keep glyph alpha
    return arr


def solid(width: int, height: int, color: Color = (0, 0, 0, 1)) -> np.ndarray:
    arr = np.zeros((height, width, 4), dtype=np.float32)
    c = list(color)
    if len(c) == 3:
        c = c + [1.0]
    arr[:] = c
    return arr


def linear_gradient(width: int, height: int, c0: Color, c1: Color, angle_deg: float = 0.0) -> np.ndarray:
    """A linear gradient image (RGBA float). Handy as a generated background."""
    th = np.deg2rad(angle_deg)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    proj = xx * np.cos(th) + yy * np.sin(th)
    proj = (proj - proj.min()) / max(1e-5, (proj.max() - proj.min()))
    a = np.array(list(c0) + [1.0] if len(c0) == 3 else list(c0), dtype=np.float32)
    b = np.array(list(c1) + [1.0] if len(c1) == 3 else list(c1), dtype=np.float32)
    return a[None, None, :] + (b - a)[None, None, :] * proj[..., None]


class Canvas:
    """Float-color drawing surface backed by Pillow. Build one per frame.

    Coordinate system: pixels, origin top-left, x right, y down. All coordinates
    you pass are in FINAL output pixels.

    Anti-aliasing: Pillow's ImageDraw has no native AA for lines/discs/polygons,
    so set ``ss`` (supersample factor, e.g. 2–4) to draw on an ``ss``× bigger
    buffer and downsample with LANCZOS in :meth:`array`. ``ss=3`` removes the
    jaggies on diagonals at a modest cost; ``ss=4`` is crisp for finals.
    """

    def __init__(self, width: int, height: int, ss: int = 1):
        self.width = int(width)
        self.height = int(height)
        self.ss = max(1, int(ss))
        s = self.ss
        self.img = Image.new("RGBA", (self.width * s, self.height * s), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def _w(self, width):  # scale a stroke width into supersampled space
        return max(1, int(round(width * self.ss)))

    def disc(self, x: float, y: float, r: float, color: Color, outline: Color = None, width: int = 1):
        s = self.ss
        bb = [(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s]
        self.draw.ellipse(bb, fill=_rgba(color),
                          outline=_rgba(outline) if outline else None,
                          width=self._w(width) if outline else 1)
        return self

    def line(self, x0, y0, x1, y1, color: Color, width: float = 3):
        s = self.ss
        self.draw.line([x0 * s, y0 * s, x1 * s, y1 * s], fill=_rgba(color), width=self._w(width))
        return self

    def polyline(self, points: Sequence[Sequence[float]], color: Color, width: float = 2):
        if len(points) >= 2:
            s = self.ss
            flat = [float(v) * s for p in points for v in p]
            self.draw.line(flat, fill=_rgba(color), width=self._w(width), joint="curve")
        return self

    def polygon(self, points: Sequence[Sequence[float]], color: Color, outline: Color = None, width: float = 1):
        s = self.ss
        flat = [float(v) * s for p in points for v in p]
        self.draw.polygon(flat, fill=_rgba(color) if color else None,
                          outline=_rgba(outline) if outline else None, width=self._w(width))
        return self

    def rect(self, x0, y0, x1, y1, color: Color, radius: float = 0, outline: Color = None, width: float = 1):
        s = self.ss
        box = [x0 * s, y0 * s, x1 * s, y1 * s]
        if radius > 0:
            self.draw.rounded_rectangle(box, radius=radius * s, fill=_rgba(color) if color else None,
                                        outline=_rgba(outline) if outline else None, width=self._w(width))
        else:
            self.draw.rectangle(box, fill=_rgba(color) if color else None,
                                outline=_rgba(outline) if outline else None, width=self._w(width))
        return self

    def text(self, x, y, s: str, size: int = 48, color: Color = (1, 1, 1), cjk: bool = False,
             anchor: str = "la", font_path: str = None):
        ss = self.ss
        font = find_font(int(size * ss), cjk=cjk, path=font_path)
        self.draw.text((x * ss, y * ss), s, font=font, fill=_rgba(color), anchor=anchor)
        return self

    def array(self) -> np.ndarray:
        img = self.img
        if self.ss > 1:
            img = img.resize((self.width, self.height), Image.LANCZOS)
        return to_float(img)
