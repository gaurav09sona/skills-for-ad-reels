---
name: pitfalls
description: The 15 most common ManimCE traps that silently produce broken or ugly output. READ THIS FIRST.
metadata:
  tags: pitfalls, gotchas, common-errors, debugging, traps
---

# ManimCE Pitfalls — Read This First

These are the failures that eat hours. Every item here is something the docs don't warn you about but will bite you.

## 1. `self.camera.frame` only exists in `MovingCameraScene`

Plain `Scene` has no camera frame — attempting `self.camera.frame.animate.scale(0.5)` will raise `AttributeError`. If you need zoom or pan, inherit from `MovingCameraScene`. For 3D, use `ThreeDScene` and `self.move_camera(...)` instead.

```python
class Zoom(MovingCameraScene):  # NOT Scene
    def construct(self):
        self.play(self.camera.frame.animate.scale(0.5))
```

## 2. `add_fixed_in_frame_mobjects` must come before the mobject's first animation

In `ThreeDScene`, 2D HUD elements (titles, equations) that should not rotate with the camera need `self.add_fixed_in_frame_mobjects(mob)` **before** you play anything with them. Also: don't also `self.add(mob)` or include them in the scene's rotating mobjects — they'll duplicate or jitter.

```python
title = Text("HUD").to_corner(UL)
self.add_fixed_in_frame_mobjects(title)  # BEFORE play
self.play(Write(title))
```

## 3. `TransformMatchingTex` silently fails on mismatched glyph groups

If the source and target `MathTex` are constructed as single strings with different glyph counts, matching is unreliable — you'll see random characters fly across the screen. Fix: split both into matching `MathTex` fragments, or use `substrings_to_isolate=[...]`.

```python
# Fragile:
self.play(TransformMatchingTex(MathTex("a+b=c"), MathTex("c=a+b")))

# Robust:
src = MathTex("a", "+", "b", "=", "c")
dst = MathTex("c", "=", "a", "+", "b")
self.play(TransformMatchingTex(src, dst))
```

## 4. `self.play(vgroup)` is invalid — VGroups aren't animations

`play` accepts `Animation` objects, not mobjects. Use `FadeIn(vgroup)`, `Create(vgroup)`, or `vgroup.animate.shift(...)`.

```python
self.play(group)                 # TypeError
self.play(FadeIn(group))         # OK
self.play(group.animate.shift(UP))  # OK
```

## 5. `rate_func=smooth` is already the default — don't specify it

Every animation uses `smooth` unless you override. Passing `rate_func=smooth` is noise. Only name a rate function when you actually want `linear`, `there_and_back`, `rush_into`, `rush_from`, or a custom one.

## 6. `Create(Text)` looks weird — use `Write(Text)`

`Create` traces the outline of paths. On text that's a bunch of disjoint glyphs, the result is ugly. Use `Write` for `Text`, `MathTex`, `Tex`, `MarkupText`; use `Create` for geometric mobjects (`Circle`, `Line`, paths).

## 7. `Transform(a, b)` leaves `a` in the scene, not `b`

After `Transform(a, b)`, the mobject still present is `a` (now looking like `b`). `b` was never added. If you want to keep animating the new shape, use `ReplacementTransform(a, b)` so `b` is what remains.

```python
self.play(ReplacementTransform(circle, square))
self.play(square.animate.shift(RIGHT))   # works
# vs. Transform: you'd need `circle.animate.shift(RIGHT)` — confusing
```

## 8. `Text(font="...")` falls back silently if the font is missing

Manim uses system fonts via Pango. If the font isn't installed, Manim picks a default without warning, and your layout shifts. Either check `manim checkhealth` ships your fonts, or stick to fonts you know are available on the render machine.

## 9. Background color must be set on `self.camera`, not on the `Scene`

```python
# In construct() or setup():
self.camera.background_color = "#1a1a2e"   # OK
```

Or globally via `manim.cfg` or `config.background_color`. Don't expect `Scene.background_color` to exist.

## 10. `ValueTracker` does NOT support arithmetic operators

`tracker += 1`, `tracker *= 2`, `tracker - 5` — none of these work. Use `tracker.increment_value(1)`, `tracker.set_value(x)`, `tracker.get_value()`. To animate: `self.play(tracker.animate.set_value(5))`.

## 11. Updaters + `self.play(Transform(...))` = chaos

If a mobject has an active updater and you `Transform` it, the updater keeps firing on the transformed target each frame, often snapping it back. Pattern: `mob.clear_updaters()` before transforming, or use `always_redraw(lambda: ...)` so the construction is declarative.

## 12. LaTeX errors are cryptic — check the preamble first

Most "MathTex fails to compile" errors are missing packages (e.g., `mathrsfs`, `physics`, `bm`) or unescaped special chars (`%`, `&`, `_` outside math). Fix with a custom `TexTemplate`:

```python
template = TexTemplate()
template.add_to_preamble(r"\usepackage{amsmath}\usepackage{mathrsfs}")
eq = MathTex(r"\mathscr{L}", tex_template=template)
```

Always use raw strings (`r"..."`) so `\` isn't interpreted by Python.

## 13. `MathTex` multi-string wraps in `align*`; single-string does not

- `MathTex(r"x = y")` → plain math mode.
- `MathTex(r"x &= 1 \\", r"y &= 2")` → wrapped in `align*`, so `&` is required.

Don't use `&` alignment in a single-string `MathTex` — it will fail to compile.

## 14. `self.next_section("name")` is your rendering superpower

For long scenes, split with `self.next_section("intro", skip_animations=False)`. With `--save_sections`, each section renders to its own file and caches independently. Iterating on scene 3 of 10 no longer means re-rendering 1 and 2. Almost nobody uses this; it's a 10× productivity win.

```python
def construct(self):
    self.next_section("intro")
    ...
    self.next_section("proof")
    ...
```

Render with `manim --save_sections -pql file.py Scene`.

## 15. Cairo vs OpenGL renderer diverge on 3D

The `--renderer=opengl` path supports interactive preview and is faster, but `Surface`, `set_shade_in_3d`, and some `ThreeDAxes` parameters behave differently or break. Default Cairo is safer for final renders. If you use `opengl`, test both paths before committing to a look.

## 16. Z-ordering: `set_z_index` beats `add()` order

Drawing order is determined by `add()` call sequence by default, but this is fragile when you animate in/out. Prefer `mob.set_z_index(n)` for anything whose layering matters (e.g., labels over shapes, highlights over base geometry).

```python
highlight.set_z_index(10)  # always on top
base.set_z_index(0)
```

## 17. `config` changes must happen before Scene instantiation

```python
from manim import config
config.frame_rate = 60
config.pixel_width = 1920

class MyScene(Scene): ...   # config used at render time
```

Mutating `config` inside `construct()` is too late for most settings.

## 18. Cache invalidation — when output looks stale

Manim caches partial movie files aggressively. If your edits "don't show up," render with `--disable_caching` once. Long-term fix: trust sections (see #14).

---

## Quick debug checklist

When a scene produces unexpected output:

1. Are you actually using ManimCE (`from manim import *`) and not ManimGL (`from manimlib import *`)?
2. If 3D: is your camera oriented (`self.set_camera_orientation(phi=..., theta=...)`)?
3. Are HUD elements registered with `add_fixed_in_frame_mobjects` before play?
4. Is any mobject carrying an orphan updater from an earlier scene step?
5. Did you `self.play(mob)` instead of `self.play(FadeIn(mob))`?
6. For `TransformMatchingTex`: do source and target have matching fragment counts?
7. For LaTeX: is the string a raw string (`r"..."`) with proper escaping?
8. For caching weirdness: `--disable_caching` once, then re-enable.
