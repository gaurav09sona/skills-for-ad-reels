---
name: manimlib-animations-animations
description: Reference for manimlib animation primitives, transform families, and timing patterns used with self.play().
metadata:
  short-description: manimlib animation API reference
---

# Animations

All animations are passed to `self.play()`. Multiple animations in the same `self.play()` call run simultaneously.

```python
self.play(anim1, anim2, anim3)            # All at once
self.play(anim1, anim2, run_time=2)       # Override run_time for all
self.play(anim1, rate_func=linear)        # Override rate function for all
```

## Creation Animations

### Write

The go-to animation for text and Tex. Draws the border then fills.

```python
self.play(Write(text))                     # Auto-calculates run_time based on length
self.play(Write(tex, run_time=3))          # Manual run_time
self.play(Write(tex, rate_func=linear))    # Default uses linear
```

`Write` extends `DrawBorderThenFill`:
- First half: draws the outline stroke
- Second half: fills in the fill color
- `run_time` defaults to 1 for < 15 submobjects, 2 otherwise
- `lag_ratio` is auto-calculated: `min(4.0 / (family_size + 1.0), 0.2)`

### ShowCreation

Draws a VMobject from start to end along its path. Great for lines, curves, graphs.

```python
self.play(ShowCreation(line))
self.play(ShowCreation(circle, run_time=2))
self.play(ShowCreation(graph))

# Default lag_ratio=1.0 (each submobject draws one at a time)
```

### Uncreate

Reverse of ShowCreation -- erases from end to start.

```python
self.play(Uncreate(line))   # remover=True by default, removes from scene when done
```

### DrawBorderThenFill

Like Write but more configurable.

```python
self.play(DrawBorderThenFill(shape))
self.play(DrawBorderThenFill(shape, stroke_width=3, stroke_color=YELLOW))
# Default run_time=2, rate_func=double_smooth
```

### AddTextWordByWord

Shows text word by word.

```python
self.play(AddTextWordByWord(text, time_per_word=0.2))
# run_time is auto-calculated: time_per_word * num_words
```

### ShowIncreasingSubsets / ShowSubmobjectsOneByOne

```python
# Progressively show more submobjects
self.play(ShowIncreasingSubsets(VGroup(*dots), run_time=3))

# Show one submobject at a time (each replaces previous)
self.play(ShowSubmobjectsOneByOne(VGroup(*dots), run_time=3))
```

## Fading Animations

### FadeIn

```python
self.play(FadeIn(mob))                        # Simple fade in
self.play(FadeIn(mob, shift=UP))              # Fade in while sliding up
self.play(FadeIn(mob, shift=LEFT * 2))        # Fade in from right
self.play(FadeIn(mob, scale=0.5))             # Fade in while growing (starts at 0.5x)
self.play(FadeIn(mob, shift=DOWN, scale=2))   # Combine shift and scale
```

### FadeOut

```python
self.play(FadeOut(mob))                        # Simple fade out (remover=True)
self.play(FadeOut(mob, shift=DOWN))            # Fade out sliding down
self.play(FadeOut(mob, scale=0.5))             # Fade out while shrinking
```

### FadeInFromPoint / FadeOutToPoint

```python
self.play(FadeInFromPoint(mob, point=ORIGIN))  # Grows from a specific point
self.play(FadeOutToPoint(mob, point=UP * 3))   # Shrinks to a specific point
```

### FadeTransform

Cross-fades between two different mobjects by matching their shapes/positions.

```python
self.play(FadeTransform(old_mob, new_mob))
# old_mob fades out while morphing toward new_mob's shape
# new_mob fades in while morphing from old_mob's shape
```

### FadeTransformPieces

Like FadeTransform but aligns submobject families first.

```python
self.play(FadeTransformPieces(old_group, new_group))
```

### VFadeIn / VFadeOut / VFadeInThenOut

VMobject-specific fading that only adjusts stroke/fill opacity (no position change).

```python
self.play(VFadeIn(vmob))
self.play(VFadeOut(vmob))
self.play(VFadeInThenOut(vmob))  # Appears then disappears (rate_func=there_and_back)
```

## Transform Animations

### Transform

Morphs one mobject into the shape/style of another. The original mobject persists (its data changes).

```python
self.play(Transform(mob_a, mob_b))
# After: mob_a looks like mob_b, mob_a is still the scene's mobject
# mob_b is NOT added to the scene
```

### ReplacementTransform

Like Transform, but replaces the original with the target in the scene.

```python
self.play(ReplacementTransform(mob_a, mob_b))
# After: mob_a is removed, mob_b is in the scene
```

### TransformFromCopy

Creates a copy of the source and transforms it into the target. Source stays unchanged.

```python
self.play(TransformFromCopy(mob_a, mob_b))
# After: mob_a unchanged, mob_b is added to scene
```

### MoveToTarget

Animates a mobject to its `.target` attribute.

```python
circle.generate_target()
circle.target.shift(RIGHT * 2)
circle.target.set_color(RED)
self.play(MoveToTarget(circle))
```

Note: `mob.animate.method()` internally uses this mechanism.

### ApplyMethod (legacy)

```python
# Old way -- prefer .animate syntax instead
self.play(ApplyMethod(circle.shift, RIGHT * 2))
```

### ApplyFunction

Apply an arbitrary function to a mobject.

```python
self.play(ApplyFunction(lambda m: m.scale(2).set_color(RED), circle))
```

### ApplyMatrix

Apply a linear transformation matrix.

```python
self.play(ApplyMatrix([[2, 1], [0, 1]], mob))     # 2x2 matrix (extended to 3x3)
self.play(ApplyMatrix(np.eye(3), mob))             # 3x3 identity
```

### ApplyComplexFunction

Apply a complex function to all points (treating xy-plane as complex plane).

```python
self.play(ApplyComplexFunction(lambda z: z**2, plane))
```

### Restore

Animate a mobject back to its saved state.

```python
circle.save_state()                 # Save current state
self.play(circle.animate.shift(RIGHT * 3).set_color(RED))
self.play(Restore(circle))          # Animate back to saved state
```

### CyclicReplace / Swap

```python
self.play(CyclicReplace(a, b, c))  # a->b's pos, b->c's pos, c->a's pos
self.play(Swap(a, b))              # Swap positions (alias for CyclicReplace)
```

### Other transforms

```python
ScaleInPlace(mob, 2)               # Scale by 2 about center
ShrinkToCenter(mob)                # Scale to 0
FadeToColor(mob, RED)              # Animate color change
```

## Matching Transforms

### TransformMatchingStrings (for Tex/Text morphing)

The most powerful tool for animating equation changes. Automatically matches identical substrings.

```python
eq1 = Tex("x^2 + y^2 = 1")
eq2 = Tex("x^2 + y^2 = r^2")

self.play(Write(eq1))
self.wait()
self.play(TransformMatchingStrings(eq1, eq2))
# Matching parts ("x^2 + y^2 = ") transform in place
# Non-matching parts ("1" -> "r^2") fade out/in
```

#### matched_keys

Force specific substrings to match even if they differ:

```python
self.play(TransformMatchingStrings(
    eq1, eq2,
    matched_keys=["x^2", "y^2", "="],  # These substrings match between eq1 and eq2
))
```

#### key_map

Map a substring in source to a different substring in target:

```python
eq1 = Tex("a^2 + b^2 = c^2")
eq2 = Tex("x^2 + y^2 = z^2")
self.play(TransformMatchingStrings(
    eq1, eq2,
    key_map={"a": "x", "b": "y", "c": "z"},
))
```

#### matched_pairs

Directly specify pairs of submobjects to match:

```python
self.play(TransformMatchingStrings(
    eq1, eq2,
    matched_pairs=[(eq1[0:3], eq2[0:3])],  # Match first 3 chars
))
```

### TransformMatchingShapes / TransformMatchingParts

Matches based on geometric shape similarity (not string content). Works on any mobjects.

```python
self.play(TransformMatchingShapes(group1, group2))
```

### TransformMatchingTex

Alias for `TransformMatchingStrings`.

## Indication Animations

### Indicate

Temporarily scales up and changes color, then reverts.

```python
self.play(Indicate(mob))
self.play(Indicate(mob, scale_factor=1.5, color=RED))
# Default: scale_factor=1.2, color=YELLOW, rate_func=there_and_back
```

### Flash

Creates radiating flash lines at a point.

```python
self.play(Flash(point))
self.play(Flash(mob))          # Flashes at mob's center
self.play(Flash(
    point,
    color=RED,
    line_length=0.3,
    num_lines=16,
    flash_radius=0.5,
))
```

### CircleIndicate

Draws a circle around a mobject that appears and disappears.

```python
self.play(CircleIndicate(mob, color=YELLOW))
```

### FlashAround

A stroke flash that traces around the boundary of a mobject.

```python
self.play(FlashAround(mob))
self.play(FlashAround(mob, color=RED, stroke_width=6, time_width=1.0))
```

### FlashUnder

Like FlashAround but only underlines.

```python
self.play(FlashUnder(mob))
```

### ShowPassingFlash

A partial stroke that travels along a path.

```python
self.play(ShowPassingFlash(path.copy(), time_width=0.3, run_time=2))
```

### VShowPassingFlash

Gaussian-width version of ShowPassingFlash (smoother).

```python
self.play(VShowPassingFlash(path.copy(), time_width=0.3, run_time=2))
```

### ApplyWave

Sends a wave distortion through a mobject.

```python
self.play(ApplyWave(mob))
self.play(ApplyWave(mob, direction=UP, amplitude=0.3))
```

### WiggleOutThenIn

```python
self.play(WiggleOutThenIn(mob, scale_value=1.1, rotation_angle=0.02 * TAU))
```

### ShowCreationThenDestruction

```python
self.play(ShowCreationThenDestruction(path.copy(), run_time=2))
```

### ShowCreationThenFadeOut

```python
self.play(ShowCreationThenFadeOut(circle.copy()))
```

### FlashyFadeIn

Combines a fade-in with a passing flash outline.

```python
self.play(FlashyFadeIn(vmob, stroke_width=2))
```

## Composition Animations

### AnimationGroup

Play multiple animations simultaneously with explicit control.

```python
self.play(AnimationGroup(
    FadeIn(a),
    FadeIn(b),
    FadeIn(c),
    lag_ratio=0,     # 0 = all simultaneous (default)
))
```

### Succession

Play animations one after another within a single `self.play()`.

```python
self.play(Succession(
    FadeIn(a),
    FadeIn(b),
    FadeIn(c),
))
# a fades in, then b, then c
```

### LaggedStart

Stagger the start times of animations.

```python
self.play(LaggedStart(
    FadeIn(a), FadeIn(b), FadeIn(c),
    lag_ratio=0.2,    # Each starts 20% into the previous
))
```

### LaggedStartMap

Apply the same animation function to each submobject of a group, with lagged starts.

```python
self.play(LaggedStartMap(FadeIn, group, lag_ratio=0.1))
self.play(LaggedStartMap(Write, equations, lag_ratio=0.3, run_time=4))
self.play(LaggedStartMap(GrowFromCenter, dots, lag_ratio=0.05))

# With additional kwargs passed to each animation
self.play(LaggedStartMap(FadeIn, group, shift=UP, lag_ratio=0.1))
```

## Movement Animations

### MoveAlongPath

```python
self.play(MoveAlongPath(dot, circle_path, run_time=3))
```

### Homotopy

Apply a continuous deformation `(x, y, z, t) -> (x', y', z')`.

```python
self.play(Homotopy(
    lambda x, y, z, t: (x + t, y + t * np.sin(x), z),
    mob,
    run_time=3,
))
```

### ComplexHomotopy

```python
self.play(ComplexHomotopy(
    lambda z, t: z * np.exp(1j * t * PI),
    plane,
    run_time=3,
))
```

### PhaseFlow

Apply a vector field flow to a mobject.

```python
self.play(PhaseFlow(
    lambda p: np.array([-p[1], p[0], 0]),
    mob,
    run_time=3,
))
```

## Rotation Animations

### Rotate

```python
self.play(Rotate(mob, angle=PI))              # 180 degrees (default)
self.play(Rotate(mob, angle=TAU, axis=UP))    # Full rotation around Y
self.play(Rotate(mob, angle=90 * DEG))
# Default: rate_func=smooth, run_time=1
```

### Rotating

Like Rotate but defaults to a full turn with `linear` rate function and longer run_time.

```python
self.play(Rotating(mob, angle=TAU, run_time=5, rate_func=linear))
```

## Number Animations

### ChangeDecimalToValue

Animate a DecimalNumber from its current value to a target.

```python
num = DecimalNumber(0)
self.play(ChangeDecimalToValue(num, 100), run_time=3)
```

### CountInFrom

Animate counting from a source number to the current value.

```python
num = DecimalNumber(42)
self.play(CountInFrom(num, 0))  # Counts from 0 up to 42
```

### ChangingDecimal

Most flexible -- provide a function from alpha to value.

```python
self.play(ChangingDecimal(
    num,
    lambda alpha: alpha * 100,  # Goes from 0 to 100
    run_time=3,
))
```

## Growing Animations

### GrowFromCenter

```python
self.play(GrowFromCenter(mob))
```

### GrowFromPoint

```python
self.play(GrowFromPoint(mob, point=ORIGIN))
self.play(GrowFromPoint(mob, point=LEFT * 3, point_color=RED))
```

### GrowFromEdge

```python
self.play(GrowFromEdge(mob, edge=DOWN))
```

### GrowArrow

Grows an arrow from its start point.

```python
self.play(GrowArrow(arrow))
```

## Update Animations

### UpdateFromFunc

Apply a function to a mobject each frame during the animation.

```python
self.play(UpdateFromFunc(
    label,
    lambda m: m.next_to(dot, UP),
), run_time=3)
```

### UpdateFromAlphaFunc

Like UpdateFromFunc but the function also receives the animation alpha.

```python
self.play(UpdateFromAlphaFunc(
    mob,
    lambda m, alpha: m.set_opacity(alpha),
), run_time=2)
```

### MaintainPositionRelativeTo

Keep a mobject at a fixed offset from another mobject during animation.

```python
self.play(
    dot.animate.shift(RIGHT * 3),
    MaintainPositionRelativeTo(label, dot),
    run_time=2,
)
```

## Animation Parameters

All animations accept these keyword arguments:

```python
Animation(
    mobject,
    run_time=1.0,           # Duration in seconds
    rate_func=smooth,        # Easing function
    lag_ratio=0,             # Stagger submobjects (0=simultaneous, 1=sequential)
    remover=False,           # Remove mobject from scene after animation?
    suspend_mobject_updating=False,  # Pause mobject updaters during animation?
)
```

These can also be passed to `self.play()` to override for all animations in that call:

```python
self.play(FadeIn(a), FadeIn(b), run_time=2, rate_func=linear)
```

## time_span

Specify when during the total run_time an animation should be active:

```python
self.play(
    FadeIn(a, time_span=(0, 1)),     # Fade in during t=0 to t=1
    FadeIn(b, time_span=(1, 2)),     # Fade in during t=1 to t=2
    FadeIn(c, time_span=(0.5, 1.5)), # Fade in during t=0.5 to t=1.5
    run_time=2,
)
```

This is an alternative to `LaggedStart` / `Succession` for fine-grained timing control.
