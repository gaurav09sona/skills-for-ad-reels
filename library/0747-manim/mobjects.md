# Mobjects

Any drawable thing in Manim is a **mobject** (mathematical object). You instantiate them, place them, style them, and compose them into groups. This file covers: text, geometric shapes, grouping, coordinate constants, and positioning/styling methods.

For plotting-specific mobjects (`Axes`, `NumberPlane`, `plot()`, etc.), see [plotting.md](plotting.md).

## Text: `Text` / `MarkupText` / `Tex` / `MathTex`

Decision tree:

```
Need math typesetting?
├── No, plain text/Unicode         → Text("Hello 你好")
├── No, but want inline formatting → MarkupText(...)
├── Yes, pure math                 → MathTex(r"\int_0^1 x^2\,dx")
└── Yes, prose + inline math       → Tex(r"Let $x \in \mathbb{R}$.")
```

### `Text` — Pango renderer, no LaTeX needed

```python
Text("Hello world", font_size=144)
Text("bold", weight=BOLD)
Text("italic", slant=ITALIC)
Text("colored", color=RED)
Text("Gradient", gradient=(RED, BLUE, GREEN))

# Color specific characters:
Text("Hello", t2c={"[1:-1]": BLUE})     # slice-style
Text("world", t2c={"rl": RED})          # substring-style
```

Supports any font installed on the system (`list_fonts` from `manimpango` shows available ones). Handles non-Latin scripts without extra setup. Disable ligatures with `disable_ligatures=True` if you need one-to-one character mapping for coloring.

`Text` subclasses `VGroup` internally — you can index into it (`text[0]`, `text[:3]`) to manipulate substrings.

### `MarkupText` — PangoMarkup (HTML-like)

```python
MarkupText(
    f'all in red <span fgcolor="{YELLOW}">except this</span>',
    color=RED,
)
```

Use when you need inline styling inside a single string. PangoMarkup ≈ HTML subset; consult the `MarkupText` docs for the full tag list.

### `Tex` — LaTeX text mode

```python
Tex(r"Let $x \in \mathbb{R}$.")      # prose + inline math
Tex(r"\LaTeX", font_size=144)
Tex("Part A", "Part B", "Part C")    # multiple substrings, addressable as tex[0], tex[1], tex[2]
```

Uses raw strings because `\` is a LaTeX escape. `Tex` wraps content in regular LaTeX text mode — math needs explicit `$…$` delimiters.

### `MathTex` — pure math mode (`align*`)

```python
MathTex(r"e^{i\pi} + 1 = 0")
MathTex(r"f(x) &= 3 + 2 \\ &= 5", font_size=96)   # & alignment works
```

Everything is inside an `align*` environment — no `$` needed. Use `&` for multi-line alignment, `\\` for linebreaks.

**Splitting into addressable parts.** Wrap logical chunks in `{{ ... }}` (with a space or line start before the opening) to make them separately-indexable sub-mobjects:

```python
eq = MathTex(r"{{ a^2 }} + {{ b^2 }} = {{ c^2 }}")
eq[0].set_color(RED)   # 'a^2'
eq[4].set_color(BLUE)  # 'c^2'
```

Useful with `TransformMatchingTex` for smooth equation-to-equation morphs.

### LaTeX fonts / extra packages

```python
tmpl = TexTemplate()
tmpl.add_to_preamble(r"\usepackage{mathrsfs}")
Tex(r"$\mathscr{H}$", tex_template=tmpl)

Tex(r"$x^2 + y^2$", tex_template=TexFontTemplates.french_cursive)
```

## Geometric shapes

All live under `manim.mobject.geometry.*` but are exported at top-level:

| Class | Key args |
|---|---|
| `Circle(radius=1, color=, ...)` | radius, stroke/fill |
| `Square(side_length=2)` | side length |
| `Rectangle(width=4, height=2)` | width, height |
| `Triangle()` | equilateral by default |
| `RegularPolygon(n=5, radius=1)` | number of sides |
| `Polygon(*points)` | explicit vertices |
| `Ellipse(width=, height=)` | width, height |
| `Arc(radius=, start_angle=, angle=)` | radius + angular span |
| `Line(start, end)` | two points |
| `Arrow(start, end, buff=)` | like `Line` with a tip |
| `DoubleArrow(start, end)` | arrows at both ends |
| `Dot(point=ORIGIN, radius=0.08)` | a small filled dot |
| `Vector(direction, color=)` | arrow from origin |
| `Sector(radius=, angle=)` | pie-slice |
| `Annulus(inner_radius=, outer_radius=)` | ring |

3D analogues (use inside `ThreeDScene`): `Cube`, `Sphere`, `Cone`, `Cylinder`, `Torus`, `Prism`, `Surface`, `ParametricSurface`, `Dot3D`, `Arrow3D`.

## Grouping — `VGroup`

Use `VGroup` whenever you need to treat multiple vector mobjects as one:

```python
shapes = VGroup(Circle(), Square(), Triangle())
shapes.arrange(RIGHT, buff=0.5)
shapes.set_color(BLUE)               # applies to all members
self.play(Create(shapes))
```

- Indexable: `shapes[0]`, slice with `shapes[:2]`.
- Arrangeable: `.arrange(direction, buff=, aligned_edge=)` lays members out in a row/column.
- Nest freely: `VGroup(VGroup(...), VGroup(...))` is normal.

`Group` (bare) exists too, but it's for heterogeneous mixes (e.g. `ImageMobject` + `VMobject`). For vector-only content, **prefer `VGroup`** — it's the idiomatic choice and some methods only work on VGroups.

## Coordinate constants

From `manim.constants` (all re-exported at top level):

| Constant | Vector |
|---|---|
| `ORIGIN` | `[0, 0, 0]` |
| `UP` | `[0, 1, 0]` |
| `DOWN` | `[0, -1, 0]` |
| `LEFT` | `[-1, 0, 0]` |
| `RIGHT` | `[1, 0, 0]` |
| `IN` | `[0, 0, -1]` |
| `OUT` | `[0, 0, 1]` |
| `UL`, `UR`, `DL`, `DR` | diagonals (sum of two unit vectors) |

Multiply by a scalar to get longer vectors: `2 * UP`, `3 * RIGHT + DOWN`.

Angle helpers:

- `PI = np.pi`
- `TAU = 2 * PI`
- `DEGREES = TAU / 360` (multiply a degree value by this to get radians: `45 * DEGREES`)

Default frame size: **8 units tall, ~14.22 units wide** (16:9). Origin = center of frame.

## Placement / positioning

Absolute:

```python
square.move_to(ORIGIN)
square.move_to([1, 2, 0])
square.shift(UP * 2)              # move by a vector
square.to_edge(UP)                # flush to top edge (with default buffer)
square.to_corner(UL)              # flush to corner
square.to_edge(RIGHT, buff=0.5)
```

Relative (positions this mobject relative to another):

```python
label.next_to(square, UP, buff=0.2)
label.next_to(square, RIGHT)
label.align_to(square, LEFT)       # align the LEFT edge to square's LEFT edge
```

Multiple-mobject layout:

```python
VGroup(a, b, c).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
VGroup(*dots).arrange_in_grid(rows=3, cols=4, buff=0.3)
```

Reading coordinates:

```python
square.get_center()        # [x, y, z]
square.get_top()           # top-center point
square.get_corner(UL)      # upper-left corner
line.get_start()
line.get_end()
line.point_from_proportion(0.5)   # midpoint of a curve
```

## Styling

Most visible mobjects are `VMobject` subclasses — they have separate stroke (outline) and fill:

```python
circle.set_stroke(color=GREEN, width=4, opacity=1.0)
circle.set_fill(PINK, opacity=0.5)                   # default opacity 0.0!
circle.set_color(BLUE)                               # stroke + fill
```

**Fill opacity defaults to 0.** If a fresh shape looks hollow, you forgot to set `fill_opacity` (either via `Circle(fill_opacity=1)` at construction or `.set_fill(color, opacity=1)` afterwards).

Named colors (from `manim.utils.color`):

- Basics: `RED`, `ORANGE`, `YELLOW`, `GREEN`, `BLUE`, `PURPLE`, `PINK`, `TEAL`, `WHITE`, `BLACK`, `GRAY`.
- Shade variants: `RED_A`, `RED_B`, `RED_C`, `RED_D`, `RED_E` (lightest to darkest); same scheme for other base colors.
- `GRAY_A` … `GRAY_E`.
- Hex strings work anywhere a color goes: `Circle(color="#81b29a")`.

## Sizing

```python
square.scale(2)                       # uniform scale
square.scale([2, 1, 1])               # non-uniform (stretch)
square.stretch(factor=2, dim=0)       # stretch along X axis
square.set(width=4)                   # resize to exact width
square.set(height=2)                  # resize to exact height
```

## Transformation methods

```python
square.rotate(PI / 4)                 # in-place rotation (2D: around center)
square.rotate(PI / 4, axis=OUT, about_point=square.get_corner(DL))
square.flip()                         # horizontal flip
square.flip(RIGHT)                    # flip around horizontal axis
```

All return the mobject, so they chain: `Square().shift(UP).rotate(PI/4).set_fill(RED, 1)`.

## Images and SVGs

```python
ImageMobject("path/to/image.png").scale(0.5)
SVGMobject("path/to/drawing.svg", color=RED)
```

`ImageMobject` is not a `VMobject` — group with bare `Group`, not `VGroup`.

## `ValueTracker` and `DecimalNumber`

Covered in [animations.md](animations.md) under updaters — these are mobjects whose role is to drive numerical animation, not to be drawn as geometry.
