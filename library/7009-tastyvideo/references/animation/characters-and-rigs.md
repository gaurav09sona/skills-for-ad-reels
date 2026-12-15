# Characters and rigs

Pick the route by what the character needs to do and how it must look:

| Route | Picture by | Motion by | Use when |
|---|---|---|---|
| **A. Code-drawn rig** | `lib/outline-rig.js` (or your own skeleton) | code: keyframed poses, IK, walk cycles | simple line / geometric / stick / bean characters, robots, animals as shapes; exact timing to voice |
| **B. Fixed frame library** | existing approved character frames (transparent PNG per pose) | code places them; frame index = `floor(t * 9) % 8` (limited animation) | a character the user already has; consistency matters most |
| **C. AI frames + chroma key** | an image model draws poses on green screen, in the film's look | code: position, scale, facing, frame timing, material | detailed / realistic / anime people, complex faces, painted looks code can't reach |
| **D. Mix** | background one way, character another | one timeline in code | big pieces |

Code draws scenes, props, camera, transitions and simple characters. Detailed people come from frames (B/C) and code
composites and moves them.

## A. Code-drawn characters: one continuous outline

**Lesson learned the hard way:** a character cut into separate pieces (and especially a hand drawing cut into puppet
parts) shows gaps, seams and stray edge fragments at shoulders, elbows, hips and knees the moment it moves; leftover
pixels of one part get baked into the neighbouring part. Build it from a skeleton instead and draw each depth layer
as one silhouette:

1. Skeleton: joints from forward kinematics (`ORIG.skeleton(pose, {x, y, s, face})`) or two-bone IK (`ORIG.ik2`).
2. Each limb is a polyline through its joints. Draw the whole layer twice with `lineJoin = lineCap = 'round'`:
   **outline pass** at (limb width + 2 x line width) in the line colour, then **fill pass** at limb width in the fill
   colour. The union is one continuous outline (an offset path), so joints never break. Fill then stroke, per layer.
3. Depth layers: far limbs -> body + near leg -> near arm (`ORIG.LAYERS`). Inside a layer parts merge with no seam;
   the near arm keeps its own outline over the torso.
4. Blend poses (`ORIG.mix(A, B, ease(k))`) instead of switching them; anticipation -> action -> follow-through.
5. Faces: keep them minimal and readable at final size (`ORIG.face`, blink by time table).

```js
const P = ORIG.mix(ORIG.pose({ armNear: [0.2, 0.3] }), ORIG.pose({ armNear: [2.4, 0.6] }), MO.smooth(MO.seg(lt, 0.4, 1.0)));
ORIG.draw(c, ORIG.skeleton(P, { x: 900, y: 920, s: 1.2, face: 1 }), { fill: '#f5ebe0', line: '#111', lw: 6 });
```

To match a user's drawing: trace its proportions onto the rig (overlay the drawing at 50 % with a 20 px grid, read
key points, set `dims`), keep its attitude (pose, expression), and show stills next to the original before animating.

**Rig rules:**
- Order shoulder rotation as abduction, then flexion; the reverse crosses raised arms into an X.
- Let the shoulder rise and move forward as the arm lifts. Hands must not slip behind the head at the top of a raise:
  check the extreme frames.
- Knees bend backward, elbows forward; clamp IK reach (`a + b - 0.01`) so limbs never snap straight.
- Feet on the ground: compute the hip height from the planted foot, not the other way round.
- **Check extreme poses at zoom** (2x, on a contact sheet: reach, raise, crouch, stride extremes, turn) before
  animating anything. Then step key actions at 0.2 s.
- Motion slow enough to read: a stomp or gesture cycle of ~1-1.5 s, not 0.5 s. When unsure, halve the speed.
- Loops: walk/stomp cycles complete a whole number of cycles in the clip (phase = lt / cycleLength).

**Rig parameters and performance helpers** (route A; the painted-brush rig in
[painted-brush](../styles/painted-brush.md) and `templates/painted-brush/` follows this):
- **Expose the performance as parameters:**
  - `sq`: squash, used for the take;
  - arm angles `[upper, forearm]`;
  - `flip`;
  - `turn`, `tilt`, `slump`;
  - the walk phase.
- **Prop hooks:** `holdR` / `holdL = fn(s, sw, layer, ang)` draws the prop in hand space, behind and in front of
  the hand, so it stays in the palm.
- `mood(t, keys)`: face changes go squint, then take, then the new face (never a snap).
- **Tween params between keys** instead of switching them:
  - Numbers and number arrays lerp; nested pose and expression objects recurse; discrete fields flip at `u = 0.5`.
  - Give each key a `blend` time (about 0.45 s).
  - When every pose is a cached bitmap, quantise the blend to about 10 drawings.
  - Replace modes with continuous params (`holdK` 0..1 for chest↔out, `wingLift` 0..1), so those in-betweens are
    smooth too.
  - An interrupted blend continues from the pose actually drawn ([pen-watercolor-picturebook §6](../styles/pen-watercolor-picturebook.md)).
- `move(style, t)`: a beat-locked move library (bob, bounce, sway, pump) computed from the beat phase.
- **Make a pose sheet** of every pose and expression at final size before animating anything.

## B. Fixed frame library

Load frames as images (`SHOTS.film({ images: [...] })`), anchor at the feet centre, `face = -1` mirrors. Add the
film's material on top (paper edge + drop shadow, a line pass in multiply) so frames don't look pasted on.

## C. AI-generated frames + chroma key

1. **Generate:** use the film's layout frame (or a character sheet) as the reference image. The prompt states the
   look's **construction rules** (flat colour blocks without outlines and a one-step-darker shadow; black marker line
   art with one accent colour...), not just a style name; the pose aligned with the staging ("side view facing right,
   pointing right"); for motion, several poses in one sprite sheet ("8 frames, 4x2, the same character, each standing
   bottom-centre of its cell, same size"); a flat **#00B140** green background (use white only for line art).
   Write fixed traits explicitly (exact colours of clothing, accessories) because models drift. Clothing for minors
   always modest and long. Generate serially.
2. **Verify** the files really came from the model (new files in its output folder; no compositing metadata).
3. **Key:** `tools/key_split.py sheet.png --out frames/walk` splits poses at empty columns and removes green spill;
   `--white` crops line art without keying (composite with multiply). `tools/key_green.py raw/*.png --out sprites/`
   keeps each crop's position in the full frame (`sprites.json`): when the model drew the character in place over
   your layout frame, paste it back at those coordinates for perfect alignment.
4. **Composite** in code: position, scale, facing, frame timing, material. Interaction props (a stone, a ripple, a cup)
   stay code-drawn and align to the hand.

Keep the code rig as the motion reference even for routes B/C (where hands and feet are, anchor points for frames,
blocking previews).
