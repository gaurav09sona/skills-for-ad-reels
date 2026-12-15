# Characters and motion

Applies to every style. When the style file says otherwise (pixel walks in two frames, claymation jitters,
comics snap between poses), the style wins.

## The shot

- One focus per shot and one main action, simple and readable: the hand turns the lock, the curtain closes,
  the flashlight beam sweeps the street, the bottle goes into the backpack.
- In Shorts, shots of 3 to 5 s, each with a different framing. Lots of close-ups of objects and details; in
  wide shots, the character small in the middle of the set, with empty space around.
- The action takes 0.4 s to 1.5 s and starts between 0.2 s and 0.8 s; after that, only ambient motion.
- Static camera, unless the style file allows moving it (for example lowpoly, animacao3d, maquete, retro3d,
  anime90, aquarela, neon, termica): then the "camera" is a slow `scale` or `x` on a group wrapping the whole
  scene. When in doubt, the style file wins.

## Ambient motion (so the scene isn't dead)

- Breathing: `scaleY` 1 → 1.015 → 1 on the body, `origin` at the feet, ~3 s cycle with `repeatUntil`.
- Blink: `scaleY` 1 → 0.1 → 1 on the eyes in 0.15 s, `origin` at the center of the eyes.
- Flickering light: `opacity` 0.85 ↔ 1.
- Dust, rain, snow: a group with the particles moving down in `y`, `easing` linear, `repeatUntil` until the end.

## Full-body (articulated) character

Draw it standing with the feet at (0, 0) and build the parts as groups, each rotating at its joint:

```svg
<g transform='translate(300 1400) scale(1.1)'>     ← where it stands in the scene (fixed group, not animated)
  <g id='bia_walk'>                                 ← crosses the scene (x)
    <g id='bia_body'>                               ← bobs up and down on each step (y), crouches
      <g id='leg_back'>…thigh, shin, foot; hip at (0,-230)…</g>
      <g id='arm_back'>…shoulder at (0,-410)…</g>
      …torso, neck…
      <g id='head'>…head, hair, eye in profile…</g>
      <g id='leg_front'>…</g>
      <g id='arm_front'>…</g>
    </g>
  </g>
</g>
```

- The parts' `origin` is in the coordinates inside the fixed group (the hip at `[0, -230]`, the shoulder at `[0, -410]`).
- Walk in profile (eye and nose toward where it's going). To turn around, `scale(-1 1)` on the fixed group.
- Step (cycle of ~0.8 s, `repeatUntil` = when it stops): `leg_front` rotate 0 → 26 → 0 → −26 → 0 at the hip,
  `leg_back` the opposite; arms swing ±18 at the shoulder, opposite to the leg on the same side; `bia_body`
  y 0 → −10 → 0 twice per cycle; `bia_walk` goes from the start x to the end x with `linear`, in the same time.
- The cycle starts and ends on the rest pose (legs together, rotate 0): when `repeatUntil` ends, the piece
  returns to the first keyframe and the character stops standing, not mid-step.
- One track per group. To walk and then raise the arm, put the action on an inner group (`arm_front_action`).
- Actions: raise the arm (rotate −150 at the shoulder), crouch (`body` y +200), turn the head (rotate ±10 at
  the neck), stagger (rotate ±4 on the body with origin at the feet).
- Character behind furniture: put the fixed group inside `<g clip-path='url(#above_floor)'>`.

## Jump (arc)

A track has a single `easing` for x and y, so the arc comes from two nested groups:

```svg
<g id='cat_x'>          ← x from takeoff to landing, easing linear
  <g id='cat_y'>        ← y: the arc, with keyframes sampled from the parabola
    <g id='cat_body'>   ← squash and stretch (scaleY), origin at the feet
```

- `cat_x`: `{t:0.9,x:0}` → `{t:1.5,x:420}`, `linear`.
- `cat_y`: since there is one easing, build the arc with 5 to 9 keyframes sampled from the parabola
  (`y = −h·4p(1−p)`, p from 0 to 1), `easing` linear. E.g. h = 300 → y 0, −131, −225, −281, −300, −281, −225, −131, 0.
- `cat_body`: before, crouch (scaleY 0.85, scaleX 1.08, 0.3 s); in the air, stretch (scaleY 1.1); on landing,
  squash (scaleY 0.85) and settle (1).
- The shadow on the ground shrinks and fades while it rises.

## Quadruped (cat, dog, horse)

- Fixed group with the feet at (0, 0), in profile. Inside: `body` (a horizontal ellipse or rounded rectangle),
  `head` in front, `tail` behind, and four leg groups (`leg_front_a`, `leg_front_b`, `leg_back_a`,
  `leg_back_b`), each rotating at the shoulder or hip.
- Walk: diagonal legs move together (front-left with back-right), ±20° in a ~0.6 s cycle.
- Tail as ambient motion: rotate ±8 to ±15 at the base, 1 to 1.5 s cycle, `repeatUntil` until the end.

## Looking at something

- Rotate the head toward the target (rotate −10 to −20 to look up, at the neck) and move the pupils a few
  pixels the same way (a `pupils` group with x and y).
- To look the other way, mirror the fixed group with `scale(-1 1)` (on an outer group, not the animated one).

## Continuity

Save each character's measurements and colors in the first scene (head, eyes, hair, clothes) and reuse them
exactly in the others. A `<symbol id='bia'>` in `<defs>` + `<use href='#bia'/>` helps when the character
doesn't move by parts.

## Animation principles that work well in SVG

- Anticipation: a small pull-back before the action (rotate −5 before rotating +30).
- Squash and stretch: `scaleY` 0.9 → 1.08 → 1 when jumping or stopping, `origin` at the feet.
- Settle: overshoot a little and come back (scale 0 → 1.12 → 1).
- Stop-motion: keyframes every 0.1 to 0.12 s with `easing` linear and small steps.
- Frame swap (pixel, limited anime): two groups alternating `opacity` 0/1 with hard steps
  (`{t:0,opacity:1},{t:0.14,opacity:1},{t:0.15,opacity:0},{t:0.29,opacity:0},{t:0.3,opacity:1}`, linear, `repeatUntil`).
