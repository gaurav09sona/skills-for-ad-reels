"""vfxkit — a tiny After-Effects-style compositor for special-effects video.

Pipeline:  Layers (source + keyframed transform + effect stack)  →  Composition
(blend + composite per frame)  →  ffmpeg (H.264 MP4).  Physics/math sims are
solved with scipy first, then sampled per frame and drawn.

Quick start::

    import vfxkit as vk
    comp = vk.Composition(1920, 1080, fps=30, duration=4, bg=(0.04, 0.04, 0.07, 1))
    title = vk.TextLayer("HELLO", size=200, color=(1, 1, 1))
    title.opacity.key(0, 0).key(0.8, 1, "ease_out_cubic")
    title.scale.key(0, 0.8).key(0.8, 1.0, "ease_out_back")
    title.fx(vk.fx.glow(0.6, 18, 0.8))
    comp.add(title)
    comp.save_frame(1.0, "preview.png")   # eyeball first
    comp.render_video("out.mp4")

See SKILL.md and references/ for the full workflow.
"""
from __future__ import annotations

from . import easing
from . import effects as fx
from . import palettes, physics, recipes, shapes
from .comp import Composition, composite, composite_over
from .easing import get as get_easing, spring
from .keyframe import Track
from .layer import ImageLayer, Layer, ShapeLayer, TextLayer
from .shapes import Canvas, find_font, linear_gradient, solid, text_image, to_float

__all__ = [
    "Composition", "Layer", "ImageLayer", "TextLayer", "ShapeLayer",
    "Track", "Canvas", "fx", "effects", "easing", "physics", "shapes",
    "recipes", "palettes",
    "get_easing", "spring", "find_font", "text_image", "solid",
    "linear_gradient", "to_float", "composite", "composite_over",
]

# alias so `vk.effects` and `vk.fx` both work
effects = fx
__version__ = "0.1.0"
