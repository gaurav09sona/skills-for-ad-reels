---
name: manim
description: How to create mathematical animations and videos with the Manim Community animation library (Python). Use this skill whenever the user mentions manim, ManimCommunity, mathematical animations, animating equations/figures, rendering .py scene files to mp4/gif, or building explanatory math/physics/CS videos — even if they don't explicitly say "manim". Also use it when the user asks about Scene, Mobject, VMobject, Tex/MathTex, ThreeDScene, MovingCameraScene, Axes/NumberPlane, updaters, ValueTracker, or the `manim` CLI. Covers installation, scene structure, mobjects, text/math, animations, positioning, 3D, graphing, updaters, camera, config, CLI flags, output formats, and caching.
---

# Manim Community Animation Library

Manim (Mathematical Animation Engine) is a Python library for creating precise, programmatic mathematical animations. It renders `.py` scene files to video (mp4/gif/webm) or images via ffmpeg + Cairo + LaTeX.

This skill helps you write correct, idiomatic Manim Community Edition code. It is organized so you load only what you need:

- **This SKILL.md** — the mental model, the scene skeleton, the most common APIs, and the gotchas that cause bugs. Read this first.
- `references/core_concepts.md` — installation, Scene lifecycle, Mobject/VMobject, Animation, the render pipeline, CLI, and the ManimConfig system. Read when setting up a project, structuring a scene, or configuring output.
- `references/mobjects_animations.md` — the full mobject hierarchy, positioning/layout, Text/Tex/MathTex/MarkupText, every common animation class, rate functions, and composition (AnimationGroup/Succession/LaggedStart). Read when building visuals or animating.
- `references/advanced.md` — camera (MovingCamera/ThreeDScene/ZoomedScene), 3D mobjects, graphing (Axes/NumberPlane/ComplexPlane), updaters/ValueTracker/always_redraw, custom animations, output/media dir, caching, and gotchas. Read for 3D, plots, dynamic scenes, or output issues.

When a question spans several areas, read the relevant reference files in parallel.

## How to think about Manim

A Manim script is a Python file containing one or more `Scene` subclasses. Each `Scene` has a `construct(self)` method where you create **mobjects** (mathematical objects — shapes, text, axes), position them, and animate them with `self.play(...)`. Manim renders the scene to a video file.

The core loop of every scene:
1. **Create** mobjects (`Circle()`, `Text("hi")`, `Axes()`)
2. **Style** them (`.set_fill`, `.set_stroke`, `.set_color`)
3. **Position** them (`.move_to`, `.shift`, `.next_to`, `.arrange`)
4. **Animate** them (`self.play(Create(...))`, `self.play(mob.animate.shift(...))`)
5. **Wait** between beats (`self.wait(1)`)

## The minimal scene (copy this to start)

```python
from manim import *

class SquareToCircle(Scene):
    def construct(self):
        square = Square()
        circle = Circle()
        circle.set_fill(PINK, opacity=0.5)

        self.play(Create(square))
        self.play(Transform(square, circle))
        self.wait()
```

Render it:
```bash
manim -pql square_to_circle.py SquareToCircle   # low quality, preview
manim -pqh square_to_circle.py SquareToCircle   # high quality, preview
```

## The `construct()` contract

- Every scene class subclasses `Scene` (or `ThreeDScene`, `MovingCameraScene`, `ZoomedScene`).
- All animation logic goes in `def construct(self):`.
- `self.add(mob)` places a mobject instantly (no animation).
- `self.play(animation, ...)` animates over `run_time` seconds (default 1).
- `self.wait(n)` pauses n seconds (default 1).
- `self.remove(mob)` removes instantly; `self.play(FadeOut(mob))` animates removal.
- Order of `self.add(...)` sets z-order: first added is in back.

## Coordinate system (unusual — read this)

Manim puts the origin at the **center** of the screen, +x right, +y up, +z out of screen. Units are not pixels — the default frame is 8 units tall, ~14.22 wide (16:9). Use the direction constants, not raw numbers, for clarity:

```python
ORIGIN, UP, DOWN, LEFT, RIGHT, IN, OUT
UL, UR, DL, DR   # diagonals (e.g. UR = UP + RIGHT)
```

## The `.animate` syntax (most common way to animate changes)

Any method that mutates a mobject can be animated by prefixing `.animate`:

```python
self.play(square.animate.shift(RIGHT * 2))
self.play(square.animate.rotate(PI / 4))
self.play(text.animate.set_color(RED))
# chainable:
self.play(square.animate.shift(UP).rotate(PI / 2))
```

Caveat: `.animate` interpolates linearly between the before/after point sets. For rotations or path-following, prefer `Rotate`, `MoveAlongPath`, or `Transform` with `path_arc` to avoid visual artifacts.

## Text and math — pick the right class

| Class | Backend | Use for |
|-------|---------|---------|
| `Text` | Pango | Plain text, non-Latin scripts, fonts |
| `MarkupText` | Pango | Inline styling via `<span>`/`<b>`/`<i>` tags |
| `Tex` | LaTeX | Mixed text + math (use `$...$` for math) |
| `MathTex` | LaTeX | Pure math (always in math mode, `align*` env) |
| `Typst` / `TypstMath` | Typst | Modern alt to LaTeX (if installed) |

Always use raw strings for LaTeX: `MathTex(r"\frac{1}{2}")`. To color parts of an equation, isolate them with `substrings_to_isolate` or `{{...}}` double braces.

## Common animations (cheat sheet)

```python
Create(mob)              # draw a vector path
Write(mob)               # handwriting effect
FadeIn(mob) / FadeOut(mob)
Transform(a, b)          # morph a into b (a's variable now shows b)
ReplacementTransform(a, b)  # morph and replace a with b in scene
GrowFromCenter(mob) / GrowFromEdge(mob, edge)
Rotate(mob, PI/4)
MoveToTarget(mob)        # animate to mob.target (set via mob.generate_target())
```

Composition:
```python
AnimationGroup(a, b, c, lag_ratio=0)     # 0 = simultaneous, 1 = sequential
Succession(a, b, c)                       # strictly sequential
LaggedStart(a, b, c, lag_ratio=0.1)       # staggered cascade
LaggedStartMap(FadeIn, vgroup, lag_ratio=0.1)
```

## Positioning essentials

```python
mob.move_to([1, 2, 0])              # absolute
mob.shift(RIGHT * 3)                # relative
mob.next_to(other, LEFT, buff=0.5)  # relative to another mobject
mob.to_edge(UP)                     # screen edge
mob.to_corner(UL)                  # screen corner
group = VGroup(a, b, c)
group.arrange(RIGHT, buff=0.5)      # lay out in a row
group.arrange_in_grid(rows=3, cols=4)
```

## Styling (VMobject only — shapes, text; not plain Mobject)

```python
mob.set_fill(RED, opacity=0.5)
mob.set_stroke(GREEN, width=3)
mob.set_color(BLUE)          # sets both fill and stroke
mob.scale(2)                 # about center by default
mob.rotate(PI / 4)           # radians; use DEGREES for degrees
```

## Running / rendering

```bash
manim [OPTIONS] file.py SceneName
  -p          preview (open after render)
  -ql -qm -qh -qp -qk   quality: low/medium/high/2K/4K
  -o NAME     output filename
  --format gif|png|mp4|webm
  -t          transparent background (outputs .mov/.webm)
  -s          save last frame as PNG only
  -n A,B      render only animations A..B (0-indexed)
  -a          render all Scene classes in the file
  --disable_caching   re-render everything
  --flush_cache       delete cached partials first
  -c WHITE    background color
```

Default output: `media/videos/<filename>/<quality>/SceneName.mp4`.

## Scene type selection

- **`Scene`** — default, fixed camera. Start here.
- **`MovingCameraScene`** — animate `self.camera.frame` (move/zoom). Use for pan-and-zoom.
- **`ThreeDScene`** — 3D mobjects, `set_camera_orientation(phi, theta)`, `move_camera(...)`.
- **`ZoomedScene`** — picture-in-picture zoomed view.

## Updaters (dynamic, frame-driven content)

```python
# updater with dt (delta time) — frame-rate independent
dot.add_updater(lambda m, dt: m.shift(RIGHT * dt))

# updater reacting to another mobject
dot.add_updater(lambda m: m.next_to(circle, RIGHT))

# regenerate a mobject every frame
circle = always_redraw(lambda: Circle(radius=tracker.get_value()))

# ValueTracker drives animations
tracker = ValueTracker(0)
self.play(tracker.animate.set_value(5))
```

## Most common mistakes (check these first when debugging)

1. **Using `self.add` when you meant `self.play`** — `add` is instant, no animation.
2. **Forgetting `from manim import *`** — almost all examples assume this.
3. **Plain `Mobject` has no `set_fill`/`set_stroke`** — only `VMobject` subclasses do. Use `Circle`/`Square`/`Text`, not `Mobject` directly.
4. **`Transform` vs `ReplacementTransform`** — `Transform` keeps the original variable pointing at the result; `ReplacementTransform` swaps the scene's mobject. Reusing a variable after `Transform` is fine; after `ReplacementTransform` the old mobject is gone.
5. **`.animate` for rotations** — can distort shapes because it interpolates point positions linearly. Use `Rotate(mob, angle)` instead.
6. **LaTeX not raw-string** — `Tex("\frac")` is wrong; use `Tex(r"\frac")`.
7. **Units are frame units, not pixels** — a `Square()` is 2 units wide, not 2px. The frame is 8 tall by default.
8. **Caching stale after edits** — if output looks wrong after code changes, run with `--disable_caching` or `--flush_cache`.
9. **z-order is add-order** — first `self.add` is in back. Use `mob.set_z_index(n)` to override.
10. **3D text unreadable** — in `ThreeDScene`, wrap with `.fix_in_frame()` or use `add_fixed_in_frame_mobjects(text)` so it faces the camera.

## When to go deeper

- Setting up a project, installing dependencies, or configuring output → `references/core_concepts.md`
- Building visuals, styling, text/math, or composing animations → `references/mobjects_animations.md`
- 3D, plotting, updaters, camera moves, custom animations, or output/caching issues → `references/advanced.md`

Keep scenes small and focused (one concept per Scene class). Prefer `VGroup` + `arrange` for layouts over manual positioning. Use `next_section()` to split long videos into chapters. Always render at low quality (`-ql`) while iterating, then `-qh` for the final.