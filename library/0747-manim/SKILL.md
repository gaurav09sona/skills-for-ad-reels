---
name: manim
description: Manim Community Edition — programmatic math animations in Python. Scenes, mobjects, animations, plotting, rendering. Use when creating or debugging Manim scripts.
user-invocable: false
---

# Manim Community Edition

**Version:** ManimCE `0.20.1` (tested against this release; newer 0.x versions are usually source-compatible).
**Home:** <https://www.manim.community/> · **Docs:** <https://docs.manim.community/>
**Install:** `uv add manim` (recommended), or `pip install manim`. `Tex`/`MathTex` additionally require a working LaTeX install with `dvisvgm`.

Manim is an animation engine. You subclass `Scene`, write a `construct(self)` method, instantiate **mobjects** (shapes, text, plots), and call `self.play(...)` to animate them.

## Quick Start

```python
from manim import *

class SquareToCircle(Scene):
    def construct(self):
        circle = Circle().set_fill(PINK, opacity=0.5)
        square = Square()
        self.play(Create(square))
        self.play(Transform(square, circle))
        self.play(FadeOut(square))
```

Render it:

```bash
uv run manim -ql scene.py SquareToCircle
# Output lands in media/videos/scene/480p15/SquareToCircle.mp4
```

**Rendering contract for this skill:** always emit the code to a file and *print the exact command*. Never shell out to `manim` yourself — quality/format choices and environment differences are the user's call.

## Routing Table

Read the relevant file based on what you need:

| Need | File |
|------|------|
| Scene subclasses, `construct` lifecycle, `play`/`add`/`wait`, 3D & moving camera | [scenes.md](scenes.md) |
| Text, Tex, MathTex, shapes, `VGroup`, coordinate constants, placement | [mobjects.md](mobjects.md) |
| `.animate`, `Create`/`Transform`/`FadeIn`, `LaggedStart`, updaters, `ValueTracker` | [animations.md](animations.md) |
| `Axes`, `NumberPlane`, `ThreeDAxes`, `plot()`, graph labels, Riemann rectangles | [plotting.md](plotting.md) |
| `manim` CLI flags, quality presets, `--format`, config, output paths | [rendering.md](rendering.md) |
| **Debugging when something breaks** | [gotchas.md](gotchas.md) |

## Top 5 Gotchas

1. **`construct(self)` must be spelled exactly.** A typo (`Construct`, `build`, `setup`) produces no error and Manim renders an empty black frame. Double-check first.
2. **`Tex`/`MathTex` need a real LaTeX install** (with `dvisvgm` that supports PostScript specials). If the user has no LaTeX — or if the goal is plain prose — use `Text` (Pango, no external deps).
3. **One `.animate` per mobject per `self.play(...)`.** Chain methods on a single `.animate`: `obj.animate.shift(UP).set_fill(RED)`. Writing `self.play(obj.animate.shift(UP), obj.animate.set_fill(RED))` is a bug.
4. **Mobjects are references.** After `Transform(a, b)`, further edits to `a` still affect the rendered object. Call `.copy()` before reusing a mobject you've already played with.
5. **Z-order = add-order.** Later `self.add(…)` sits on top. If layering looks wrong, reorder `self.add` calls or use `mobj.set_z_index(n)` / `bring_to_front` / `send_to_back`.

## Scene Type Cheat Sheet

| Need | Base class | Key methods |
|------|-----------|-------------|
| Flat 2D animations | `Scene` | `self.play`, `self.add`, `self.wait` |
| 3D geometry, camera angles | `ThreeDScene` | `self.set_camera_orientation(phi=…, theta=…)`, `self.begin_ambient_camera_rotation(rate=…)` |
| 2D with panning/zooming camera | `MovingCameraScene` | `self.camera.frame.animate.set(width=…)`, `.move_to(…)` |
| 2D with an inset zoom window | `ZoomedScene` | `self.activate_zooming()`, `self.zoomed_camera.frame` |

All are importable from top-level: `from manim import Scene, ThreeDScene, MovingCameraScene, ZoomedScene`.

## Text Decision Tree

- **Plain text, any Unicode, no math** → `Text("Hello 你好")` (Pango, no LaTeX required).
- **Math-only formula** → `MathTex(r"\frac{a}{b}")` — wrapped in `align*`, everything is math-mode.
- **Prose mixed with inline math** → `Tex(r"Let $x \in \mathbb{R}$.")` — normal LaTeX text mode.
- **PangoMarkup (inline color spans, underline, etc.)** → `MarkupText(...)`.

Always use a raw string (`r"..."`) for Tex/MathTex so `\LaTeX`, `\frac`, etc. survive Python's escape rules.

## Reaching for Context7

For anything not in these files — a newly-added class, parameter names for a rare method, migration notes across versions — query Context7 with library id `/manimcommunity/manim` before guessing. The API surface is large; these reference files cover the common 95%.

## Runnable Examples

| File | Pattern |
|------|---------|
| [examples/basic_2d.py](examples/basic_2d.py) | `Square → Circle` morph with a labelled text |
| [examples/three_d_rotating.py](examples/three_d_rotating.py) | Rotating cube in `ThreeDScene` with ambient camera rotation |
| [examples/axes_plot.py](examples/axes_plot.py) | `Axes` + `plot(lambda x: ...)` with graph label |
| [examples/text_math.py](examples/text_math.py) | `Text`, `Tex`, `MathTex` side-by-side in a `VGroup` |
| [examples/value_tracker.py](examples/value_tracker.py) | `ValueTracker` driving a `DecimalNumber` via updaters |
| [examples/lagged_animation.py](examples/lagged_animation.py) | Grid of dots animated with `LaggedStart` |

Each example has the render command in a top-of-file comment.
