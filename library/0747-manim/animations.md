# Animations

Animations are the transitions between mobject states. You pass them to `self.play(...)` inside `construct`. Two broad styles: **standalone Animation classes** (`Create`, `FadeIn`, `Transform`, …) and the **`.animate` syntax** (method-chaining on a mobject). Plus updaters and `ValueTracker` for continuous, frame-driven effects.

## The core rules

- Every animation has `run_time` (seconds) and `rate_func` (easing curve). Defaults: `run_time=1`, `rate_func=smooth`.
- `self.play(a, b, c)` runs `a`, `b`, `c` **concurrently**.
- `self.play(a); self.play(b)` runs them **sequentially**.
- `self.wait(t)` holds the frame for `t` seconds.

```python
self.play(Create(circle))                         # 1 second
self.play(Create(circle), run_time=3)             # 3 seconds
self.play(Create(circle), rate_func=linear)       # no easing
self.play(Create(c1), Create(c2), Create(c3))     # three at once
```

## Built-in animation classes

### Creation / destruction

| Animation | Effect |
|---|---|
| `Create(m)` | Draws the outline over time (stroke-by-stroke). |
| `Uncreate(m)` | Reverse of `Create`. |
| `Write(m)` | For text — draws strokes, then fills. Best for `Text`, `Tex`, `MathTex`. |
| `Unwrite(m)` | Reverse of `Write`. |
| `DrawBorderThenFill(m)` | Draw outline, then fade in the fill. |
| `ShowIncreasingSubsets(vgroup)` | Reveal members one at a time (works on any `VGroup`). |
| `AddTextLetterByLetter(text)` | Character-by-character typewriter effect. |

### Fading

```python
FadeIn(m, shift=DOWN)        # fades in while sliding down by 1 unit
FadeOut(m, shift=UP, scale=0.5)
FadeIn(m, target_position=LEFT * 3)   # fades in from an off-screen starting point
```

### Motion and transformation

| Animation | Effect |
|---|---|
| `Transform(a, b)` | `a` morphs into `b`'s points/attributes. After this, `a` is visually `b` but the variable name remains `a`. |
| `ReplacementTransform(a, b)` | Same visual effect, but `b` becomes the scene-displayed object — use when you want to continue referring to the target as `b`. |
| `TransformFromCopy(a, b)` | Copies `a`, morphs the copy into `b`, leaves `a` in place. |
| `TransformMatchingTex(eq1, eq2)` | For `MathTex` — matches tokens by content and morphs matched parts. Needs `{{ ... }}` grouping in both equations. |
| `TransformMatchingShapes(a, b)` | Generic version that matches sub-mobjects by shape similarity. |
| `Rotate(m, angle)` | Rotate `m` by `angle` radians. **Prefer over `.animate.rotate(…)`** for multiples of π. |
| `Swap(a, b)` | Swap two mobjects' positions. |
| `GrowFromCenter(m)`, `GrowFromEdge(m, edge)`, `GrowFromPoint(m, point)` | Scale from 0 to full size. |
| `ShrinkToCenter(m)` | Reverse of `GrowFromCenter`. |
| `SpinInFromNothing(m)` | Spin + grow. |
| `MoveAlongPath(m, path)` | Move `m` along a `VMobject` path (e.g. `ParametricFunction`). |
| `ApplyMethod(m.method, *args)` | Run a method as an animation. Usually obsolete — use `.animate` instead. |

### `Transform` vs. `ReplacementTransform`

After `Transform(a, b)`:

- The object on screen is visually `b`'s shape.
- The variable `a` still references it (as an object with the new shape); `b` is left out of the scene.
- Subsequent `self.play(a.animate.shift(UP))` moves this object.

After `ReplacementTransform(a, b)`:

- The object on screen is `b` (the target object).
- `a` was removed; `b` is now on the scene.
- Subsequent code references `b`, not `a`.

Rule of thumb: if you're doing a chain `a → b → c`, `ReplacementTransform(a, b); ReplacementTransform(b, c)` reads cleanly because each target becomes the new reference.

### Emphasis

```python
Indicate(m)             # quick scale-up-and-back with color flash
Circumscribe(m)         # briefly encircle with a rectangle
Flash(point)            # burst of lines from a point
FocusOn(point_or_m)     # flash + dim surroundings
Wiggle(m)               # shake
ApplyWave(m)            # sine wave deformation
```

## `.animate` syntax

`obj.animate.method(...)` turns `obj.method(...)` into an animation that interpolates between the current state and the state *after* the method call.

```python
self.play(square.animate.shift(UP))
self.play(square.animate.rotate(PI / 4).set_fill(RED, 1))    # chain: rotates AND fills
self.play(square.animate(run_time=2).shift(UP))              # per-call run_time
```

**Rules:**

- One `.animate` per mobject per `play()` call. Multiple `.animate` calls on the same object in one `play(...)` is a bug.
- Method calls are chained and only the *final state* is interpolated. So `sq.animate.shift(UP).scale(2)` interpolates from the starting state to `sq.shift(UP).scale(2)`.
- Pure rotations through multiples of π can look wrong under `.animate` because start and end points coincide. Use `Rotate(obj, PI)` instead.

## Composition: running many animations together

Three patterns for combining animations:

### Concurrent — just pass them to `play`

```python
self.play(Create(a), Create(b), FadeIn(c))
```

### `AnimationGroup` — concurrent, but treated as one animation

Useful when you want to nest it inside another composition (e.g. `Succession(AnimationGroup(...), AnimationGroup(...))`) or apply a single `run_time` to the whole thing.

```python
self.play(AnimationGroup(Create(a), Create(b), Create(c), lag_ratio=0))
```

### `LaggedStart` — staggered (most common for "cascade" effects)

```python
self.play(LaggedStart(
    FadeIn(a),
    FadeIn(b),
    FadeIn(c),
    lag_ratio=0.5,   # each animation starts when the previous is 50% done
))
```

`lag_ratio=0` → all start together (= `AnimationGroup`). `lag_ratio=1` → strictly sequential. In between → staggered. Typical value: `0.1` to `0.3`.

Shorthand on creation animations:

```python
self.play(Create(big_vgroup, lag_ratio=0.1))   # built-in stagger for VGroup members
```

### `Succession` — strict sequential, inside one `play()`

```python
self.play(Succession(FadeIn(a), Rotate(a, PI), FadeOut(a)))
# equivalent to three separate self.play() calls, but one block
```

## Timing: `run_time` and `rate_func`

```python
from manim import rate_functions

self.play(m.animate.shift(UP), run_time=2, rate_func=rate_functions.ease_in_out_cubic)
self.play(m.animate.shift(UP), rate_func=linear)
self.play(m.animate.shift(UP), rate_func=there_and_back)     # 0 → 1 → 0
self.play(m.animate.shift(UP), rate_func=smooth)             # default (ease-in-out)
```

Common `rate_func`s (all importable at top level or from `manim.utils.rate_functions`):
`linear`, `smooth`, `rush_into`, `rush_from`, `slow_into`, `double_smooth`, `there_and_back`, `there_and_back_with_pause`, `ease_in_sine`, `ease_out_sine`, `ease_in_out_sine`, and similar `ease_*` variants for cubic, quart, quint, expo, circ, back, elastic, bounce.

## Updaters — running logic every frame

An updater is a function Manim calls every frame while the mobject is on the scene. Two signatures:

```python
mob.add_updater(lambda m: m.next_to(other, RIGHT))           # no dt
mob.add_updater(lambda m, dt: m.rotate(dt))                  # with dt (frame delta)
```

The `dt` form makes the animation time-aware and prevents Manim from caching the frame (otherwise a static wait would render a single frozen frame — see the "time-based updaters" note in [gotchas.md](gotchas.md)).

Managing updaters:

```python
mob.suspend_updating()       # pause during an explicit animation
mob.resume_updating()
mob.remove_updater(fn)       # remove a specific updater
mob.clear_updaters()         # drop all of them
```

Typical pattern — a label that follows another mobject:

```python
square = Square().to_edge(UP)
label = DecimalNumber(0, num_decimal_places=2)
label.add_updater(lambda m: m.next_to(square, RIGHT))
label.add_updater(lambda m: m.set_value(square.get_center()[1]))
self.add(square, label)
self.play(square.animate.to_edge(DOWN), run_time=3)
```

## `ValueTracker` — animate a scalar

A `ValueTracker` is a mobject whose only purpose is to hold a number you can animate. Combine with updaters for arbitrary parameter-driven animation:

```python
t = ValueTracker(0)
dot = always_redraw(lambda: Dot(point=[t.get_value(), np.sin(t.get_value()), 0]))
self.add(t, dot)
self.play(t.animate.set_value(2 * PI), run_time=3, rate_func=linear)
```

`always_redraw(lambda: ...)` rebuilds the mobject every frame from a callable — often cleaner than using updaters on an existing mobject when the shape itself depends on a parameter.

## `DecimalNumber` / `Integer` / `Variable`

Mobjects designed to display numeric values:

```python
number = DecimalNumber(0, num_decimal_places=2, include_sign=True)
self.add(number)
self.play(number.animate.set_value(42))

# Or drive it from a ValueTracker:
t = ValueTracker(0)
number = DecimalNumber(0).add_updater(lambda m: m.set_value(t.get_value()))
self.add(t, number)
self.play(t.animate.set_value(100), run_time=3)
```

## Custom animations — subclass `Animation`

When built-ins don't fit, subclass `Animation` and override `interpolate_mobject(alpha)`:

```python
class Count(Animation):
    def __init__(self, number: DecimalNumber, start: float, end: float, **kwargs):
        super().__init__(number, **kwargs)
        self.start, self.end = start, end

    def interpolate_mobject(self, alpha: float) -> None:
        value = self.start + self.rate_func(alpha) * (self.end - self.start)
        self.mobject.set_value(value)

# Usage:
self.play(Count(number, 0, 100), run_time=4, rate_func=linear)
```

`alpha` goes from 0 → 1 over the run time. Apply `self.rate_func(alpha)` explicitly inside `interpolate_mobject` if you want the rate function to take effect.
