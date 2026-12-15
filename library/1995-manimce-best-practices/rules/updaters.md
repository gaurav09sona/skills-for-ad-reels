---
name: updaters
description: Updaters, ValueTracker, always_redraw — dynamic/parametric animations.
metadata:
  tags: updater, valuetracker, always_redraw, dynamic, parametric
---

# Updaters and Dynamic Animations

Updaters are functions that run every frame to keep a mobject in sync with other state. They are the only way to build *parametric* animations (plots that track a variable, labels that follow a point, traced paths, etc.).

## Basic updater

```python
from manim import *

class FollowDot(Scene):
    def construct(self):
        dot = Dot()
        label = Text("me").next_to(dot, UP)

        label.add_updater(lambda m: m.next_to(dot, UP))

        self.add(dot, label)
        self.play(dot.animate.shift(RIGHT * 3), run_time=2)
```

The updater runs on every frame while the mobject is in the scene. It must mutate the mobject in place.

## Updater signatures

```python
# 1-arg: just the mobject
mob.add_updater(lambda m: m.move_to(target.get_center()))

# 2-arg: mobject + dt (seconds since last frame)
mob.add_updater(lambda m, dt: m.rotate(dt * PI))   # ~half rotation per second
```

Use the `dt` form for time-based effects (continuous rotation, flicker). It's frame-rate independent.

## `ValueTracker` — the animatable parameter

A "mobject" whose only state is a number. Use it as the *source of truth* for anything you want to animate continuously.

```python
class Parametric(Scene):
    def construct(self):
        t = ValueTracker(0)

        number = DecimalNumber(0, num_decimal_places=2).add_updater(
            lambda m: m.set_value(t.get_value())
        )
        circle = Circle().add_updater(lambda m: m.set_width(t.get_value()))

        self.add(number, circle)
        self.play(t.animate.set_value(4), run_time=3)
```

API:
- `tracker.get_value()` — read
- `tracker.set_value(x)` — write (non-animated)
- `tracker.increment_value(dx)` — add dx
- `self.play(tracker.animate.set_value(x))` — animate to x

**`ValueTracker` does not overload arithmetic operators.** No `tracker += 1`, no `tracker * 2`. Use the named methods.

## `always_redraw` — recompute a mobject each frame

When an updater would be complex (e.g., "redraw the tangent line at x = t"), rebuild the mobject from scratch:

```python
class Tangent(Scene):
    def construct(self):
        axes = Axes(x_range=[-3, 3], y_range=[-1, 9])
        graph = axes.plot(lambda x: x**2, color=BLUE)
        t = ValueTracker(1)

        tangent = always_redraw(lambda: Line(
            axes.c2p(t.get_value() - 1, (t.get_value() - 1)**2),
            axes.c2p(t.get_value() + 1, (t.get_value() + 1)**2),
            color=YELLOW,
        ))

        self.add(axes, graph, tangent)
        self.play(t.animate.set_value(-2), run_time=3)
```

Rule of thumb: if the updater body is more than ~2 lines of mutation, switch to `always_redraw` — it's easier to read and correct.

`always_redraw` returns a wrapper that replaces itself each frame. Add/remove it like any mobject; don't try to mutate it directly.

## `TracedPath` — built-in trail

```python
dot = Dot()
path = TracedPath(dot.get_center, stroke_color=YELLOW, stroke_width=2)
self.add(dot, path)
self.play(dot.animate.shift(RIGHT * 3 + UP * 2), run_time=3)
```

Pass a callable that returns a point (usually `mob.get_center` — note: no parens).

## Removing updaters

```python
mob.remove_updater(fn)       # specific updater
mob.clear_updaters()         # all
mob.suspend_updating()       # pause
mob.resume_updating()        # resume
```

**Always `clear_updaters()` before a `Transform` or `ReplacementTransform`** — otherwise the updater will keep mutating the target, usually snapping it back to wrong positions.

## Updaters run during `self.play` and `self.wait`

Any animation you play (including an unrelated one) advances time, so updaters fire. `self.wait(n)` also advances time — use it to let a physics-style updater evolve for a few seconds without other animations.

## Common patterns

```python
# Follow with offset
follower.add_updater(lambda m: m.next_to(leader, RIGHT, buff=0.3))

# Arrow pointing between two moving objects
arrow.add_updater(lambda m: m.put_start_and_end_on(
    start.get_right(), end.get_left()
))

# Continuous rotation
mob.add_updater(lambda m, dt: m.rotate(dt * PI))

# Point on a graph, parameterized by x
dot = always_redraw(lambda: Dot(axes.i2gp(t.get_value(), graph), color=YELLOW))
```

## Performance

Updaters run per frame. A scene with 500 updaters at 60fps does 30k calls/sec. Keep updater bodies cheap; avoid LaTeX rebuilds inside updaters (precompute outside, mutate attributes inside).

## Gotchas recap (see also pitfalls.md)

- Updater + `Transform` → clear updaters first.
- `ValueTracker` has no arithmetic operator overloads.
- `TracedPath(dot.get_center)` — pass the method, don't call it.
- If an updater references a local variable that later changes, it captures by closure — be explicit about what it tracks.
