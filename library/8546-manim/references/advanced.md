# Manim Advanced: Camera, 3D, Graphing, Updaters, Output, Gotchas

> Read this when: working with 3D, plotting functions, dynamic/updater-driven scenes, camera movement, custom animations, output formats, or debugging.

## Table of Contents
1. [Camera System](#1-camera-system)
2. [3D Scenes & Mobjects](#2-3d-scenes--mobjects)
3. [Graphing & Plots](#3-graphing--plots)
4. [Updaters & Dynamic Scenes](#4-updaters--dynamic-scenes)
5. [Custom Mobjects](#5-custom-mobjects)
6. [Output Formats & Media Directory](#6-output-formats--media-directory)
7. [Caching](#7-caching)
8. [Common Patterns & Gotchas](#8-common-patterns--gotchas)

---

## 1. Camera System

### Default `Scene` camera
Fixed — cannot be moved. Captures the frame as-is.

### MovingCameraScene
The camera frame (`self.camera.frame`) is itself a mobject you can animate:
```python
class CameraMove(MovingCameraScene):
    def construct(self):
        s = Square(color=RED, fill_opacity=0.5).move_to(2*LEFT)
        t = Triangle(color=GREEN, fill_opacity=0.5).move_to(2*RIGHT)
        self.add(s, t)

        self.camera.frame.save_state()
        self.play(self.camera.frame.animate.move_to(s).set(width=s.width * 1.2))
        self.wait(0.3)
        self.play(self.camera.frame.animate.move_to(t).set(width=t.width * 2))
        self.play(Restore(self.camera.frame))   # back to saved state
```

#### Auto-zoom
```python
self.camera.auto_zoom(mobject_or_group, animate=True, margin=2)
```

### ThreeDScene camera
```python
class My3D(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=75 * DEGREES, theta=30 * DEGREES)
        # ... add 3D content ...
        self.move_camera(theta=60 * DEGREES, run_time=2)   # animate
        self.begin_ambient_camera_rotation(rate=0.02, about="theta")
        self.wait(3)
        self.stop_ambient_camera_rotation(about="theta")
```

`set_camera_orientation` / `move_camera` parameters:
- `phi` — polar angle (elevation from z-axis)
- `theta` — azimuthal angle (around z-axis)
- `gamma` — roll
- `zoom` — zoom factor
- `focal_distance`
- `frame_center`
- `distance`

Ambient rotation & 3D illusion:
```python
self.begin_ambient_camera_rotation(rate=0.02, about="theta")
self.stop_ambient_camera_rotation(about="theta")
self.begin_3dillusion_camera_rotation(rate=1)
self.stop_3dillusion_camera_rotation()
```

### ZoomedScene (picture-in-picture)
```python
class ZoomDemo(ZoomedScene):
    def construct(self):
        dot = Dot().set_color(GREEN)
        self.add(dot)
        self.activate_zooming(animate=False)
        self.wait(1)
        self.play(dot.animate.shift(LEFT))
        self.play(self.zoomed_camera.frame.animate.scale(4))
        self.play(self.zoomed_camera.frame.animate.shift(0.5 * DOWN))
```
Constructor options: `zoomed_display_height`, `zoomed_display_width`, `zoomed_display_corner`, `zoom_factor`, `zoom_activated`.

---

## 2. 3D Scenes & Mobjects

### ThreeDScene
```python
class My3DScene(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=75 * DEGREES, theta=30 * DEGREES)
        axes = ThreeDAxes()
        cube = Cube(fill_opacity=0.7)
        self.add(axes, cube)
        self.move_camera(theta=60 * DEGREES, run_time=2)
```

### 3D mobjects
```python
Cube(side_length=2)
Sphere(radius=1, resolution=(20, 20))
Prism(dimensions=[2, 3, 1])   # width, depth, height
Dot3D(point=ORIGIN, radius=0.05)
Surface(func, u_range, v_range, resolution=8)
```

### Surface (parametric)
```python
class ParaSurface(ThreeDScene):
    def func(self, u, v):
        return np.array([np.cos(u)*np.cos(v), np.cos(u)*np.sin(v), u])

    def construct(self):
        axes = ThreeDAxes(x_range=[-4,4], x_length=8)
        surface = Surface(
            lambda u, v: axes.c2p(*self.func(u, v)),
            u_range=[-PI, PI],
            v_range=[0, TAU],
            resolution=8,
        )
        self.set_camera_orientation(theta=70*DEGREES, phi=75*DEGREES)
        self.add(axes, surface)
```

### ThreeDAxes
```python
ThreeDAxes(
    x_range=[-4, 4], x_length=8,
    y_range=[-4, 4], y_length=8,
    z_range=[-2, 2], z_length=4,
)
```

### Fixed-in-frame mobjects (readable text in 3D)
In a `ThreeDScene`, text added normally will be oriented in 3D space and may be unreadable. To keep it facing the camera:
```python
text = Text("Always faces camera").fix_in_frame()
text.move_to(UP * 2)
self.add(text)
```
Or use scene-level methods:
```python
self.add_fixed_in_frame_mobjects(text)          # overlaid, always readable
self.add_fixed_orientation_mobjects(text)       # fixed angle relative to camera
self.remove_fixed_in_frame_mobjects(text)
self.remove_fixed_orientation_mobjects(text)
```

---

## 3. Graphing & Plots

### Axes
```python
axes = Axes(
    x_range=[-3, 3],
    y_range=[-2, 2],
    x_length=6,
    y_length=4,
    axis_config={"include_tip": True, "include_numbers": True},
)
```

### NumberPlane (grid)
```python
plane = NumberPlane(
    x_range=[-10, 10],
    y_range=[-10, 10],
    background_line_style={
        "stroke_color": BLUE_E,
        "stroke_width": 1,
    },
)
```

### ComplexPlane
```python
plane = ComplexPlane(x_range=[-5, 5], y_range=[-5, 5])
```

### Plotting functions
```python
axes = Axes()
sin_graph = axes.plot(lambda x: np.sin(x), color=PURPLE)
graph = axes.plot(lambda x: x**2, x_range=[-2, 3], use_vectorized=False)
```

### Parametric & function graphs
```python
curve = axes.plot_parametric_curve(lambda t: [t, np.sin(t), 0], t_range=[0, TAU])
func_graph = axes.plot(lambda x: np.exp(x), x_range=[-2, 2], color=YELLOW)
```

### Labels
```python
label = axes.get_graph_label(
    graph=sin_graph,
    label=MathTex(r"\sin(x)"),
    x_val=PI / 2,
    direction=UP,
)
```

### NumberLine
```python
NumberLine(
    x_range=[-5, 5],
    length=10,
    label_direction=UP,
    include_numbers=True,
)
```

### Coordinate system methods
- `c2p(x, y, z=0)` — coordinates → point
- `p2c(point)` — point → coordinates
- `i2gp(x, graph)` — input x → point on graph
- `n2p(number)` (NumberLine) — number → point
- `p2n(point)` (NumberLine) — point → number
- `get_graph_label(graph, label, x_val, direction)`
- `plot(lambda x: ..., x_range=...)`
- `plot_implicit_curve(lambda x, y: ...)`
- `add_coordinates()` — add tick labels

---

## 4. Updaters & Dynamic Scenes

Updaters are functions called every frame to update a mobject. They enable dynamic, frame-driven content that isn't a simple alpha-interpolated animation.

### `add_updater`
```python
# without dt — called every frame, no time info
dot.add_updater(lambda m: m.next_to(circle, RIGHT))

# with dt — delta time since last frame (frame-rate independent)
dot.add_updater(lambda m, dt: m.shift(RIGHT * dt))

# remove
dot.remove_updater(func)
dot.clear_updaters()
```

### `always_redraw`
Regenerates the entire mobject every frame — ideal for mobjects that depend on a changing value:
```python
tracker = ValueTracker(1)
circle = always_redraw(
    lambda: Circle(radius=tracker.get_value(), color=BLUE, fill_opacity=0.3)
)
label = always_redraw(
    lambda: MathTex(f"r = {tracker.get_value():.2f}").to_edge(UP)
)
self.add(circle, label)
self.play(tracker.animate.set_value(3))
```

### `ValueTracker`
A mobject holding a scalar that can be animated; other mobjects read it via updaters:
```python
tracker = ValueTracker(0)
pointer = Vector(DOWN)
pointer.add_updater(lambda m: m.next_to(number_line.n2p(tracker.get_value()), UP))
self.add(number_line, pointer)
self.play(tracker.animate.set_value(5))
```
Variants: `ComplexValueTracker`, `DecimalNumber` (displays a value).

### `f_always`
Function-based updater — calls a function every frame with current values:
```python
circle = Circle()
tracker = ValueTracker(0)
f_always(circle.move_to, lambda: RIGHT * tracker.get_value())
```

### Time-based updaters
```python
tracker = ValueTracker(0)
tracker.add_updater(lambda m, dt: m.increment_value(dt))   # +1 per second
dot = Dot().add_updater(lambda m: m.set_x(tracker.get_value()))
self.add(tracker, dot)
self.wait(2)   # dot moves for 2 seconds
```

### `always_update_mobjects` scene option
By default, updaters only run during `play()`, not `wait()`. To run them during `wait()` too:
```python
class MyScene(Scene):
    def __init__(self, **kwargs):
        super().__init__(always_update_mobjects=True, **kwargs)
```

---

## 5. Custom Mobjects

Subclass `VMobject` and define `generate_points`:
```python
class CustomMobject(VMobject):
    def __init__(self, color=BLUE, **kwargs):
        super().__init__(**kwargs)
        self.set_color(color)

    def generate_points(self):
        # define the shape's points
        self.set_points_as_corners([
            [-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 0]
        ])
```

For SVG-based custom mobjects, subclass `SVGMobject` and point to an SVG file.

---

## 6. Output Formats & Media Directory

### Default media layout
```
project/
└── media/
    ├── videos/<filename>/<quality>/SceneName.mp4
    │   └── partial_movie_files/SceneName_00001.mp4, ...
    ├── images/
    ├── text/
    └── Tex/
```

### Formats
```bash
manim --format mp4  scene.py SceneName   # default
manim --format gif  scene.py SceneName
manim --format png  scene.py SceneName   # last frame
manim --format webm scene.py SceneName
manim -s scene.py SceneName              # save last frame as PNG only
```

### Transparent background
```bash
manim -t scene.py SceneName
# outputs .mov or .webm (mp4 doesn't support alpha)
```
Programmatic:
```python
config.transparent = True
self.camera.background_color = ManimColor("#00000000")
```

### Custom output name & location
```bash
manim -o myvideo scene.py SceneName
# → media/videos/scene/<quality>/myvideo.mp4
```
Custom media dir: `config.media_dir` or `--media_dir`.

### Sections (chapter output)
```python
self.next_section("intro")
self.play(...)
self.next_section()
self.play(...)
```
```bash
manim --save_sections scene.py SceneName
# → media/videos/.../sections/SceneName_0000.mp4, SceneName_0001.mp4, SceneName.json
```

---

## 7. Caching

Manim caches each `play()` call by hashing its mobjects + params + config. Unchanged plays are skipped on re-render.

### Partial movie files
Each `play()` produces a partial mp4 in `partial_movie_files/`. After `construct()`, ffmpeg concatenates them into the final video.

### Flags
```bash
manim --disable_caching scene.py SceneName   # re-render every play
manim --flush_cache scene.py SceneName       # delete cached partials first
manim -n 0,10 scene.py SceneName             # render only plays 0..10
manim -n 5, scene.py SceneName               # from play 5 to end
```

Programmatic:
```python
config.disable_caching = True
config.flush_cache = True
```

**Tip:** if output looks stale after code edits, run with `--flush_cache` or `--disable_caching`.

---

## 8. Common Patterns & Gotchas

### `self.add` vs `self.play`
- `self.add(mob)` — instant, no animation.
- `self.play(anim)` — animated over `run_time`.
- Mixing them up is the #1 cause of "nothing animated" bugs.

### `Transform` vs `ReplacementTransform`
```python
Transform(a, b)                  # a's variable now refers to b's visual; a stays in scene
ReplacementTransform(a, b)       # a is removed from scene, b takes its place
```
- After `Transform`, reuse `a` — it now looks like `b`.
- After `ReplacementTransform`, `a` is gone; use `b`.

### `.animate` for rotations
`.animate.rotate(...)` interpolates point positions linearly and can distort shapes. Prefer:
```python
self.play(Rotate(mob, PI / 4))   # correct rotation
```

### z-order
Add-order determines layering (first added = back). Override with:
```python
mob.set_z_index(10)
```

### Opacity
```python
mob.set_fill(color=BLUE, opacity=0.5)
mob.set_stroke(color=RED, width=3, opacity=0.8)
mob.set_opacity(0.7)   # both fill and stroke
```

### Background color
```python
self.camera.background_color = WHITE
# or via CLI: -c WHITE
# or via config: config.background_color = WHITE
```

### Removing mobjects
```python
self.play(FadeOut(mob))   # animated
self.remove(mob)          # instant
```

### Units
Frame is 8 units tall, ~14.22 wide by default (16:9). A `Square()` is 2 units wide, not 2px. Use direction constants (`RIGHT`, `UP`) rather than raw numbers for clarity.

### LaTeX
- Always raw strings: `MathTex(r"\frac{1}{2}")`.
- `MathTex` is always in math mode; `Tex` needs `$...$` for math.
- For colored parts: `substrings_to_isolate="x"` + `set_color_by_tex("x", YELLOW)`, or `{{...}}` double braces.

### 3D text readability
In `ThreeDScene`, text added normally sits in 3D space and may be unreadable. Use:
```python
text = Text("label").fix_in_frame()
# or
self.add_fixed_in_frame_mobjects(text)
```

### Stale cache
If output doesn't reflect code changes: `--flush_cache` or `--disable_caching`.

### `from manim import *`
Almost all examples assume this import. Without it, `Scene`, `Circle`, `RIGHT`, etc. are undefined.

### Plain `Mobject` has no fill/stroke
Only `VMobject` subclasses support `set_fill` / `set_stroke`. Use `Circle`, `Square`, `Text`, etc., not `Mobject` directly.

### Iterating: render low quality
While developing, use `-ql` (fast). Switch to `-qh` or `-qk` only for the final render.

### One concept per Scene
Keep scenes small and focused. Use `self.next_section()` to split long videos into chapters, and `--save_sections` to output them separately.