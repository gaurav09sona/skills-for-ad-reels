# Chat text story: style guide

_Plugin edition: files named under engine/, characters/, sets/, tools/ and fonts/ are not included, and shell checks such as render.sh and vcheck.sh do not exist here.
Write the helper you need, write out the starter files from TEMPLATES.md, render with the shared RENDER.md steps and check stills with REVIEW.md._

**Story films with a cast** (characters acting, 7 places, camera moves, cuts, word-level subtitles, 30-60 s): read `STORY.md` (STORY PACK: `templates/story.html` + `templates/story-v.js`).

Shared rules: `../FILM.md`, `../REVIEW.md`. Renderer: `hyperframes@0.8.96`. A frame is a pure function of film time `t` (`hash()`, `mulberry32`, never `Math.random`/`Date`).

## Look
A story told only through a conversation. The phone is a **lit object in a real place** (a desk at night, a kitchen, a bedside table): it stands on a surface, its screen shows the live chat and throws light on the table.
Beside it the same conversation **floats in big bubbles** on a frosted glass slab, so the viewer reads every word.
- **Frame 0 is full**: the place, the lit phone and the history bubbles are all on screen at t = 0.
- **Grade per mood** (`LOOK.GRADES`, per shot `grade`, turned inside a shot with `to` + `turn: [s0, s1]`): `night` (blue room, warm lamp), `dread` (cold teal), `dawn`, `day`, `warm` (golden payoff), `neon`. Stills sit at mean luma 0.35-0.45; the card about 0.65.
- **Light**: one key light per place (desk lamp, pendant, bedside lamp) with a glow, a light cone, light pools on wall and surface, a rim on every prop toward it, contact shadows away from it; the phone screen adds its own spill.
- **Depth**: far = the city, dawn sky or trees in the window (parallax 0.3); wall, curtains, picture, bed (0.82); surface, props and phone (1.0); one big blurred foreground object in a lower corner (1.55); bokeh drifts in the glass slab.
- **Air and texture**: dust in the lamp light, mug steam, wall stripes or tiles, wood grain, film grain, vignette.

## Palette
night `#0B0D18` · screen `#121629` · their bubble `#323C66` · our bubble `#FF7A59` · saffron `#FFC857` (avatar, read tick, card) · mint `#7BE0C3` (online) · text `#EEF2FF` · ink `#160F14`.
The set takes its colours from the grade (`wall`, `surface`, `out`, `shade`, `light`, `rim`); a prop colour goes through `LOOK.tone()` so it sits in the grade.

## Type
Inter. Floating column: 500 at 46 px (64 px vertical), names 800 44 px (56), times 30 px white (40). Vertical captions 800 72 px (never under 64) on a dark plate. Phone texture: 30 px. Card: 900, fit to 80% of the width, `sub` 800 60 px. `F()` in `engine/chat.js` never goes under 28 px.
Optional shot caption: `caption: { text, at: 'tl'|'tr'|'bl'|'br' }`, 52 px on a plate.

## Cast and props
No people, no faces: the two voices are the bubbles and a round initial. Places in `sets/scenes.js`, each a full set (surface, back wall, window with a far view, 3+ props, a near layer) with a phone slot `S.slot` and its dressing on the side away from the chat column:
- `SCENES.desk(o)`: lamp, books, mug with steam, plant, picture; window to the city.
- `SCENES.bedside(o)`: bed behind (`lump: true` = something under the duvet), lamp, clock (`time: '23:48'`), glass.
- `SCENES.kitchen(o)`: tiled wall, pendant lamp, kettle, fruit bowl, mug; window at dawn.
Options: `flip: true` mirrors the place (use with `float: 'l'`), `view: 'city'|'dawn'|'trees'`, `win: [x, y, w, h]`, `curtain`. Props in `sets/props.js`: `phone`, `lamp`, `mug`, `books`, `plant`, `glass`, `clock`, `kettle`, `bowl`, `bed`, `frame`. Story pictures: `photo: (c, w, h, t) => {...}` draws your own in a message.

## Camera and motion
- `STORY.shots = [{ t0, t1, scene, set, grade, to, cam: [[t, [x, y, zoom]], ...], float, phoneX }]`; a new shot is a cut, the same `scene` + `set` is the same place again. World: the surface top is y = 200, `[0, 0, 1]` shows x -960..960.
- **Default framing**: medium-wide, the phone (430 px tall) 35-45% of the frame height at zoom 1.0-1.1, screen x about 520, the surface edge near y 900: `cam = [S.slot + 400, -160, 1.0]`. One close beat (zoom 1.4-1.55) per film. Nothing cut by an edge.
- Every shot moves: a push (+0.05-0.1 zoom) and a 20 px drift. A new shot every 2-2.5 s; neighbouring shots change place, side (`flip` + `float: 'l'`) or zoom.
- Messages spring up with scale 0.9 → 1; typing dots for them (and for us, when `typed: true`); the column scrolls on a damped spring; read ticks pop saffron; reactions pop and bob; photos develop in 0.7 s.
- Card: hard cut, lines slam in 0.2 s apart, the last on a coral bar, slow zoom, sliding stripes.

## Native moves
Typing dots that stop and restart · a long pause then a one-word reply · a reaction as the answer · a photo as the reveal · time stamps jumping (23:49 → 3:12) · "typing…" with nobody typing · the grade turning cold on the bad news (`to: 'dread'`) · the next shot in the room the chat talks about.

## Pitfalls
- Messages in time order; `at` = the bubble lands, typing starts `typing` s earlier. Keep 1.3 s between messages (2 s for a long one) and never 1.2 s with nothing new: add dots or a reaction.
- Dark or murky stills scored 2-6: keep `night`/`dread` as given, do not darken walls.
- A prop under the chat column is hidden by the slab: put story objects on the phone's side (`flip` the place instead).
- The phone is cached per scene + set: `phoneX` of the first shot of a place wins.
- Never copy a real messenger's colours, chrome or emoji. Card `sub` at most 30 characters; root `data-duration` = `STORY.dur`; the card runs to `dur`.

## Vertical 9:16 (phone Shorts)
`templates/vertical.html` + `templates/film-v.js` ("The tap", 35 s, actions speak louder than words): the phone is the hero (engine/safe.js tracks it every frame), whole, 25-45% of the frame height on at least 70% of the film with the place around it, over 60% on at most 20% (owner 12-11: wide shots carry the film;
`tools/layout-check.mjs` fails a too-zoomed film); the chat floats in 64 px bubbles. Three layouts per shot, set by `shot(t0, t1, scene, L, sx, o)` in film-v.js:
- `T` chat on top (y 270-970), the phone standing below it (bottom at y 1650, zoom 1.32).
- `B` a 72 px headline caption in the band y 270-500 (`caption: { text }`, placed by `labelY()`), the phone under it, the chat below (y 1190-1750).
- `N` close beat on the phone alone (zoom 2.3, a short beat: close shots stay under 20% of the film), caption above; its own screen is readable here. One or two per film.
Five places: `desk`, `bedside`, `kitchen`, `hall` (front door, `open: 0-1` ajar, coat hooks, console table, key bowl, sconce), `sofa` (sofa behind, side table, remote, glass, floor lamp, TV flicker). Each shot <= 2 s and changes place, layout, side (`set: { flip: true }`) or grade.
Twist cards <= 2 s each (a 4 s card is the same picture on three 1-s stills: split it in two cards, the second in another colour). `endCard(DUR - 2, DUR, [...])` over a last shot that keeps moving.

### Vertical pitfalls
- A tall item (a photo) used to vanish once its top scrolled past the column top and left an empty column: the fade now goes by the item's lower part; photos are 52% of the column width in 9:16.
- Captions only on `B` and `N` shots: on a `T` shot the label band is the chat column (layout check: "caption covers the chat column").
- The phone texture text is 30 px on a 600 px screen: unreadable on wides, by design; the story is read in the floating column. Only `N` shows the screen.
- Same scene + set = one cached place: `flip: true` or `open` makes a different place (and needs its own `phoneX`).
- Messages after `dur` still show their typing dots (the demo ends on "me typing" under the end card).

## Files
- STORY PACK: `templates/story.html` + `templates/story-v.js` ("Ben's first text", 36 s; frosted glass chat slab, lit phone foreground, lock-screen time jumps), `engine/story.js`, `characters/cast.js`, `sets/places.js`; steps and the function table in `STORY.md`.
- `templates/index.html` (16:9) + `templates/film.js` (the starter, "Juno and the studio door"), or `templates/vertical.html` + `templates/film-v.js` (9:16), copied as `index.html` + `film.js` to the folder root next to `engine/`, `sets/`, `fonts/`, `tools/`.
  Load order: gsap, `engine/runtime.js`, `engine/safe.js`, `engine/look.js`, `sets/props.js`, `sets/scenes.js`, `engine/chat.js`, `film.js`.
- `look-test/h/`: proof film "The cat" (desk, kitchen, desk close, bedside, card).
- Stills: `npx -y hyperframes@0.8.96 snapshot . --at 1,3,5,7,9 --no-end -o snapshots`.
- **Render**: `bash tools/render.sh out.mp4` in the foreground: lint, `tools/layout-check.mjs` (engine/safe.js rules every 0.25 s: phone whole and >= 25% of the height in 9:16, labels in x 108-918, framing; the chat column and captions never over the phone), render, then `tools/vcheck.sh` in 9:16 (holds, a new picture every 2 s, moving frame 0, layout). 9:16:
  `bash tools/vcheck.sh out.mp4` must print `vcheck: pass` (about 6 s of wall time per film second with 3 workers). `tools/holdcheck.mjs` stays for 16:9 hold checks by hand.
- Contact sheet: `ffmpeg -i out.mp4 -vf fps=1,scale=180:320,tile=9x4 -frames:v 1 sheet.jpg`, look at it: phone big, labels readable, >= 5 places.
- Sound (optional): `node sfx.mjs` writes `audio/sfx.wav`; add it as an `<audio class="clip">` in `#root`.
