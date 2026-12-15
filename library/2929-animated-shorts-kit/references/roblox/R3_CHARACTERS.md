# Roblox characters
Code: `code/src/engine/chars/roblox.tsx` · picture of the cast: `library/roblox/characters_lineup.jpg` · list: `library/roblox/CHARACTERS.md`

## The cast (10)
`leo` (little brother, 6-7) · `kid` (the hero, 11-12, purple hoodie) · `maya` · `sam` (#7 jersey, cap) · `nina` (yellow beanie)
· `dad` · `ollie` (grandpa, flat cap) · `mom` (red hair) · `mrsgreen` (old neighbour, glasses) · `icecream` (the faceless ice-cream man).
Expressions: `neutral smile scared angry sad` (all 10) + `laugh grin wow worried trance sleep blank` (`blank` = no face).

## Using one
```tsx
<Roblox c={{who: 'kid', p: [x, 0, z], ry: Math.PI / 2, walk: dist / 0.5, stride: 1, expr: 'scared', talk: mouth, look: 0.3}} />
```
Main props (RobloxP): `walk` (steps = distance / stepLen — must match, or the feet skate), `stride` (0 stand … 1 walk, ≥1.3 run),
`run`, `sleepwalk`, `wave`, `look` (head yaw), `nod`, `tilt`, `sit`, `hands` (IK targets: a point or `'ear'`), `expr`, `talk` (0..1), `blink`.
Helpers: `coverEars(other, me)` (hands on someone else's ears), `robloxPoint(c, 'head' | 'handR' | …)`, `sitHeight(who)`.

## What we measured against 19 reference frames (and fixed)
- Their legs are almost as tall as the body. Ours were short.
- Their arms hug the body. Ours floated next to it.
- They have elbows and knees, hair with volume and shape, clothes of fabric (knit, denim, rib), not flat colour.
- **The Roblox walk:** the leg swings straight from the hip, the knee bends only during the step, the hips never drop.
  Feet are planted (they never slide): `walk = distance / stepLen`.

## Faces (the judge gave our faces 3/10 — here is why and the fix)
- The main face light came from exactly where the camera was → no shadow on the face, nothing to give it shape (flat, "fog on her face").
  Fix: key light **45° to the side of the camera, a little above the face**, plus a **back light** so the head pops off the background.
  These lights follow the subject into every shot (`FaceKey` in `02_roblox_midnight/set.tsx`).
- Nobody's mouth moved: tie every mouth to the voice loudness (`tools/mouth.py` → `mouth.ts`), **each character only on their own words**
  (`talkAt(t, [[start, end], …])` in set.tsx).
- On the important words the face changes (worried, angry, hypnotized `trance` eyes).

## New characters
Copy a spec in `SPECS` (roblox.tsx), change colours, hair, clothes decals and size (`stud`). Keep the proportions above.
Check it in a line-up with the others (same light) before using it in a story.
