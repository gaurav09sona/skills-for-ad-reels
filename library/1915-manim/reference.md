# Manimgl API Quick Reference

## Mobject hierarchy

```
Mobject
 ├── Group                    # container for any Mobject
 ├── Point                    # single point
 ├── VMobject                 # vectorized (strokes, fills)
 │    ├── VGroup              # container for VMobjects
 │    ├── VectorizedPoint
 │    ├── DashedVMobject
 │    ├── Arc → Circle → Dot, SmallDot, Ellipse, Annulus
 │    ├── Line → DashedLine, Arrow, Vector, DoubleArrow
 │    ├── Polygon → Triangle, Rectangle → Square, RoundedRectangle
 │    ├── CubicBezier, Polyline
 │    ├── Sector, AnnularSector
 │    ├── Tex, TexText
 │    ├── Text, MarkupText, Code
 │    ├── SVGMobject
 │    ├── Brace, BraceLabel
 │    ├── NumberLine → UnitInterval
 │    ├── Axes → ThreeDAxes, NumberPlane → ComplexPlane
 │    ├── ParametricCurve → FunctionGraph
 │    ├── ImplicitFunction
 │    ├── BarChart
 │    └── SurroundingRectangle, BackgroundRectangle, Underline
 │
 ├── Surface → Sphere, Cylinder, Torus  (3D parametric surfaces)
 ├── Prism → Cube, Tetrahedron, Octahedron, Icosahedron, Dodecahedron
 ├── DotCloud, PointCloud
 ├── ImageMobject
 └── ValueTracker → ExponentialValueTracker, ComplexValueTracker
```

## Core Mobject methods

### Positioning
```python
mob.move_to(point_or_mob)               # absolute position
mob.shift(direction * amount)            # relative shift
mob.next_to(other, direction, buff=0.25) # relative to another
mob.to_corner(UL, buff=0.5)             # UL, UR, DL, DR
mob.to_edge(UP, buff=0.5)               # UP, DOWN, LEFT, RIGHT
mob.align_to(other, direction)           # align edge
mob.center()                             # center at ORIGIN
```

### Transform
```python
mob.scale(factor, about_point=None)
mob.rotate(angle, axis=OUT, about_point=None)
mob.flip(axis=UP)
mob.stretch(factor, dim)                 # dim: 0=X, 1=Y, 2=Z
mob.apply_matrix(matrix)
```

### Appearance
```python
mob.set_color(color)
mob.set_opacity(opacity)
mob.set_stroke(color=None, width=None, opacity=None)  # VMobject
mob.set_fill(color=None, opacity=None)                  # VMobject
mob.fix_in_frame()                       # HUD overlay in 3D scenes
```

### Querying
```python
mob.get_center()          # center point
mob.get_top() / get_bottom() / get_left() / get_right()
mob.get_start() / get_end()   # for Line-like
mob.get_width() / get_height()
mob.get_all_points()
```

### Hierarchy
```python
mob.add(*submobjects)
mob.remove(*submobjects)
mob.copy()
mob.save_state()
mob.restore()
```

## Geometry constructors

### Lines
```python
Line(start, end, stroke_width=2, color=WHITE, stroke_opacity=1.0)
DashedLine(start, end, dash_length=0.15, stroke_width=2, color=WHITE)
Arrow(start, end, buff=0, stroke_width=6, tip_width_ratio=5)
Vector(direction, stroke_width=6)        # starts at ORIGIN
DoubleArrow(start, end)
Elbow(width=0.2, angle=0)               # right-angle marker
```

### Shapes
```python
Circle(radius=1.0, color=RED)
Dot(point=ORIGIN, radius=0.08, color=WHITE)
Ellipse(width=2, height=1)
Arc(start_angle=0, angle=PI/2, radius=1.0)
Annulus(inner_radius=0.5, outer_radius=1.0)
Sector(outer_radius=1, angle=PI/3, start_angle=0)
AnnularSector(inner_radius=0.5, outer_radius=1, angle=PI/3)
```

### Rectangles
```python
Rectangle(width=4, height=2, fill_color=BLUE, fill_opacity=0.3, stroke_width=2)
Square(side_length=2)
RoundedRectangle(width=4, height=2, corner_radius=0.25)
SurroundingRectangle(mob, buff=0.2, color=YELLOW)
BackgroundRectangle(mob, fill_opacity=0.75, fill_color=BLACK)
```

### Polygons
```python
Polygon(p1, p2, p3, ..., fill_color=BLUE, fill_opacity=0.2, stroke_width=2)
Triangle()
RegularPolygon(n=6)
```

### 3D shapes (NOT VMobjects — use Group, not VGroup)
```python
Sphere(radius=1.0, color=BLUE)
Cylinder(radius=1, height=2, axis=UP)
Torus(r1=2, r2=0.5)
Cube(side_length=2, color=BLUE)
Prism(width=1, height=2, depth=1)
```

### Text & Math
```python
Text("Hello", font_size=36, color=WHITE)
Tex(r"\int_0^1 x^2 \, dx")             # LaTeX math
TexText(r"The area is $\pi r^2$")       # LaTeX with text mode
Code("print('hi')", language="python", font_size=24)
Brace(mob, direction=DOWN)
BraceLabel(mob, text="label", direction=DOWN)
Title("My Title", font_size=48)
BulletedList("Item 1", "Item 2", "Item 3")
```

### Coordinate systems
```python
axes = Axes(
    x_range=[-5, 5, 1],      # [min, max, step]
    y_range=[-3, 3, 1],
    width=10, height=6,
    axis_config={"include_tip": True}
)
axes3d = ThreeDAxes(x_range=[-5,5], y_range=[-5,5], z_range=[-3,3])
plane = NumberPlane(x_range=[-7,7], y_range=[-5,5])

# Plot functions
graph = axes.get_graph(lambda x: x**2, color=BLUE)
label = axes.get_graph_label(graph, "y = x^2")

# Coordinate conversion
point = axes.c2p(2, 4)       # coords to manim point
coords = axes.p2c(point)     # manim point to coords
```

### Functional
```python
ParametricCurve(lambda t: [np.cos(t), np.sin(t), 0], t_range=[0, TAU])
FunctionGraph(lambda x: np.sin(x), x_range=[-PI, PI])
Surface(
    lambda u, v: [u, v, np.sin(u)*np.cos(v)],
    u_range=[-3, 3], v_range=[-3, 3],
    resolution=(30, 30),
    color=BLUE,
)
```

### Images
```python
img = ImageMobject("path/to/image.png")
img.set_width(4)
img.to_corner(UR).fix_in_frame()
```

## Animations

### Creation / removal
```python
ShowCreation(mob, run_time=1)       # draw stroke path
Write(text_mob, run_time=1)         # write text/LaTeX
DrawBorderThenFill(mob)             # outline then fill
FadeIn(mob, run_time=0.5)           # fade in
FadeOut(mob, run_time=0.5)          # fade out
FadeIn(mob, shift=UP)               # fade in with direction
Uncreate(mob)                       # reverse of ShowCreation
GrowFromCenter(mob)
GrowFromPoint(mob, point)
GrowFromEdge(mob, edge)
GrowArrow(arrow)
SpinInFromNothing(mob)
```

### Transform
```python
Transform(source, target, run_time=1.5)         # morph source into target shape
ReplacementTransform(source, target)             # like Transform but replaces in scene
TransformFromCopy(source, target)                # transform a copy, keep original
MoveToTarget(mob)                                # requires mob.generate_target() first
FadeTransform(source, target)                    # fade between
```

### Indication
```python
Indicate(mob, color=YELLOW, scale_factor=1.2)
Flash(point, color=YELLOW, num_lines=12)
FlashAround(mob, color=YELLOW)
FocusOn(point_or_mob, run_time=1)
CircleIndicate(mob)
WiggleOutThenIn(mob, scale_value=1.1)
ShowPassingFlash(mob, time_width=0.3)
```

### Composition
```python
AnimationGroup(anim1, anim2, lag_ratio=0)        # parallel (default)
Succession(anim1, anim2, anim3)                   # sequential
LaggedStart(*anims, lag_ratio=0.15)               # staggered
LaggedStartMap(FadeIn, group, lag_ratio=0.1)      # map animation to group
```

### Rotation
```python
Rotate(mob, angle=PI/2, axis=UP, about_point=ORIGIN)
Rotating(mob, radians=TAU, axis=UP, run_time=3)
```

### Update / continuous
```python
UpdateFromAlphaFunc(mob, lambda mob, alpha: mob.set_opacity(alpha))
MaintainPositionRelativeTo(mob, reference_mob)
```

### Useful patterns
```python
# Play multiple animations at once
self.play(FadeIn(a), ShowCreation(b), Write(c), run_time=1.5)

# Staggered group animation
self.play(LaggedStart(*[FadeIn(m) for m in my_group], lag_ratio=0.1))

# Animate any property
self.play(mob.animate.shift(RIGHT * 2).set_color(RED), run_time=1)

# ValueTracker for parameter animation
t = ValueTracker(0)
circle = always_redraw(lambda: Circle(radius=t.get_value()).move_to(ORIGIN))
self.add(circle)
self.play(t.animate.set_value(2), run_time=3)
```

## Camera (ThreeDScene)

```python
frame = self.camera.frame

# Initial setup
frame.reorient(azimuth_deg, elevation_deg)   # camera angle
frame.set_field_of_view(55 * DEG)
frame.set_height(10)                          # zoom level
frame.move_to([x, y, z])                      # camera position

# Animated camera
self.play(frame.animate.reorient(90, 5), run_time=2)
self.play(frame.animate.set_height(15), run_time=1)     # zoom out
self.play(frame.animate.move_to([2, 3, 0]), run_time=1)

# Light source
self.camera.light_source.move_to([-10, 10, 10])
```

## Constants

### Directions
```
ORIGIN = [0,0,0]  UP = [0,1,0]  DOWN = [0,-1,0]  RIGHT = [1,0,0]  LEFT = [-1,0,0]
OUT = [0,0,1]  IN = [0,0,-1]
UL = UP+LEFT  UR = UP+RIGHT  DL = DOWN+LEFT  DR = DOWN+RIGHT
TOP = FRAME_Y_RADIUS * UP     BOTTOM = FRAME_Y_RADIUS * DOWN
```

### Math
```
PI = 3.14159...   TAU = 2*PI   DEG = TAU/360
```

### Spacing
```
SMALL_BUFF = 0.1   MED_SMALL_BUFF = 0.25   MED_LARGE_BUFF = 0.5   LARGE_BUFF = 1.0
```

## Rate functions (for animation easing)
```python
smooth         # default — ease in/out
linear         # constant speed
rush_into      # fast start, slow end
rush_from      # slow start, fast end
there_and_back # go and return
wiggle         # oscillate
double_smooth  # smoother ease
exponential_decay
```
Usage: `self.play(FadeIn(mob), rate_func=linear, run_time=2)`
