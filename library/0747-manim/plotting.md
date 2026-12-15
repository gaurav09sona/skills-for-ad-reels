# Plotting

Manim has first-class support for coordinate systems, function plots, and related annotations. The main classes: `Axes`, `NumberPlane`, `PolarPlane`, `ComplexPlane`, `ThreeDAxes`, and `NumberLine`. They all subclass `CoordinateSystem`, so they share a plotting API.

## `Axes` — Cartesian axes

```python
ax = Axes(
    x_range=[-3, 3, 1],        # [min, max, step]
    y_range=[-2, 2, 0.5],
    x_length=8,                 # display width in scene units (optional)
    y_length=4,                 # display height (optional)
    tips=True,                  # arrow tips on axis ends
    axis_config={"include_numbers": True, "color": GRAY},
    x_axis_config={"numbers_to_exclude": [0]},
)
self.add(ax)
```

`x_range` / `y_range` accept `[min, max]` or `[min, max, step]` (step controls tick spacing). `x_length` / `y_length` default to a bit less than the frame size.

### Plotting a function

```python
graph = ax.plot(lambda x: x**2, x_range=[-2, 2], color=BLUE)
self.play(Create(graph))
```

`plot` returns a `ParametricFunction` (a `VMobject`). Keyword args:

- `x_range` — limit the drawn domain (defaults to the axes' `x_range`).
- `color` — stroke color.
- `use_smoothing=False` — disable interpolation between sample points (makes the graph look more angular).
- `use_vectorized=True` — if your function accepts a numpy array of x-values and returns an array; faster but requires a vectorized function.

### Parametric curves

```python
curve = ax.plot_parametric_curve(
    lambda t: np.array([np.cos(t), np.sin(2*t), 0]),
    t_range=[0, TAU],
    color=RED,
)
```

### Graph labels

```python
graph = ax.plot(lambda x: x**2)
label = ax.get_graph_label(graph, label="x^2", x_val=1.5, direction=UR)
self.add(graph, label)
```

`label` is automatically a `MathTex` unless you pass `Tex`/`Text` yourself.

### Coordinate labels / axis numbering

Numbers appear if you pass `axis_config={"include_numbers": True}` or call `ax.add_coordinates()` post-construction. Customize which numbers show with `numbers_to_include=[...]` and which to skip with `numbers_to_exclude=[...]`.

Add axis titles:

```python
labels = ax.get_axis_labels(x_label="t", y_label="f(t)")
self.add(ax, labels)
```

### Points and lines on the axes

Convert data-space coordinates to scene-space:

```python
p = ax.coords_to_point(1.5, 2.25)         # data (1.5, 2.25) -> scene [x,y,z]
dot = Dot(p, color=YELLOW)

# Inverse: scene point back to data coordinates
x, y = ax.point_to_coords(dot.get_center())
```

Vertical/horizontal lines from a point to the axes:

```python
line = ax.get_vertical_line(
    ax.coords_to_point(1.5, (1.5)**2),
    line_config={"dashed_ratio": 0.85},
)
```

### Riemann rectangles (area under curve)

```python
graph = ax.plot(lambda x: x**2, x_range=[0, 2])
rects = ax.get_riemann_rectangles(
    graph,
    x_range=[0, 2],
    dx=0.25,
    color=(TEAL, PURPLE),          # color gradient across rectangles
    fill_opacity=0.6,
    input_sample_type="left",       # or "right" or "center"
)
self.play(Create(rects))
```

### Area between curve and axis

```python
area = ax.get_area(graph, x_range=[0, 1], color=BLUE, opacity=0.3)
```

## `NumberPlane` — grid with axes

A `NumberPlane` is an `Axes` with a visible grid. Good default for math animations that aren't specifically about functions.

```python
plane = NumberPlane(
    x_range=[-7, 7, 1],
    y_range=[-4, 4, 1],
    background_line_style={
        "stroke_color": BLUE_D,
        "stroke_width": 1,
        "stroke_opacity": 0.5,
    },
)
self.add(plane)
```

Supports the same plotting API as `Axes` (`plane.plot(...)`, `plane.coords_to_point(...)`, etc.).

## `PolarPlane` / `ComplexPlane`

```python
polar = PolarPlane(radius_max=3)

complex_plane = ComplexPlane().add_coordinates()
```

`PolarPlane` gets radial and angular gridlines. `ComplexPlane` labels axes with imaginary/real conventions.

## `NumberLine`

A single axis — useful for timelines, number-line visualizations, etc.

```python
nl = NumberLine(
    x_range=[-5, 5, 1],
    length=10,
    include_numbers=True,
    include_tip=True,
)
self.add(nl)

# Put a labelled dot at x=2.5:
p = nl.n2p(2.5)                     # number to point
self.add(Dot(p, color=RED))
```

## `ThreeDAxes` — for `ThreeDScene`

```python
class Plot3D(ThreeDScene):
    def construct(self):
        axes = ThreeDAxes()
        surface = Surface(
            lambda u, v: axes.c2p(u, v, u**2 - v**2),
            u_range=[-2, 2],
            v_range=[-2, 2],
            resolution=(30, 30),
        )
        surface.set_style(fill_opacity=0.6, stroke_width=0.2)
        self.set_camera_orientation(phi=70 * DEGREES, theta=30 * DEGREES)
        self.add(axes, surface)
        self.begin_ambient_camera_rotation(rate=0.2)
        self.wait(4)
```

`c2p` is the short name for `coords_to_point`. `Surface` is a 3D parametric surface mobject.

## Animating a moving dot along a graph

```python
ax = Axes(x_range=[-3, 3], y_range=[-1, 9])
graph = ax.plot(lambda x: x**2, color=BLUE)
dot = Dot(ax.coords_to_point(-3, 9), color=YELLOW)

x = ValueTracker(-3)
dot.add_updater(lambda m: m.move_to(ax.coords_to_point(x.get_value(), x.get_value()**2)))

self.add(ax, graph, dot)
self.play(x.animate.set_value(3), run_time=4, rate_func=linear)
```

## Logarithmic scales

```python
ax = Axes(
    x_range=[0, 10, 1],
    y_range=[-2, 6, 1],
    axis_config={"include_numbers": True},
    y_axis_config={"scaling": LogBase(custom_labels=True)},
)
graph = ax.plot(lambda x: x**2, x_range=[0.001, 10], use_smoothing=False)
```

(`x_min > 0` for log scales — the transform is undefined at zero.)

## Interpolation caveat

`plot` samples the function at evenly-spaced x-values and interpolates with a smooth curve. If your function has sharp corners or high-frequency content (e.g. `sin(50*x)`), increase the sample rate by shrinking the step in `x_range=[x_min, x_max, step]`, or set `use_smoothing=False` to switch to straight-line segments.
