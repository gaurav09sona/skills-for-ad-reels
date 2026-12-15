---
name: graphing
description: Axes, NumberPlane, plotting functions, parametric curves, area, Riemann rectangles.
metadata:
  tags: axes, graph, plot, parametric, numberplane, coordinate, c2p
---

# Graphing: Axes and Functions

## Axes — the 2D workhorse

```python
axes = Axes(
    x_range=[-3, 3, 1],     # [min, max, step]
    y_range=[-2, 10, 2],
    x_length=8,              # physical screen length
    y_length=5,
    axis_config={"include_tip": True, "include_numbers": True},
)
```

Key idea: `x_range`/`y_range` are the **math** domain, `x_length`/`y_length` are **screen** size. Mismatched ratios distort the plot. For functions where aspect matters (circles, geometry), pick lengths so screen units and math units agree.

Labels:

```python
axes.get_x_axis_label("x")
axes.get_y_axis_label(MathTex(r"f(x)"))
```

## NumberPlane — axes + background grid

Use when the grid itself is meaningful (linear transformations, complex plane, coordinate geometry). Heavier visually than `Axes`; don't use it just for plotting a function.

```python
plane = NumberPlane(
    x_range=[-4, 4], y_range=[-3, 3],
    background_line_style={"stroke_color": BLUE_D, "stroke_opacity": 0.4},
)
```

`ComplexPlane` is a `NumberPlane` variant with `n2p(complex_number)` / `p2n(point)` helpers.

## `c2p` — the only coordinate conversion you need

```python
axes.c2p(x, y)       # math coords → world position for Dot(), Line(), etc.
axes.p2c(point)      # world position → math coords
axes.i2gp(x, graph)  # x → point on a plotted graph
```

**Build everything math-related through `c2p`.** Hard-coding screen coordinates breaks the moment you change `x_length`/`y_length`.

```python
dot = Dot(axes.c2p(2, 4), color=RED)   # correct
dot = Dot([2, 4, 0], color=RED)        # broken — ignores axes scale
```

## Plotting functions

```python
graph = axes.plot(lambda x: x**2, color=BLUE, x_range=[-2, 2])
```

Always pass an `x_range` to `plot()` when the function has singularities or when you want to restrict the visible domain. Omitting it falls back to the axes' `x_range`, which often looks wrong for `tan`, `1/x`, etc.

Label a graph:

```python
label = axes.get_graph_label(graph, MathTex(r"y = x^2"), x_val=2, direction=UR)
```

## Parametric curves

On axes:

```python
curve = axes.plot_parametric_curve(
    lambda t: np.array([np.cos(t), np.sin(t), 0]),
    t_range=[0, 2 * PI],
)
```

Standalone (no axes):

```python
ParametricFunction(
    lambda t: np.array([t * np.cos(t), t * np.sin(t), 0]),
    t_range=[0, 4 * PI],
    color=YELLOW,
)
```

## Area under a curve

```python
area = axes.get_area(graph, x_range=[0, 2], color=BLUE, opacity=0.5)
```

For an area between two curves, pass `bounded_graph=other_graph`.

## Riemann rectangles

```python
rects = axes.get_riemann_rectangles(
    graph, x_range=[0, 3], dx=0.5, color=YELLOW, stroke_width=1,
)
```

Use `color=...`, not `colors=...`, for Manim CE 0.19 compatibility.

Animate `dx` via a `ValueTracker` + `always_redraw` to show convergence to the integral:

```python
dx_tracker = ValueTracker(1.0)
rects = always_redraw(lambda: axes.get_riemann_rectangles(
    graph, x_range=[0, 3], dx=dx_tracker.get_value(),
))
self.play(dx_tracker.animate.set_value(0.05), run_time=4)
```

## Moving point along a graph

Classic tangent/derivative visualization:

```python
x = ValueTracker(-2)
dot = always_redraw(lambda: Dot(axes.i2gp(x.get_value(), graph), color=YELLOW))
self.add(dot)
self.play(x.animate.set_value(2), run_time=4)
```

When drawing tangents, check Manim CE 0.19 signatures. Do not pass unsupported
kwargs such as `length=` to `Axes.get_tangent_line`; if you need a fixed visual
length, build a `Line` manually from nearby graph points.

## Animating graph creation

```python
self.play(Create(graph), run_time=2)
```

`Create` works well on curves. For filled areas, use `FadeIn` or `DrawBorderThenFill`.

## 3D surfaces — see 3d.md

Surface plots belong in `3d.md`. Short version: use `Surface(lambda u,v: axes.c2p(u, v, f(u,v)), ...)` inside a `ThreeDScene`.

## Graphing best practices

1. Always build dots/lines through `axes.c2p(...)`.
2. Pass explicit `x_range` to `plot()` when the function misbehaves near the axis limits.
3. Use `Axes` for plots, `NumberPlane` for geometry/transformations.
4. For convergence-style animations (Riemann sums, tangent lines), `ValueTracker` + `always_redraw` is the idiom.
5. Label graphs near a representative point, not at the curve's endpoint.
