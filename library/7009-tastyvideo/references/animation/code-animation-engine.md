# The code animation engine

Every frame is a function of time. The page draws on a canvas; the render tools open it in headless Chromium, call
`render(t)` for each frame, screenshot it and pipe the frames to ffmpeg. A working example:
[../../templates/example-film/](../../templates/example-film/) (2 s, two shots, iris transition, outline-rig character).

## 1. The page contract

A project is a folder with an `index.html` that exposes:

```js
window.DUR = 42.0;                                  // seconds
window.render = (t) => { ... };                     // draw the frame at time t; deterministic
window.READY = true;                                // set once fonts and images are loaded
window.EV = [{ t, type, ... }];                     // optional: sound / cue events for the mixer
window.TEXTS = (t) => [{ id, text, x0, y0, x1, y1 }];   // optional: every on-screen text at t (readcheck, qa)
```

`lib/shots.js` builds all of this from a shot list, so you normally write only shots. Library files are served from
`scripts/` at absolute URLs (`/lib/shots.js`); project files use relative URLs (`film.js`, `img/hero.png`).

Load order: `util.js` -> `motion.js` -> `camera.js` -> `kit.js` -> `paint.js` -> `transitions.js` ->
`outline-rig.js` -> `shots.js` -> your `film.js`.

## 2. Shots engine (`lib/shots.js`)

```js
SHOTS.film({
  width: 1920, height: 1080, bpm: 96,
  fonts: [{ family: 'Inter-700', url: 'fonts/Inter-700.woff2' }],
  shots: [
    { id: 'open', beats: 8, draw(c, lt, t) { ... }, events: [{ at: 0.5, type: 'whoosh' }],
      texts: lt => [{ id: 'title', text: 'DAY 1.', x0: 820, y0: 100, x1: 1100, y1: 180 }] },
    { id: 'turn', beats: 4, enter: { type: 'iris', dur: 0.5, cx: 1390, cy: 400, shock: true }, draw(c, lt, t) { ... } },
  ],
});
```

- `dur` (seconds) or `beats` (with `bpm`) per shot. `lt` = time inside the shot, `t` = film time. Motion that spans
  shots (a character's action, a counter) follows `t`, so it stays continuous across cuts.
- `enter` = the transition into this shot. While it runs, the previous shot keeps drawing past its end, so camera
  pushes stay live. `shock: true` = a small beat accent on both layers (scale 1.03 -> 1.0 over 0.33 s) on the cut.
- Events are shifted to film time into `window.EV`; `window.SHOT_LIST` lets `render/qa.mjs` report per shot.
- `SHOTS.preview()` adds a scrub bar when the page is opened in a normal browser.

## 3. Determinism

No `Date.now()`, no `Math.random()`; use `U.rng(seed)` / `U.hash`. No state carried between frames: any frame
renders alone, in any order, by any worker (the video tool renders segments in parallel). Static layers go in
`PAINT.cached(key, w, h, fn)`; caches may depend only on constants, never on frame content. Reset scratch contexts
each frame (`g.reset()`), or a leftover `lineJoin` / transform makes frame 1 differ from the rest.

Draw a **fixed count of random numbers** per seeded object. Never call the RNG inside a loop whose length grows with
`t` or progress (`for k <= N * progress`), and never skip calls with an early `continue`. Either one shifts every later
value each frame, so strokes and bands blink. This was the draw-on flashing bug in
[pen-watercolor-picturebook §3](../styles/pen-watercolor-picturebook.md). Pre-draw jitter arrays at their full length.
For heavy painted scenes, bake the static depth layers once per shot for that shot's camera range (per-shot layer
caches; about 325 MB per chapter at 720p in [pen-watercolor-picturebook §2](../styles/pen-watercolor-picturebook.md)). Then draw only actors and
dynamic items live.

## 4. World canvas + camera (`lib/camera.js`)

For anything with camera moves, build the scene as a **world** larger than the frame, with world coordinates, and
view it through a camera `{x, y, z, r}`: `CAM.with(c, cam, () => drawWorld(c, t))`. The scene is redrawn as vectors
every frame, so a push stays crisp and brush or line widths can stay in screen pixels. Keyframe it with
`CAM.at([{t, x, y, z, ease}], t)` (zoom interpolates logarithmically), push toward a point with `CAM.pushTo`,
parallax with `CAM.layer(c, cam, depth, fn)`, idle drift with `CAM.drift`. Anything that tracks a subject uses
`CAM.toScreen`. Never scale a rendered bitmap up for a zoom.

## 5. Motion vocabulary (`lib/motion.js`)

Pure functions of time: `MO.anim(lt, start, dur, ease)`, `MO.lagged` (staggered starts), easings (`smooth`,
`sineInOut`, `cubicInOut`, `expoOut`, `backOut`, `bezier(...)`), springs (`MO.spring`, `snappy`, `bouncy`, `settle`),
`MO.step(t, 12)` for "on twos" stepping (keep the camera smooth every frame; a stepped camera reads as lag),
`MO.beat(n, bpm)` for grid times.

**Motion numbers.** Direct motion with numbers rather than adjectives; the tokens live in `MO.EASE`, `MO.DUR`,
`MO.STAGGER`.

| Use | Token | Curve / value |
|---|---|---|
| Something enters | `MO.EASE.enter` (ease-out) | `cubic-bezier(0.16, 1, 0.3, 1)` |
| Moves from A to B on screen | `MO.EASE.move` (in-out) | `cubic-bezier(0.76, 0, 0.24, 1)` |
| Something leaves | `MO.EASE.exit` (ease-in) | `cubic-bezier(0.7, 0, 0.84, 0)`, 40-50% shorter than its entrance |
| Pop / overshoot (scale, position) | `MO.EASE.pop` | `cubic-bezier(0.34, 1.56, 0.64, 1)` |
| Rotation, progress bars, loop phase | `MO.EASE.linear` | linear: nowhere else (a linear move looks rendered) |
| Durations | `MO.DUR` | small feedback 0.1-0.2 s · UI moves 0.2-0.5 s · hero reveals 0.6-0.9 s |
| Stagger | `MO.STAGGER` | letters 1 frame · words 60-120 ms · list items 40-80 ms; the next element starts when the previous is 30-50% done |

**Springs by damping ratio.** `zeta = d / (2 * sqrt(k * m))` (`MO.dampingRatio`). 1.0 = no bounce, 0.7-0.85 =
premium (a small settle), 0.4-0.6 = playful, under 0.3 = cartoon. Use `MO.springZ(t, zeta, f)` (closed form; `f` in
Hz, about 1.5-3; presets `MO.ZETA.premium/playful/...`). `MO.spring` / `snappy` / `bouncy` are unchanged (snappy is
zeta 0.85, bouncy 0.7). **Position, scale and rotation may bounce; opacity and colour never do** (ease them).

**Beat grid and hits.**
- Define `B(n) = OFF + n * 60 / BPM` (time of beat n) and `pulse(t) = exp(-frac(beatPos(t)) * k)`, which is 1 on
  each beat and decays. Drive bounces, glows and meters from these, not from timers.
- **Hero beats stack effects**: three or more on the same beat (take/squash + shake + a partial flash + a pop-word),
  with a fast camera push in the half beat before.
- **Step motion, not loops,** for anything that carries a sound: start on the beat, a fast ease-out within about a
  quarter beat, then hold. Loops are for ambience only.

## 6. Make every shot live

Each shot = **one main action + at least two small loops**. Loops come from the scene's own world (steam, a blinking
LED, breathing, drifting dust, clouds, a ticking clock hand, a scrolling pattern whose modulo equals its real period).
Put motion where the eye is (the subject, the window, the focal object). Measure: `node render/qa.mjs <project>` gives
per-shot moving area; a shot under ~0.5 % reads as a still picture. Sample after the transition (qa skips
max(0.35 s, transition) per shot) or the camera accent counts as motion.

Hand-drawn wobble ("boiling lines") re-seeds at 8-12 fps for line art only; re-seeding a full-frame texture at 8 fps
is flicker, not life: keep stroke positions fixed and let their direction field change continuously.

A reveal (draw-on, paint-in) belongs to the object, not the screen. A screen-fixed sweep mask over a moving actor or
camera flashes, and big colour bands make whole objects fade in instead of being painted. For a hand-drawn opening,
record the pen paths while baking and grow each stroke along its own path. Then bleed the washes from a few wet spots,
and end pixel-identical to the cached frame ([pen-watercolor-picturebook §3](../styles/pen-watercolor-picturebook.md)).

## 7. Drawing toolbox (`lib/paint.js`, `lib/kit.js`)

Layer order that works: flat base (regions in solid colour or gradients) -> optional renderer over it (flow-field
strokes, dabs, mosaic, halftone, pixelate, facets) -> small objects on their own layer (or the renderer smashes them)
-> characters -> moving highlights and loops. Use a **palette per region** rather than random colour jitter.
`KIT.ribbon` makes variable-width lines (tapered strokes), `KIT.blob` hand-drawn circles, `PAINT.roughPath` wobbly lines,
`PAINT.texture` / `grain` paper and grain (prefer adding grain in ffmpeg via `mux.sh`: grain drawn in the page makes
every frame incompressible and slow).

## 8. Transitions (`lib/transitions.js`)

`(c, A, B, p, o)`: A = outgoing frame, B = incoming, p 0..1. Available: crossfade, cut, tiles, cube, mosaic, pageTurn,
wave, dabs, shards, pixelate, iris, ripple, inkBloom, same, lensReveal, matchCut, whip, smash, fillZoom, bands, push,
zoomThrough, blurPush, expandRect, slidePush, fadeShift. Choose one grammar per film. Best: grow the transition out of
the film's own material (a line that draws the next scene, a shape match: cup rim -> moon). Time it by its visible
part: complex ones need 0.45-0.5 s. The first shot has no transition to lean on: let it draw itself in.
Write your own in the project with `TR_UTIL = { once, seg, mkc }`; key any `once` cache by shot id.

## 9. Render

```sh
cd scripts
node render/still.mjs <project> 0.5 2 4 --out <project>/stills     # review stills (exits on page errors)
node render/still.mjs <project> --range 0:40:2                     # contact-sheet frames every 2 s
node render/events.mjs <project>                                   # DUR + EV -> <project>/events.json
node render/video.mjs <project> --fps 24 --workers 3 --out <project>/out/video.mp4
```

JPEG screenshots, one browser per worker and grain in ffmpeg keep capture fast. Each parallel version needs its
own `--out`. On a slow CPU-only machine, keep to stills and clips of a few seconds (a 2 s 1080p clip takes ~8 s end
to end); render long films on a fast machine, ideally with a GPU (see Environment in [../../SKILL.md](../../SKILL.md)). Exit codes and flags: scripts/README.md.

## 10. Parameterised clips (spec-driven)

For a voiceover pipeline that needs animation segments of exact length, make the page read its content and timing
from a spec (`--q 'spec=clip.json'` reaches the page as `location.search`), set `DUR` from it, and render with
`--size` and `--fps` from the spec. Frame count = round(duration x fps). See [../../templates/spec.json](../../templates/spec.json).
