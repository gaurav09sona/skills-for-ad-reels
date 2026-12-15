# Motion tokens and score

Use when: step 4 of `/create` (choreography) and whenever `tools/curve-audit.mjs` runs.

A piece has a small token set, not ad hoc numbers. Variety comes from choosing among tokens and from deliberate set pieces. Starting values below are [I] unless tagged; most numbers come from UI guidance and are **unverified for film-style video**. Replace them by measuring real references (technique only, never identity).

## `style.json`
```
{ "fps": 30, "tokens": [
  { "id": "out",   "kind": "ease",   "curve": "bezier(0.23,1,0.32,1)" },
  { "id": "inout", "kind": "ease",   "curve": "bezier(0.77,0,0.175,1)" },
  { "id": "scrub", "kind": "ease",   "curve": "linear" },
  { "id": "settle","kind": "spring", "damping": 200, "stiffness": 100, "settleFrames": 42, "character": "settle" },
  { "id": "snap",  "kind": "spring", "damping": 20,  "stiffness": 200, "settleFrames": 18, "character": "snap" }
] }
```
The palette block (`"palette"`) is described in [color](color.md). Add `"role": "constant"` use only for constant-rate motion (a scrub, a marquee). Record `settleFrames` from the route's spring measure (Remotion: `measureSpring`).

## `score.json`
```
{ "elements": [
  { "id": "headline", "scene": "s1", "role": "headline", "token": "out", "startFrame": 12 }
] }
```
Every animated element: scene, role, token and start frame. Declare holds in the storyboard.

## Starting values
- **Easing:** ease-out curves for things arriving, ease-in-out for things moving across the frame, short ease-in for things leaving. Linear only for constant-rate motion. [B: curves from a UI standards file]
- **Asymmetry:** most of a move happens early; the last third is a slow settle. Exits are slightly shorter than entrances. [B] **Measured** (single moves in 13 studied films): an arrival covered 90 percent of its travel in its first 5 of 16 frames, then settled slowly; a move that ends in a cut or fills the frame speeds up, peaks at about three quarters of its length, and the cut comes on its fastest frame.
- **Springs by character:** settle damping about 200 (no bounce) [B community preset]; snap damping 20, stiffness 200 [B]; playful damping 8 [B]. Remotion's default (damping 10) bounces [D]; never ship it unreviewed. Above damping of about 2*sqrt(stiffness*mass) a spring does not overshoot [I from another library; check `measureSpring`].
- **Duration tiers at 30 fps** [I]: quick 8 to 12 frames, standard 15 to 24, slow 30 to 48. **Joins are measured:** median 12 frames, middle half 7 to 19, with half the visible change done by 40 percent of the join (`tools/join-profile.mjs`). Title moves are not measured yet.
- **Overlap and stagger:** start the next element before the last settles, about 30 to 50 percent overlap [B generated guidance; still unverified]. Stagger repeated items 2 to 5 frames (0.05 to 0.15 s) [B]. Vary at least one of duration, easing or delay within a scene [B].
- **Motion blur:** 180 degree shutter is the film norm; narrower reads staccato, wider adds speed [B]. Fast moves get blur. It multiplies render time; budget it.
- **Depth:** foreground, midground, background at different speeds; blur on the back layer; one slow motivated camera move per shot, not a push-in on all. [V]
- **Grain:** light grain before the 8-bit encode also dithers dark gradients and hides banding. [B]
- **Frame rate:** 30 fps default; 24 for a cinematic feel [B]. Pick once; derive all frames from it.

## Holds and dead air
A hold is a declared event with a duration and a reason. Motion energy near zero without a declared hold is a failure (`tools/motion-energy.mjs`). A held frame drifts by default and a declared hold may be still ([motion physics](motion-physics.md)). `tools/motion-pulses.mjs` tells frozen frames from slow drift: in product films and reels 4 to 13 percent of frames were frozen.

## Checks
`tools/curve-audit.mjs` (linear on non-constant roles, default spring, unmeasured springs, one token on most elements, scenes that start together). A passing audit proves the tokens are used, not that the motion is good: open the contact sheet.
