---
name: core
description: Scene lifecycle, play/add/wait, animations, timing, and groups — the non-obvious essentials.
metadata:
  tags: scene, play, animate, run_time, rate_func, lag_ratio, animation
---

# Core: Scene, Animations, Timing

This file only covers what's non-obvious. Full API reference lives in Manim's docs.

## Runtime compatibility

Production renders run on Python 3.13, Manim CE 0.19.0, and NumPy 2.x.
Generated scenes must use APIs available in that stack.

- If NumPy is needed, use `np.trapezoid(...)`; never use removed `np.trapz(...)`.
- Avoid removed NumPy aliases such as `np.float`, `np.int`, `np.bool`, and `np.complex`.
- Prefer Python `math` or plain list comprehensions for small scalar calculations.
- Keep Manim calls compatible with CE 0.19 signatures; render-check errors are ground truth.

## Scene lifecycle

```python
from manim import *

class MyScene(Scene):
    def setup(self):
        # Runs once before construct. Use for camera/background config.
        self.camera.background_color = "#0e0e14"

    def construct(self):
        # All animation logic goes here.
        ...
```

- `Scene` — 2D, static camera.
- `MovingCameraScene` — 2D with `self.camera.frame` for zoom/pan.
- `ThreeDScene` — 3D with `set_camera_orientation` / `move_camera`.

Pick the scene class based on what you need. Don't use `MovingCameraScene` if you never move the camera; don't use `ThreeDScene` for flat visualizations (breaks some 2D behaviors).

## `play` accepts Animations, not mobjects

```python
self.play(Create(circle))          # OK
self.play(circle.animate.shift(UP)) # OK — .animate returns an Animation
self.play(circle)                   # TypeError
```

## The `.animate` syntax

`mob.animate.X()` returns an Animation that animates the effect of calling `X()` on `mob`. Chain as needed:

```python
self.play(square.animate.shift(RIGHT).rotate(PI/4).set_color(BLUE))
```

Limitations:
- `.animate` animates the end state, so intermediate visuals may be surprising for non-linear transforms (rotation, scale around off-center). For precise path control, use the explicit animation class (`Rotate`, `MoveAlongPath`).
- Cannot chain `.animate` with methods that return something other than the mobject.

## Choosing the right creation animation

| Mobject type | Use |
|---|---|
| `Circle`, `Line`, paths, shapes | `Create` |
| `Text`, `MathTex`, `Tex`, `MarkupText` | `Write` |
| Anything where fade suffices | `FadeIn` / `FadeOut` |
| Filled shape revealing | `DrawBorderThenFill` |
| Emphasis / appearance | `GrowFromCenter`, `SpinInFromNothing` |

`Create` on text looks ugly — always use `Write` for text-like mobjects.

## Choosing the right transform

- `Transform(a, b)` — morph `a` into `b`. `a` remains in scene, `b` is never added. Confusing; usually not what you want.
- `ReplacementTransform(a, b)` — morph `a` into `b`. `b` is what's in the scene after. **Default choice.**
- `TransformFromCopy(a, b)` — keep `a`, create a copy that morphs into `b`.
- `TransformMatchingTex(a, b)` — for `MathTex` where shared glyphs should travel. Requires matching fragments (see pitfalls #3).
- `TransformMatchingShapes(a, b)` — geometric version; matches by shape similarity.

## Timing: `run_time` and `rate_func`

```python
self.play(Create(circle), run_time=2, rate_func=linear)
```

- `run_time` default is 1 second. Keep most animations between 0.5–2s; anything slower needs a narrative reason.
- `rate_func` default is `smooth` — **don't explicitly pass `smooth`**, it's redundant.
- Use `linear` when the motion represents a uniform process (constant velocity, time-passing).
- Use `there_and_back` for quick emphasis (pulse, wiggle).
- Use `rush_into` / `rush_from` for accelerating / decelerating motion.

## Multiple animations: simultaneous vs staggered

```python
# Simultaneous (all start at t=0)
self.play(Create(a), FadeIn(b), Write(c))

# Staggered with overlap
self.play(LaggedStart(Create(a), FadeIn(b), Write(c), lag_ratio=0.3))

# Sequential (b starts when a ends)
self.play(Succession(Create(a), FadeIn(b)))
```

### `lag_ratio` — the single most-misunderstood number

- `0.0` — all start simultaneously (same as simultaneous `play`).
- `0.25`–`0.5` — wave effect, second starts ~quarter through first. **Good default for visual rhythm.**
- `1.0` — strictly sequential.

For a list of many mobjects, `lag_ratio ≈ 1/n` feels natural (each item starts as the previous finishes-ish).

```python
dots = VGroup(*[Dot() for _ in range(20)]).arrange(RIGHT, buff=0.2)
self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.05))
```

## `AnimationGroup` vs `LaggedStart` vs `Succession`

- `AnimationGroup(..., lag_ratio=0)` — explicit way to group simultaneous animations (used to share a `run_time` or `rate_func` across them).
- `LaggedStart(...)` — convenience for small overlap; defaults to `lag_ratio=0.05`.
- `Succession(...)` — equivalent to `LaggedStart(..., lag_ratio=1)`; sequential.

## `self.wait()` is not a pause of the caller

`self.wait(n)` records `n` seconds of video with current mobjects (and updaters) active. Use it after a scene beat to let viewers absorb. It also gives updaters time to run.

## `self.next_section(name)` for iterative rendering

Breaks the scene into cacheable chunks. With `--save_sections`, each section renders separately. Edit scene 3 of 10 → only scene 3 re-renders.

```python
def construct(self):
    self.next_section("intro")
    ...
    self.next_section("proof")
    ...
```

Render with `manim --save_sections -pql file.py MyScene`. (See `cli.md`.)

## Common anti-patterns

- `self.play(rate_func=smooth, ...)` — redundant, `smooth` is default.
- `self.play(anim, run_time=0)` — doesn't skip; use `self.add(...)` for instant.
- `self.wait(0.01)` — if you just need a tiny pause, use `self.wait(0.1)` or omit; sub-tenth-second pauses are lost to frame rounding.
- Re-creating the same mobject inside `construct()` instead of `.copy()` — slow and wastes a TeX compile for MathTex.
