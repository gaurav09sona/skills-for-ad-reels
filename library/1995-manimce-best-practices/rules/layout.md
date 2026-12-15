---
name: layout
description: Positioning, grouping, arrangement — how to place mobjects so compositions don't collapse.
metadata:
  tags: position, next_to, align_to, VGroup, arrange, layout
---

# Layout: Positioning and Grouping

## Coordinate system (brief)

Origin `(0,0,0)` is screen center. Directions are unit vectors: `UP`, `DOWN`, `LEFT`, `RIGHT`, `IN`, `OUT`. Diagonals: `UL = UP + LEFT`, etc.

Screen size in world units: ~`14.2` wide × `8` tall (default config). Don't hard-code pixel coordinates; always use directions scaled by numbers.

## Absolute vs relative positioning

```python
mob.move_to(ORIGIN)          # absolute
mob.move_to(UP * 2 + LEFT)   # absolute, vector arithmetic

mob.shift(RIGHT * 3)         # relative to current

mob.next_to(other, RIGHT, buff=0.3)   # relative to another mobject
mob.align_to(other, LEFT)             # align specified edge
```

Rules of thumb:
- Use `next_to` for relationships that should survive refactors. "The label is to the right of the shape" is robust; "the label is at `(2.3, 0)`" is brittle.
- Use `shift` for nudges during authoring.
- Use `move_to` only for absolute anchors (origin, edges).

## Screen edges and corners

```python
mob.to_edge(UP)          # top edge, default MED_LARGE_BUFF from edge
mob.to_edge(DOWN, buff=0.5)
mob.to_corner(UL)        # upper-left
```

Useful for titles (`to_edge(UP)`), footnotes (`to_edge(DOWN)`), and HUD labels.

## VGroup vs Group

- `VGroup` — for vector mobjects (shapes, text, equations). Supports color/stroke operations on all children.
- `Group` — generic container for any mobjects (including images, 3D primitives). Fewer group-wide operations.

Default to `VGroup` unless you're mixing image or 3D mobjects.

```python
group = VGroup(circle, square, triangle)
group.set_color(BLUE)   # applies to all
group.scale(0.5)        # affects all
```

## `arrange` — the workhorse

```python
VGroup(a, b, c).arrange(RIGHT, buff=0.5)        # horizontal row
VGroup(a, b, c).arrange(DOWN, buff=0.3, aligned_edge=LEFT)  # vertical, left-aligned

# Grid
VGroup(*items).arrange_in_grid(rows=3, cols=4, buff=0.2)
```

`aligned_edge` matters when children have different sizes. Without it, items center along the arrangement axis, which looks floaty when they're uneven.

## Positioning relative to a group

Once arranged, position the group — not individual members:

```python
items = VGroup(a, b, c).arrange(RIGHT, buff=0.3)
items.move_to(ORIGIN)          # group centered
items.to_edge(UP)              # group to top
items.next_to(title, DOWN)     # group below title
```

## Accessing a mobject's extent

```python
mob.get_center()
mob.get_left()    # center of left edge
mob.get_top()
mob.get_corner(UL)
mob.width, mob.height    # current dimensions
```

Don't read these during an animation frame — they reflect the current frame only.

## Buffers you'll use

- `SMALL_BUFF = 0.1`
- `MED_SMALL_BUFF = 0.25`
- `MED_LARGE_BUFF = 0.5`
- `LARGE_BUFF = 1.0`

Use named constants for consistency across a scene.

## Positioning gotchas

1. **Don't position before adding.** `mob.to_edge(UP); self.add(mob)` is fine. `self.add(mob); mob.to_edge(UP)` — also fine, but animations in between may be based on the old position.
2. **`next_to` uses current bounding box.** If the reference mobject later grows (e.g., `Write` animation expanding text), your `next_to`'d child stays where it was. Use an updater if you need it to track.
3. **`arrange` is destructive.** It moves children. Don't call it repeatedly in a loop expecting additive layout.
4. **`VGroup.scale(x)` scales positions too**, not just sizes. To resize without moving, scale the children individually.
