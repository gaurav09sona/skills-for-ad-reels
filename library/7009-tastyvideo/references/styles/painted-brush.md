# Painted brush style (optional)

An optional render style: hand-painted watercolour and ink, like a picture book, with boiling lines, chunky
cartoon characters and bouncy, beat-locked animation. It is drawn with **p5.js v2 (WEBGL) + p5.brush v2** instead of
the 2D canvas `lib/` engine of [code-animation-engine](../animation/code-animation-engine.md). Everything else in tastyvideo still applies (treatment,
stills gate, sound, beat grid, QA). Pick it when the film wants warmth and charm over crisp vector graphics.

Starter:
- Self-contained starter: [../../templates/painted-brush/](../../templates/painted-brush/) (core + rig + anim helpers + demo
  scene + `studio.html` + `render.mjs`).

## Examples

Stills from a short film made in this style, using the approach in this guide and `templates/painted-brush/`.

![Summer path](examples/painted-brush-01.jpg)
*Summer path: warm sky wash, daisies, ink outlines with a soft line boil.*

![Snowy night](examples/painted-brush-02.jpg)
*Snowy night: cool blue palette with one warm lit doorway as the focal point.*

![Warm interior](examples/painted-brush-03.jpg)
*Warm interior: firelight oranges, round props, two characters in a beat-locked pose.*

![Contact sheet](examples/painted-brush-contact.jpg)
*Contact sheet: eight stills across seasons, showing how the palette shifts while the line stays the same.*

## 1. Stack and cost

- `p5` + `p5.brush` + `puppeteer-core` from npm. The page draws on a hidden WEBGL canvas, then composites onto a 2D
  `#out` canvas. `window.snapshot(t)` returns a data URL; `render.mjs` drives the installed Chrome headless.
- **GPU strongly recommended.** Measured on an RTX 3080 with the Chrome flags
  `--use-angle=d3d11 --ignore-gpu-blocklist --enable-gpu-rasterization`:
  - About **2.5-4.5 s per 1080p frame** for a full scene. An 8 s hook took about 4 s/frame: 192 frames in about 13 min.
  - The starter demo runs at 0.7-2 s/frame.
  - On a CPU-only machine it is far slower: stills only.
- One GPU does not parallelise: 6 workers gave no speedup; use 1-2. Budget the render before you promise a length
  (60 s x 24 fps x 4 s is about 1.6 h).
- Cost = the number of watercolour `fill` shapes and brush strokes. Hundreds per frame are fine; thousands are not.
  Prefer fewer, bigger shapes.
- Check `window.gpuName()` in the log. If it says SwiftShader, you are on the CPU and the flags or driver are wrong.

## 2. Palette

- A small **named** palette (8-12 colours in one `PAL` object). Never pure black or white:
  - Ink is a dark plum, e.g. `#2A2431`.
  - "White" is cream, e.g. `#FCF3E1`.
  - The paper is warm, e.g. `#F2EADB`.
- **A palette arc per section** (for example night indigo and lamp ochre, then rose and ochre, then alarm red).
  The colour change tells the story's turns. Write it into the treatment.
- Contrast between the character and the background must be clear at thumbnail size.

## 3. How to paint (`daub(pts, opts)`)

- **Anything that must read** (characters, props, words-as-objects) gets a **flat wash plus an ink outline drawn
  last**. Ink weight is about 0.8-1.6, scaled with size.
- **Backgrounds, light and glows** use soft watercolour `fill`, usually without an outline. Glows are low-opacity fills.
- Texture comes from the fills and the occasional hatch, not from noise.
- **Character shading:**
  1. A flat wash.
  2. A textured shade fill inside it.
  3. A **lighter pool near the top**.
  4. A **darker band at the bottom** (a hem or a shadow side).
  5. The ink outline last.

  See `shape()` in `rig.js`.
- **Paper, grain and vignette are seeded and built once.** Grain and the vignette multiply over the whole frame,
  and **text is composited under the grain** so the letters sit in the paper. Queue captions with `caption()` / `popWord()`,
  then call `stampText()` after the layers they belong on; later layers, such as wipes, cover them.

## 4. Line boil

- Seeded jitter re-seeded **12 times a second**: `randomSeed(1000 + floor(t * BOIL_FPS))`. Shapes take a wobble
  amount `j`; outlines wobble, positions don't drift.
- **Our finding:** boil on big flat areas (walls, floors, skies) reads as busy shimmer. Keep `j` at 0-3 on big
  shapes and use real boil on characters, props and ink lines.
- **No boil at all** for logos, title cards meant to be still, and anything that must look printed (`BOIL_FPS = 0`).

## 5. Typography

- **Permanent Marker** (OFL) for big words: sound words, the one key number, a title. **A clean font** (Nunito,
  Shantell Sans, Inter) for captions and subtitles.
- **Text-light:** big sound words, no small labels on objects. If a label is needed for the gag to read, the gag is
  too complicated.
- Never paint letters with the jittery brush; draw them with real fonts on the 2D layer.

## 6. Character design

- **A chunky, rounded shape language:**
  - The head is about **40%+ of body height**.
  - The body is a soft trapezoid.
  - Legs are stubby, shoes chunky.
  - The whole silhouette reads at thumbnail size.
- **Mitten hands with prop hooks:** `holdR` / `holdL = fn(s, sw, layer, ang)` is called in hand space with
  `layer = 'back'` (behind the mitten) and `'front'`. The prop sits in the palm and the fingers wrap over it.
- **A face built from parts:**
  - Eyes: `open`, `half`, `wide`, `happy`, `tired`, `wink`, `closed`.
  - Brows: `flat`, `up`, `worried`, `confident`.
  - Mouth: `smile`, `grin`, `O`, `flat`, `wobble`.
  - Plus blush, bags, sweat and sparkle emotes.

  Expressions are combinations, not drawings.
- **Lesson:** tube-limbed, realistic-proportioned people look stiff and uncanny in this style (our early pose
  sheets). Go chunky and cartoon: big head, short limbs, simple shapes.
- **Rig parameters:**
  - `sq` (squash: the take);
  - arm angles `armR: [upper, forearm]` in screen radians;
  - `flip`, `turn`, `tilt`, `slump`, `proud`, `breath`;
  - the walk phase.

  Make a **pose sheet** of every pose at final size before animating.

## 7. Performance

- **Expressions morph, never snap.** A face change goes **squint** (1-2 frames of `half` eyes), then a **take** (a
  squash that settles), then a **new face**, often with an emote (sparkle, sweat, bulb). See `faceTrack(t, keys)` in
  `templates/painted-brush/anim.js`.
- **Beat-hit kit:**
  - `beatPulse(t)`: 1 on each beat, decaying.
  - take/squash `sq`.
  - `shake(t, amt)`: deterministic, changes 24 times a second.
  - A **partial** `flash`.
  - `iris(cx, cy, r)`.
  - A **pop-word** scaled in with `overshoot` (back-out).
- **A hero beat stacks three or more effects** on the same beat (take + shake + flash + pop-word), with a **fast
  camera push in the half beat just before** it, then a settle.
- **Snapped motion, not loops.** Anything carrying a sound: start on the beat, move fast with an ease-out inside about
  **a quarter beat**, then hold (`snap(t, beatTime(n))`). Sine loops are only for ambient life (breathing, a sway).
- **A groove library locked to the beat:** `groove(style, t)` returns rig params (bob, bounce, sway, pump...)
  from the beat phase. Characters dance on the music because the motion is computed from `beatPos(t)`, not from a
  timer.

## 8. Directing in this style

One focal action and a big silhouette per shot. Shots are 1.4-4 s. Every shot has a camera move. Section
breaks get a covering brush wipe (fully covered by the boundary, revealing after it). Each narration line
gets its own concrete, often literal, visual gag. A recurring set escalates. Open and close on the same image.
These rules also live in [directing](../directing/directing.md) and [story-and-treatment](../story/story-and-treatment.md).

## 9. Pitfalls we hit

| Symptom | Cause | Fix |
|---|---|---|
| A curved stroke (enso, bent blade) floods its inside with pale wash | p5.brush watercolour `fill` treats a concave polygon loosely | build the stroke as a **solid body** (flat `wash` laid as short, nearly convex quads along the path) **plus hairs** (bristle `spline`s following the path; hairs that run out = dry-brush streaks) |
| A prop visibly pops or changes between frames | the prop was swapped (different drawing) instead of animated, or swapped mid-move | keep one prop drawing per object; morph or hide it on a hold, behind a take or a cut |
| A flash washes out the whole picture | full-frame cream at high opacity | flash a region (half frame, around the hit) at about 0.2-0.35, decaying fast |
| A camera push crops a word | the push target ignores the text's box | keep text inside the pushed frame (check the last frame of the push); lower the zoom (we settled on 1.055) or move the text |
| Letters sit on top of a layer they should be under | captions composite at the end of the frame | `stampText()` right after their layer, before the covering layer |
| `window.ready` never comes, "Cannot redefine property" | a top-level `function smooth` / `pop` / `push`... clashes with p5 global mode | rename (`smoothPath`, `appear`); `const` arrow functions with new names are fine |
| Render is 10x slower than expected / GPU says SwiftShader | headless Chrome fell back to CPU | flags `--use-angle=d3d11 --ignore-gpu-blocklist --enable-gpu-rasterization`, system Chrome via `puppeteer-core`, check `gpuName()` |
| Walls shimmer | line boil on big flat shapes | j about 0-3 on big shapes; boil the ink, not the wash |
| Grey streaks instead of paper-coloured dry brush | p5.brush mixes pigment, so cream over green turns grey | make dry brush by leaving gaps between ink hairs, not by painting the paper colour on top |

## 10. Logos and still brand marks

- **No boil**: one fixed seed. Paper texture subtle at most, or none for the print master.
- **Crisp real fonts for the wordmark** (Cormorant Garamond, Cinzel, Playfair...) on the 2D layer. **The brush is
  only for the mark.**
- Use the body + hairs stroke from section 9 for sumi-e marks. Check the mark alone at 64 px and 32 px; a full
  lockup with the wordmark never reads at 64 px, so favicons use the mark only.

## 11. QA additions for this style

- Contact sheets **every 0.1 s around each hit** (`render.mjs --sheet=...`), and **the first and last frame of each
  shot**, read at full size.
- Log ms/frame on every sheet; keep a **frame-cost budget** (about 2.5 s typical, 4.5 s ceiling on an RTX 3080) and
  fix a shot that blows it before rendering the film.
- Check the pose sheet at final size, and the face at every expression change.
