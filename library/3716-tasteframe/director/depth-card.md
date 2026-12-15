# Depth card

Use this card when the brief says premium, expensive, luxury, cinematic, depth or 3D (Thai: พรีเมียม, ดูแพง, หรู, มีมิติ, สามมิติ, ความลึก), or when the look family is a 3D one. The guard prints `DEPTH_BRIEF` when it applies.

On a depth brief, a flat list, table or UI card on a plain field is the market look and fails. The data may still be a list or a chart, but it lives on one plane of a depth stack and the camera moves through that stack.

Write the numbers below into `direction.json` under `depth` (shape in `templates/direction.json`). `node scripts/check-depth.mjs --project .` checks the plan; with the page path it also measures the page. Both gate the package and delivery.

Values are starting values from study of many depth films plus our own geometry. Re-check each on a 9:16 proxy.

## 1. Plane stack

| Plane | Holds | z (px) | Parallax vs subject | Blur (px) |
|---|---|---|---|---|
| far | backdrop glow, haze, far grid | -2400 | 0.33x | 5-6 |
| back | floor grid, secondary shapes | -900 | 0.57x | 2 |
| subject | the data object and its numbers | 0 | 1x | 0 |
| float | number cards, tags, tally chip | +300 | 1.33x | 0 |
| near | one accent: bokeh dust, edge of an object | +600 | 2x | 4-8 |

- 3 to 6 planes. Fewer than 3 reads flat; more than 6 is noise.
- Geometry: one wrapper with `perspective: 1200px` at 1080 px width; each plane is `translateZ(z)`. Screen scale = 1200 / (1200 - z). Scale far planes up so they still fill the frame.
- Spacing: adjacent planes at least 150 px apart, whole stack at least 600 px deep. Past about 3000 px the perspective breaks.
- Parallax: farthest plane 0.6x or less, nearest 1.5x or more, never above 4x. Every plane moves at its own rate; one speed for all layers is cardboard.
- Fill behind every moved plane: no bare gap may open at the frame edge.

## 2. Camera: one continuous move per chapter

- A chapter is one continuous space, 3 to 14 s. A 30 s film has 2 to 5 chapters.
- One named move per chapter, on one wrapper, covering the whole chapter: `push-in`, `pull-back`, `orbit`, `truck`, `pedestal`, `crane` or `dolly-arc`. Never the same move on adjacent chapters.
- The move must be visible: scale change of 1.12x or more (push-in 1.2-2.5, pull-back 0.4-0.83), or 6 degrees or more of yaw plus pitch, or 80 px or more of truck. A 2-3 % push is a breathing hold, not a move.
- Roll at most 3.5 degrees, only on big moves.
- Curve: one long `camera` ease for the chapter (soft start, near-constant speed, soft end). Never linear, never stop-start keys.
- The camera rig is never still for more than 2.0 s. A hold breathes (about 2.5 % push) or drifts. The final hold may be still for 2.5 s.
- Dense text stays frontal: while a line must be read, yaw and pitch stay under 12 degrees.

## 3. Focus

- Shallow by default: subject 0 px, back plane about 2 px, far plane 5-6 px, near accent 4-8 px.
- Rack focus: the leaving plane goes 0 to 8 px while the arriving plane goes 8-10 to 0 px, over 12 to 18 frames at 30 fps. At most one rack per chapter.
- Use haze for distance (a far plane lifts toward the background colour, about 15-30 %), not one uniform blur on everything.
- Deep focus is allowed for dense charts: set `dof.mode` to `deep`, write why, and keep the haze.
- Never blur a number or a label.

## 4. Light and shadow

- Key: one direction for the whole film, top-left about 35 degrees. Every plane and object takes its highlight from that side.
- Rim: one thin edge light on the subject from the opposite side, warm or cool, 1-2 px, 40-70 % opacity.
- Falloff: radial, brightest on the subject, frame corners 35-50 % darker. The far plane is the darkest.
- Shadow: contact or ambient shadow only: wide, soft, low opacity (blur 40-80 px at 10-25 %, tight core 6-12 px at 30-40 %), offset away from the key. No hard black drop shadow, no object without a shadow.
- A 3D object picks up the background colour in its fill light.

## 5. Easing and timing

| Name | Curve | Duration | Use |
|---|---|---|---|
| settle | cubic-bezier(.16, 1, .3, 1) | 400-667 ms | default entrance |
| snap | cubic-bezier(.2, 0, 0, 1) | 300-500 ms | hard arrival after a fast move |
| travel | cubic-bezier(.65, 0, .35, 1) | 700-1000 ms | moving between two subjects |
| camera | cubic-bezier(.45, 0, .15, 1) | 900 ms to the chapter length | every camera move |
| whip | 92 % of the distance in 130 ms, then a dead stop | 130 ms | only across a chapter cut |

- No linear easing, no spring, no overshoot on a premium depth film.
- Settle plus hold: an element enters in 0.3-0.6 s, settles, then holds 0.78-2.0 s (median 1.2 s) while the camera keeps travelling. One focal move per beat.
- Stagger: 100 ms per word or row.
- Motion blur on fast moves only (30 px per frame or more, 180 degree shutter).

## 6. Text

- `screen-locked`: text sits in a layer outside the camera wrapper and never scales or tilts. Use it for the headline and the fixed legal line.
- `plane-locked`: text sits on the subject or float plane and travels with it. Use it for numbers and labels that belong to an object.
- Pick one per text element and record the film default in `depth.text`. Text that floats between planes with no anchor reads cheap.
- Text is never on a blurred plane and never under 0 px blur itself.

## 7. Cuts

- Inside a chapter: no hard cut. Move the camera between subjects instead.
- Between chapters: a hard cut at a story turn, placed at peak camera speed, or a whip. The whoosh starts 130-190 ms before the cut.
- Record `depth.cuts` as `chapter-only`.

## 8. Flat recipes on a depth brief

- List, row, table and UI-card recipes are flat. On a depth brief the locked recipe is a depth recipe (`depth-plane-stack`, `desk-orbit`, `carousel-3d`, `cloner-depth-echo`, `cursor-flyover`, `neon-frame-orbit-drop`).
- A flat recipe may still be used for the content of one plane. Then write `depth.flatRecipeWhy` (what the list shows and which plane carries it); the plane stack and camera rules still apply in full.
- Only the user can turn depth off. Record their words in `depth.optOut` (`why`, `userSaid`); the check prints it as a WARN and the package summary shows it.

## 9. Page contract for the probe

- Start from the kit: `engines/parallax-data/` (`kit.js`, `demo.html`, `README.md`). It is plain HTML and CSS: flat premium graphics on this card's 5-plane stack under a CSS perspective camera, with focus blur and haze, named camera moves per chapter, rack focus, key + rim + falloff light, contact shadows, the easings above, impact hits, Thai text in DOM, and the `data-depth-*` marks the probe reads. Build the film on it and write new code only for what it lacks. Depth comes from parallax, blur and light. Do not model 3D objects for a data film: cheap 3D reads as a game, not as premium.
- Exposure: `scripts/check-exposure.mjs <film.mp4>` fails a washed-out or blown frame (mean luma 0.85 or more with no contrast, or 30 % or more of the frame clipped, for 0.4 s or more). `qa-check.sh` runs it on every delivery run.

- The moving wrapper carries `data-depth-camera`.
- Each plane carries `data-depth-plane="<id>"` and `data-z="<px>"`, matching `direction.json`.
- A canvas or WebGL page exposes `window.depthProbe(t)` instead, returning `{ camera: [numbers], planes: [{ id, z, x, y, w, h, on }] }` in screen pixels.
- The probe fails a page with fewer than 3 planes at distinct z, a chapter whose camera transform does not change, a nearest plane that travels under 4 % of the frame width in a chapter, a nearest plane that moves less than 1.5x the farthest, or a rig that is still for more than 2.0 s.
