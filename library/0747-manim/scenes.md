# Scenes

The `Scene` class is the container for everything Manim draws. You subclass it, implement `construct(self)`, and drive the animation from that method. A single Python file can hold multiple `Scene` subclasses — you pick which one to render by name on the command line.

## Minimum viable scene

```python
from manim import *

class MyScene(Scene):
    def construct(self):
        circle = Circle()
        self.play(Create(circle))
        self.wait()
```

Render:

```bash
uv run manim -ql scene.py MyScene
```

Three methods drive everything:

| Method | Purpose |
|---|---|
| `self.add(*mobjects)` | Put mobjects on screen immediately (no animation). |
| `self.play(*animations)` | Play one or more animations concurrently. Default `run_time=1`. |
| `self.wait(duration=1)` | Hold the current frame. Accepts a float. |

You can also `self.remove(*mobjects)` to un-add things. Static scenes that only need `self.add(...)` (no `play`) still render — you'll get a single-frame image.

## `construct` is the entry point — nothing else runs

Manim instantiates your scene class and calls `construct(self)`. `__init__`, `setup`, class attributes — none of those run your animation code. Anything that must render has to live inside `construct` or be called from it.

Helper methods and module-level functions are fine:

```python
class MyScene(Scene):
    def make_axes(self):
        return Axes(x_range=[-3, 3], y_range=[-2, 2])

    def construct(self):
        ax = self.make_axes()
        self.play(Create(ax))
```

## Multiple scenes in one file

```python
class Intro(Scene):
    def construct(self): ...

class Body(Scene):
    def construct(self): ...

class Outro(Scene):
    def construct(self): ...
```

Render one:        `uv run manim -ql scene.py Body`
Render all:        `uv run manim -ql scene.py -a`
Render a subset:   `uv run manim -ql scene.py Intro Outro`

If you omit the scene name and the file has only one, Manim picks it automatically. If there are multiple, Manim prompts.

## Scene-level attributes

You can set attributes on the scene to be used in `construct`:

```python
class StyledScene(Scene):
    primary = "#81b29a"
    accent = "#e07a5f"

    def construct(self):
        dot = Dot(color=self.primary)
        ...
```

(This pattern replaces the old manimgl `CONFIG = {...}` dictionary, which ManimCE removed in v0.2.0.)

## Sections (chapter markers for post-processing)

Split a render into named sections for downstream tools:

```python
class MyScene(Scene):
    def construct(self):
        self.next_section("intro")
        self.play(Write(Text("Hi")))

        self.next_section("body", skip_animations=False)
        self.play(Create(Circle()))
```

Pass `--save_sections` on the CLI to write each section as a separate video file.

## Three-dimensional scenes — `ThreeDScene`

Use `ThreeDScene` for any 3D geometry. It swaps in a `ThreeDCamera` with `phi`/`theta`/`gamma` controls.

```python
from manim import *

class Rotating3D(ThreeDScene):
    def construct(self):
        axes = ThreeDAxes()
        cube = Cube(side_length=2, fill_opacity=0.7, fill_color=BLUE)

        self.set_camera_orientation(phi=70 * DEGREES, theta=30 * DEGREES)
        self.add(axes, cube)
        self.begin_ambient_camera_rotation(rate=0.3)   # spins theta
        self.wait(4)
        self.stop_ambient_camera_rotation()
```

Key methods:

| Method | Purpose |
|---|---|
| `set_camera_orientation(phi=, theta=, gamma=, zoom=, frame_center=)` | Jump the camera to an orientation. Angles in radians (use `* DEGREES` for convenience). |
| `move_camera(phi=, theta=, …, run_time=)` | Smoothly animate the camera between orientations. |
| `begin_ambient_camera_rotation(rate=0.02, about="theta")` / `stop_ambient_camera_rotation(about="theta")` | Continuous spin. `about` ∈ {`"theta"`, `"phi"`, `"gamma"`}. |
| `add_fixed_in_frame_mobjects(*mobjects)` | Lock a 2D overlay (labels, HUD) to camera space — it won't rotate with the 3D scene. |
| `add_fixed_orientation_mobjects(*mobjects)` | Keep orientation fixed but allow translation in 3D space. |

Common 3D mobjects: `Cube`, `Sphere`, `Cone`, `Cylinder`, `Torus`, `Prism`, `Surface`, `ParametricSurface`.

## Moving / zooming in 2D — `MovingCameraScene`

For pan-and-zoom in a flat 2D scene (without the 3D camera's phi/theta complexity):

```python
class PanZoom(MovingCameraScene):
    def construct(self):
        dots = VGroup(*(Dot(point=[x, 0, 0]) for x in range(-5, 6)))
        self.add(dots)

        # Zoom in on the rightmost dot
        self.play(self.camera.frame.animate.set(width=2).move_to(dots[-1]))
        self.wait()
        # Zoom back out
        self.play(self.camera.frame.animate.set(width=14).move_to(ORIGIN))
```

`self.camera.frame` is a mobject like any other — animate it with `.animate`, `.shift`, `.scale`, `.move_to`, etc. Its `width`/`height` control the zoom level.

## Inset zoom — `ZoomedScene`

A `MovingCameraScene` variant that renders a second "zoomed" camera as an inset display.

```python
class Zoomed(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(
            zoom_factor=0.3,
            zoomed_display_height=2,
            zoomed_display_width=3,
            image_frame_stroke_width=20,
            zoomed_camera_config={"default_frame_stroke_width": 3},
            **kwargs,
        )

    def construct(self):
        dot = Dot(color=RED).shift(2 * LEFT)
        self.add(dot)
        self.activate_zooming(animate=True)
        zoomed_camera = self.zoomed_camera
        zoomed_display = self.zoomed_display
        self.play(zoomed_camera.frame.animate.move_to(dot))
        self.wait()
```

`activate_zooming(animate=True)` shows the inset display. Move `self.zoomed_camera.frame` around the main scene — the inset renders whatever it covers.

## VectorScene / LinearTransformationScene

For linear-algebra-heavy content, `VectorScene` and `LinearTransformationScene` (from `manim.scene.vector_space_scene`) provide helpers like `add_vector`, `apply_matrix`, `add_transformable_mobject`. Useful but niche — reach for them when the animation is about matrix transformations of a coordinate plane.

## Picking the right scene class

| Situation | Use |
|---|---|
| Flat 2D animation, no pan/zoom | `Scene` |
| 3D shapes, 3D camera | `ThreeDScene` |
| 2D with dynamic camera framing | `MovingCameraScene` |
| 2D with an inset zoom window | `ZoomedScene` |
| Linear-algebra demos with a `NumberPlane` | `LinearTransformationScene` |

All are imported with `from manim import *`.
