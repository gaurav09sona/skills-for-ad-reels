"""Named palettes — pick a good color scheme without thinking about hex codes.

Each palette has gradient ``stops`` (for text/letters), a dark ``bg`` pair (for
the background gradient) and a safe ``text`` color. Use::

    pal = palettes.get("aurora")
    comp = vk.Composition(1920, 1080, bg=pal.bg_gradient(1920, 1080))
    color_at_30pct = pal.grad(0.3)
    fifth_of_seven  = pal.pick(5, 7)

All palettes are tuned for dark backgrounds with high contrast.
"""
from __future__ import annotations

from typing import List, Tuple

from .shapes import linear_gradient

RGB = Tuple[float, float, float]

# name -> (gradient stops, (bg_dark_a, bg_dark_b), text color)
_DATA = {
    "aurora":  ([(1.00, 0.86, 0.35), (1.00, 0.30, 0.66), (0.40, 0.82, 1.00)],
                ((0.06, 0.04, 0.12), (0.01, 0.01, 0.04)), (1, 1, 1)),
    "sunset":  ([(1.00, 0.62, 0.20), (1.00, 0.27, 0.42), (0.55, 0.20, 0.70)],
                ((0.10, 0.04, 0.08), (0.02, 0.01, 0.03)), (1, 1, 1)),
    "cyber":   ([(0.20, 0.95, 1.00), (0.45, 0.45, 1.00), (1.00, 0.30, 0.85)],
                ((0.02, 0.05, 0.12), (0.01, 0.01, 0.05)), (0.9, 0.97, 1.0)),
    "gold":    ([(1.00, 0.92, 0.55), (1.00, 0.74, 0.25), (0.85, 0.45, 0.12)],
                ((0.10, 0.07, 0.03), (0.02, 0.015, 0.01)), (1, 1, 1)),
    "ice":     ([(0.80, 0.97, 1.00), (0.55, 0.82, 1.00), (0.75, 0.80, 1.00)],
                ((0.03, 0.06, 0.12), (0.01, 0.02, 0.05)), (1, 1, 1)),
    "neon":    ([(0.25, 1.00, 0.65), (0.30, 0.75, 1.00), (1.00, 0.30, 0.90)],
                ((0.03, 0.04, 0.06), (0.00, 0.00, 0.02)), (1, 1, 1)),
    "magma":   ([(1.00, 0.90, 0.40), (1.00, 0.45, 0.15), (0.85, 0.12, 0.20)],
                ((0.09, 0.03, 0.03), (0.02, 0.005, 0.01)), (1, 1, 1)),
    "mono":    ([(1.00, 1.00, 1.00), (0.82, 0.86, 0.95), (0.60, 0.66, 0.80)],
                ((0.06, 0.06, 0.08), (0.01, 0.01, 0.02)), (1, 1, 1)),
}


class Palette:
    def __init__(self, name: str, stops: List[RGB], bg, text: RGB):
        self.name = name
        self.stops = stops
        self.bg_colors = bg
        self.text = text

    def grad(self, f: float) -> RGB:
        """Sample the multi-stop gradient at ``f`` in [0, 1]."""
        f = min(1.0, max(0.0, f))
        n = len(self.stops)
        if n == 1:
            return self.stops[0]
        seg = f * (n - 1)
        i = min(n - 2, int(seg))
        u = seg - i
        a, b = self.stops[i], self.stops[i + 1]
        return tuple(a[k] + (b[k] - a[k]) * u for k in range(3))

    def pick(self, i: int, n: int = 1) -> RGB:
        """An evenly-spaced color for item ``i`` of ``n`` (great for cards/bars)."""
        return self.grad(i / max(1, n - 1) if n > 1 else 0.5)

    def bg_gradient(self, w: int, h: int, angle: float = 90.0):
        a, b = self.bg_colors
        return linear_gradient(w, h, a, b, angle)


def get(name: str = "aurora") -> Palette:
    key = str(name).lower()
    if key not in _DATA:
        raise ValueError(f"Unknown palette '{name}'. Available: {', '.join(sorted(_DATA))}")
    stops, bg, text = _DATA[key]
    return Palette(key, stops, bg, text)


def names() -> List[str]:
    return sorted(_DATA)
