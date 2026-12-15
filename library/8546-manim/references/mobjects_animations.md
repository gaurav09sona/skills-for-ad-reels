# Manim Mobjects, Text, Animations & Layout

> Read this when: building visuals, styling, writing text/math, composing animations, or laying out mobjects.

## Table of Contents
1. [Mobject Hierarchy & Common Mobjects](#1-mobject-hierarchy--common-mobjects)
2. [Positioning & Layout](#2-positioning--layout)
3. [Styling (Color, Stroke, Fill, Sheen)](#3-styling-color-stroke-fill-sheen)
4. [Text & Math (Text, Tex, MathTex, MarkupText, Typst)](#4-text--math)
5. [Animations Reference](#5-animations-reference)
6. [Rate Functions](#6-rate-functions)
7. [Animation Composition](#7-animation-composition)
8. [Custom Animations](#8-custom-animations)

---

## 1. Mobject Hierarchy & Common Mobjects

```
Mobject (abstract)
├── VMobject (vectorized — fill/stroke)
│   ├── shapes: Circle, Square, Rectangle, Triangle, RoundedRectangle, Line, Dot, Arrow, Brace, Annulus, Arc, Polygon, RegularPolygon, Star
│   ├── text: Text, Tex, MathTex, MarkupText, Typst, TypstMath, Paragraph, BulletedList
│   ├── graphing: Axes, NumberLine, NumberPlane, ComplexPlane, FunctionGraph
│   ├── 3D: Cube, Sphere, Prism, Surface, Dot3D
│   ├── SVGMobject
│   └── VGroup
├── ImageMobject
├── PMobject (point cloud)
└── Group
```

### Common shapes
```python
Circle(radius=1)
Square(side_length=2)
Rectangle(width=4, height=2)
RoundedRectangle(corner_radius=0.5, width=4, height=2)
Triangle()
Line(start=LEFT, end=RIGHT)
Dot(point=ORIGIN, radius=0.08)
Arrow(start=LEFT, end=RIGHT, buff=0.25)
Brace(mobject, direction=DOWN)
Annulus(inner_radius=1, outer_radius=2)
Arc(radius=1, start_angle=0, angle=PI/2)
Polygon(*points)
RegularPolygon(n=6)
Star(n=5)
```

### VGroup (container)
```python
group = VGroup(circle, square, triangle)
group.add(triangle)
group.remove(circle)
group[0]                  # first child
len(group)
```

---

## 2. Positioning & Layout

### Direction constants
```python
ORIGIN, UP, DOWN, LEFT, RIGHT, IN, OUT
UL, UR, DL, DR          # diagonals
ZERO                    # alias for ORIGIN
```
Frame is 8 units tall, ~14.22 wide by default. +x right, +y up, +z out of screen.

### Positioning methods
```python
mob.move_to([1, 2, 0])                  # absolute
mob.move_to(other_mobject)              # to another's center
mob.shift(RIGHT * 3 + UP * 2)           # relative
mob.next_to(other, LEFT, buff=0.5)      # relative to another mobject
mob.align_to(other, LEFT)               # align edges
mob.to_edge(UP, buff=0.5)               # screen edge
mob.to_corner(UL)                       # screen corner
```

### Buff constants
```python
SMALL_BUFF = 0.1
MED_SMALL_BUFF = 0.25
MED_BUFF = 0.5
DEFAULT_MOBJECT_TO_EDGE_BUFFER
DEFAULT_MOBJECT_TO_MOBJECT_BUFFER
```

### Layout with VGroup
```python
group = VGroup(a, b, c)
group.arrange(RIGHT, buff=0.5)          # row
group.arrange(UP, buff=0.5)             # column
group.arrange_in_grid(rows=3, cols=4, buff=0.3)
group.arrange_in_grid(buff=MED_LARGE_BUFF)   # auto rows/cols
```

### Coordinate getters
```python
mob.get_center(), get_top(), get_bottom(), get_left(), get_right()
mob.get_start(), get_end()              # Line/Arrow
mob.get_boundary_point(unit_vector)
mob.point_from_proportion(t)            # t in [0,1] along path
mob.get_critical_point(direction)       # e.g. UL → upper-left corner
```

---

## 3. Styling (Color, Stroke, Fill, Sheen)

Only `VMobject` subclasses support fill/stroke. Plain `Mobject` only has `set_color`.

```python
mob.set_fill(color=RED, opacity=0.5)
mob.set_stroke(color=GREEN, width=3, opacity=1.0)
mob.set_color(BLUE)                     # both fill and stroke
mob.set_opacity(0.7)                    # both fill and stroke opacity
mob.set_sheen(factor=-0.3, direction=DR)  # directional gradient
mob.set_z_index(5)                      # higher = in front
```

### Colors
Manim exposes a rich palette: `RED, BLUE, GREEN, YELLOW, PURPLE, ORANGE, PINK, WHITE, BLACK, TEAL, GOLD, MAROON, ...` plus shades `RED_A`..`RED_E`, `BLUE_A`..`BLUE_E`, etc. Use `ManimColor("#RRGGBB")` for hex, or `ManimColor("#RRGGBBAA")` for alpha.

### Gradients
```python
text = Text("Hello", gradient=(RED, BLUE, GREEN))
# per-character gradient via t2g:
Text("World", t2g={"World": (RED, BLUE)})
```

### Stroke on background
```python
mob.set_stroke(color=BLACK, background=True)  # draw behind fill
```

---

## 4. Text & Math

### Class selection
| Class | Backend | Math mode? | Use for |
|-------|---------|-----------|---------|
| `Text` | Pango | no | plain text, any script, custom fonts |
| `MarkupText` | Pango | no | inline `<span>`/`<b>`/`<i>` styling |
| `Tex` | LaTeX | with `$...$` | mixed text + math |
| `MathTex` | LaTeX | always (align*) | pure math, aligned equations |
| `Typst` | Typst | with `$...$` | modern alt to LaTeX |
| `TypstMath` | Typst | always | pure math via Typst |

### Text (Pango)
```python
Text("Hello world", font_size=144)
Text("Noto Sans", font="Noto Sans")          # custom font (must be installed)
Text("Italic", slant=ITALIC)
Text("Bold", weight=BOLD)
Text("RED", color=RED)
Text("Hello", gradient=(RED, BLUE, GREEN))
```

#### Per-character coloring (`t2c`)
```python
Text('Hello', t2c={'[1:-1]': BLUE})   # by Python slice → 'ell' blue
Text('World', t2c={'rl': RED})        # by substring → 'rl' red
```

#### Per-character gradient (`t2g`)
```python
Text('Hello', t2g={'[1:-1]': (RED, GREEN)})
```

#### Disable ligatures
```python
Text("fl ligature", disable_ligatures=True)  # prevents 'fi'/'fl' coloring issues
```

### MarkupText (Pango markup)
```python
MarkupText(
    '<span underline="double" underline_color="green">double underline</span>'
    '<span fgcolor="{}">yellow bit</span>'.format(YELLOW),
    color=RED, font_size=34
)
```
Supported tags: `<span>`, `<b>`, `<i>`, `<u>`, `<s>`, `<tt>`, `<big>`, `<small>`, `<sup>`, `<sub>`.

### Tex (LaTeX)
```python
Tex(r"\LaTeX", font_size=144)
Tex(r"$x^2 + y^2 = z^2$")          # inline math with $...$
Tex(r"Hello $x^2$ world")          # mixed
```
**Always use raw strings** (`r"..."`) — LaTeX backslashes break regular strings.

### MathTex (pure math, always in math mode)
```python
MathTex(r"e^{x} = x^0 + x^1 + \frac{1}{2} x^2")
# multiline aligned (align* environment)
MathTex(
    r"f(x) &= 3 + 2 + 1 \\"
    r"&= 5 + 1 \\"
    r"&= 6",
    font_size=96
)
```

#### Isolating parts for coloring
```python
# via substrings_to_isolate
eq = MathTex(r"e^{x} = x^0 + x^1 + \frac{1}{6} x^3 + \cdots",
             substrings_to_isolate="x")
eq.set_color_by_tex("x", YELLOW)

# via double braces {{...}} — each group becomes a separate submobject
eq = MathTex(r"{{ a^2 }} + {{ b^2 }} = {{ c^2 }}")
eq[0].set_color(RED)   # a^2
eq[1].set_color(GREEN) # b^2
```

### Custom LaTeX templates
```python
tmpl = TexTemplate()
tmpl.add_to_preamble(r"\usepackage{mathrsfs}")
Tex(r"$\mathscr{H} \rightarrow \mathbb{H}$", tex_template=tmpl)

# built-in font templates
Tex(r"$x^2$", tex_template=TexFontTemplates.french_cursive)
Tex('Hello 你好', tex_template=TexTemplateLibrary.ctex)  # Chinese
```

### Common LaTeX pitfalls
1. **Not raw strings** — `Tex("\frac")` is wrong; use `Tex(r"\frac")`.
2. **Ligatures** — `fi`/`fl` can merge and break per-character coloring. Use `disable_ligatures=True` on `Text`.
3. **Math mode confusion** — `MathTex` is always math; `Tex` needs `$...$` for math.
4. **Missing packages** — use `TexTemplate.add_to_preamble(r"\usepackage{...}")`.
5. **Grouping for submobjects** — use `{{...}}` so Manim treats each as a separate piece.

---

## 5. Animations Reference

### Creation / drawing (`manim.animation.creation`)
```python
Create(mob)                  # incrementally draw a vector path
Uncreate(mob)               # reverse of Create
DrawBorderThenFill(mob)      # outline first, then fill
Write(mob)                   # handwriting effect
Unwrite(mob)                 # erase
SpiralIn(mob)                # spiral entrance
ShowIncreasingSubsets(mob)   # reveal submobjects one by one
AddTextLetterByLetter(text)  # letter-by-letter reveal
RemoveTextLetterByLetter(text)
```

### Fading (`manim.animation.fading`)
```python
FadeIn(mob)                          # basic fade in
FadeIn(mob, shift=DOWN, scale=0.66)  # shift + scale while fading in
FadeIn(mob, target_position=dot)      # start from dot's position
FadeOut(mob)
FadeOut(mob, shift=DOWN*2, scale=1.5)
```

### Growing (`manim.animation.growing`)
```python
GrowFromPoint(mob, point)
GrowFromCenter(mob)
GrowFromEdge(mob, edge)      # e.g. LEFT, DOWN
GrowArrow(arrow)             # from start to tip
SpinInFromNothing(mob)
```

### Transform (`manim.animation.transform`)
```python
Transform(a, b)                       # morph a into b (a's var now shows b)
ReplacementTransform(a, b)            # morph and replace a with b in scene
TransformFromCopy(a, b)               # transform a copy of a into b
ClockwiseTransform(a, b)              # arc path clockwise
CounterclockwiseTransform(a, b)
MoveToTarget(mob)                     # animate to mob.target
FadeToColor(mob, color)
ScaleInPlace(mob, factor)
ShrinkToCenter(mob)
Restore(mob)                          # restore saved state (mob.save_state())
CyclicReplace(*mobs)                  # rotate positions
Swap(*mobs)                           # swap positions
```

#### `Transform` API
```python
Transform(
    mobject, target_mobject,
    path_func=None,          # custom interpolation function
    path_arc=0,              # arc angle (radians) for curved path
    path_arc_axis=OUT,
    path_arc_centers=None,
    replace_mobject_with_target_in_scene=False,  # True → ReplacementTransform
)
```

#### `MoveToTarget` pattern
```python
mob.generate_target()        # creates mob.target as a copy
mob.target.shift(RIGHT * 3)  # modify the target
self.play(MoveToTarget(mob)) # animate mob → mob.target
```

### Rotation & movement
```python
Rotate(mob, angle, axis=OUT, about_point=None)   # radians
Rotate(mob, 90 * DEGREES)
MoveAlongPath(mob, path_mobject)                  # follow a path
```

### `.animate` syntax
```python
self.play(mob.animate.shift(RIGHT * 2))
self.play(mob.animate.rotate(PI / 4))
self.play(mob.animate.set_fill(RED, opacity=0.5))
self.play(mob.animate.shift(UP).rotate(PI / 2))   # chained
```
**Caveat:** `.animate` linearly interpolates point positions. For rotations this can distort shapes — prefer `Rotate(mob, angle)`. For path-following, use `MoveAlongPath` or `Transform(..., path_arc=...)`.

---

## 6. Rate Functions

Control easing via `rate_func=`. Default is `smooth`.

### Standard (importable directly)
```python
linear, smooth, smoothstep, smootherstep, smoothererstep
```

### Non-standard (`from manim.utils import rate_functions`)
```python
rate_functions.rush_into        # fast start, slow end
rate_functions.rush_from       # slow start, fast end
rate_functions.slow_into
rate_functions.double_smooth
rate_functions.there_and_back             # go and return
rate_functions.there_and_back_with_pause
rate_functions.running_start
rate_functions.wiggle
rate_functions.squish_rate_func
rate_functions.lingering
rate_functions.exponential_decay
```

### Easing functions (easings.net)
```python
rate_functions.ease_in_sine, ease_out_sine, ease_in_out_sine
rate_functions.ease_in_quad, ease_out_quad, ease_in_out_quad
rate_functions.ease_in_cubic, ease_out_cubic, ease_in_out_cubic
rate_functions.ease_in_quart, ease_out_quart, ease_in_out_quart
rate_functions.ease_in_quint, ease_out_quint, ease_in_out_quint
rate_functions.ease_in_expo, ease_out_expo, ease_in_out_expo
rate_functions.ease_in_circ, ease_out_circ, ease_in_out_circ
rate_functions.ease_in_back, ease_out_back, ease_in_out_back
rate_functions.ease_in_elastic, ease_out_elastic, ease_in_out_elastic
rate_functions.ease_in_bounce, ease_out_bounce, ease_in_out_bounce
```

### Usage
```python
self.play(Create(square), rate_func=linear)
self.play(Transform(a, b), rate_func=there_and_back)
self.play(MoveAlongPath(dot, line), rate_func=rate_functions.ease_in_sine)
```

---

## 7. Animation Composition

### AnimationGroup
```python
AnimationGroup(*animations, run_time=None, rate_func=linear, lag_ratio=0)
```
- `lag_ratio=0` → all simultaneous
- `lag_ratio=1` → fully sequential (equivalent to `Succession`)
- `0 < lag_ratio < 1` → staggered

```python
self.play(AnimationGroup(FadeIn(a), Create(b), run_time=2))
self.play(AnimationGroup(FadeIn(a), FadeIn(b), lag_ratio=0.25))
```

### Succession (strictly sequential)
```python
Succession(a.animate.move_to(p1), b.animate.move_to(p2), c.animate.move_to(p3))
```

### LaggedStart (staggered cascade)
```python
LaggedStart(*animations, lag_ratio=0.05, run_time=2)
# next animation starts when lag_ratio fraction of current is done
```

### LaggedStartMap (apply one animation to each submobject)
```python
LaggedStartMap(
    FadeIn, vgroup,
    lag_ratio=0.1, run_time=2,
)
# or with a custom arg creator:
LaggedStartMap(
    ApplyMethod, mob,
    lambda m: (m.set_color, YELLOW),
    lag_ratio=0.1,
)
```

---

## 8. Custom Animations

Subclass `Animation` and implement `interpolate_mobject(alpha)`:

```python
class Count(Animation):
    def __init__(self, number: DecimalNumber, start: float, end: float, **kwargs):
        super().__init__(number, **kwargs)
        self.start = start
        self.end = end

    def interpolate_mobject(self, alpha: float) -> None:
        value = self.start + (self.rate_func(alpha) * (self.end - self.start))
        self.mobject.set_value(value)

class CountingScene(Scene):
    def construct(self):
        number = DecimalNumber().set_color(WHITE).scale(5)
        number.add_updater(lambda n: n.move_to(ORIGIN))
        self.add(number)
        self.play(Count(number, 0, 100), run_time=4, rate_func=linear)
```

Key hooks:
- `interpolate_mobject(alpha)` — called every frame; `alpha` ∈ [0,1]. Apply `self.rate_func(alpha)` for easing.
- `begin()` — setup at animation start (e.g. snapshot start state)
- `finish()` — cleanup at end
- `clean_up_from_scene(scene)` — remove temp mobjects

For updaters-driven animations (frame-by-frame, not alpha-interpolated), see `references/advanced.md`.