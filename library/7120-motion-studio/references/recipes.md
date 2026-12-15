# Recipes

Nineteen tested moves to paste into scene.js and scene.css and adapt. Each one is written against the lib/ modules (motion.js, stage.js, camera.js, gsap_lane.js, lottie_lane.js) and the scene.html shell as shipped, and each was rendered in a scratch project and read frame by frame before it went in here. A recipe proves the mechanics, not your composition: after you adapt one, run `render.py check` and read your own frames. tools/recipes/make.py is the maintainer harness that builds and verifies these recipes; building a piece never needs it.

## Wiring

- Paste the shared helpers once, after your imports. Then paste each recipe's JS into scene.js and its CSS into scene.css.
- Every recipe opens with three comment lines:
  - `Imports`: names to merge into your import lines, one line per lib/ module (`motion.js: a, b | camera.js: c`). Importing a name twice is a syntax error, so merge them.
  - `Boot`: what `boot()` needs: font specs, images, the setup call and the draw call.
  - `Cues`: names to add to timeline.json. `cue()` throws on a missing name, by design.
- Layout numbers are px on a 1080 short side, times `U`. Per-format numbers go through `pick()` with a `default`, so every format resolves (16x9-4k falls back to 16x9).
- Each recipe keeps its state in one object (`HL`, `KW`, `MK` and so on), and no two recipes share a top-level name. Recipes 1 to 12 ran together in one scene, at 1080 and at 4K with alpha, with no clash; 16 and 17 joined them in a 4x5 and 9x16 check.
- Recipes 13 and 15 each drive `#camera`, 14 fills the frame with its own two shots, and 18 calls `lane()`, which runs once per scene. Use one camera recipe per scene and put every GSAP tween on the one lane.
- Recipe 19 mounts Lottie files with `lottie()`, which setup must await, so its setup call is `await setupTrio(layers)`. Its files go in build/assets/lottie/ through `capture.py lottie`, recoloured and logged.
- Recipes 13, 15, 16 and 18 set type in `--c-text` on the brand canvas; 14, 17 and 19 bring their own surfaces. All seven were verified in a 4x5 and 9x16 meta-ad on a dark brand canvas.
- setup runs once, after fonts and images load, so text measures true and `IMG` images are decoded. It may be async: boot() waits for it.

```js
boot({
  fonts: ['900 italic 100px {display}', '700 48px {body}'],   // {role} becomes the brand family; all load before setup
  images: () => [BRAND.logos.full_color_on_dark],             // a function: BRAND exists only after brand.json loads
  async setup(layers) { setupHeadline(layers); await setupLogo(layers); },
  draw(t) { drawHeadline(t); drawLogo(t); },                  // every animated property, on every call
});
```

## Shared helpers

```js
// Imports  stage.js: LAYERS
// Where an element sits in stage px, read from layout. Offsets ignore transforms (and the
// preview player's scaling), so call it in setup, before draw() moves anything.
function boxOf(e) {
  let x = 0, y = 0;
  for (let n = e; n && n !== LAYERS.stage; n = n.offsetParent) { x += n.offsetLeft; y += n.offsetTop; }
  return { x, y, w: e.offsetWidth, h: e.offsetHeight };
}

// The font size at which the widest element fits maxW. Fonts load before setup(), so widths are real.
function fitSize(els, size, maxW) {
  return Math.min(size, (size * maxW) / Math.max(...els.map((e) => e.offsetWidth)));
}
```

## 1. Mask-slide headline

Use it for any headline of one to three lines in the display face: hooks, end-card lines, Editorial Kinetic. Lines rise through clipped masks one after another and leave upward through the same masks.

Verified (render.py check + sheet), plus qa.py safezone and determinism, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: spring, cue | stage.js: el, css, pick, SAFE, U
// Boot     fonts: '900 italic 100px {display}' | setup: setupHeadline(layers) | draw: drawHeadline(t)
// Cues     head_in, head_out
const HEAD = {
  lines: { '9x16': ['Your church', 'already has', 'a score.'], default: ['Your church already', 'has a score.'] },
  size: { '9x16': 124, '4x5': 116, '1x1': 108, '16x9': 132 },   // px on a 1080 short side
  top: { '9x16': 0.06, '4x5': 0.08, default: 0.12 },             // fraction of the safe rect
  lead: 1.02, // line pitch in em
  step: 0.075, // seconds between lines
};
let HL;

function setupHeadline({ type }) {
  const base = pick(HEAD.size) * U;
  const masks = pick(HEAD.lines).map((text) => {
    const m = el('div', { class: 'mask display', style: { fontSize: base } }, type);
    el('span', { text, 'data-key': 'headline' }, m);
    return m;
  });
  const size = fitSize(masks.map((m) => m.firstChild), base, SAFE.w * 0.92);
  const y0 = SAFE.y + SAFE.h * pick(HEAD.top);
  masks.forEach((m, i) => css(m, { fontSize: size, left: SAFE.x, top: y0 + i * size * HEAD.lead }));
  HL = { masks, travel: size * 1.2 };   // 1.2 em: accents and descenders clear the padded mask
}

function drawHeadline(t) {
  const tIn = cue('head_in'), tOut = cue('head_out');
  HL.masks.forEach((m, i) => {
    const t0 = tIn + i * HEAD.step;
    const u = spring(t - t0, 'heavy'), o = spring(t - tOut - i * HEAD.step, 'heavy');
    m.firstChild.style.transform = `translateY(${((1 - u - o) * HL.travel).toFixed(2)}px)`;
    m.style.visibility = t < t0 || o > 0.999 ? 'hidden' : 'visible';
  });
}
```

```css
/* One clipped line. The negative margin and matching padding grow the clip past italic
   overhang (right), lean (left), accents (top) and descenders (bottom) without moving the text. */
.mask { position: absolute; overflow: hidden; margin: -0.1em 0 0 -0.1em; padding: 0.1em 0.24em 0.12em 0.1em; }
.mask > span { display: inline-block; white-space: nowrap; }
.display { font-family: var(--f-display, system-ui), system-ui, sans-serif; font-weight: 900; font-style: italic;
  letter-spacing: -0.012em; line-height: 1; }
```

Knobs:
- `HEAD.step`: 70-80 ms between lines. `HEAD.lead`: line pitch in em, 1.0 to 1.05.
- Spring: heavy for big type, gentle for church rooms. The exit reuses the entrance spring; put `'snappy'` in `o` for a quicker exit.
- A social hook has to be fully legible by about 1.0-1.3 s: release the last line no later than 1.3 s minus `settleTime('heavy')` (import settleTime; 0.58 s, so by about 0.7 s). Never release before 0 to fake a finished frame 0.
- Hold: `head_out` comes at least `step x (lines - 1) + settleTime('heavy')` plus the house-rule hold after `head_in`.
- The padding comes from Raleway Black Italic's measured ink: accents rise 0.07 em above the line box, descenders drop 0.09 em below it, overhang reaches 0.1 em right and 0.06 em left. Travel 1.2 em clears all of it. Re-measure for another display face.
- `HEAD.lines` holds hand breaks per format. Rebreak to kill widows; never let the browser wrap a headline.

## 2. Word-by-word kinetic line

Use it for short lines, up to about eight words, locked to the beat or a voiceover, with one emphasised word.

Verified (render.py check + sheet), plus qa.py safezone, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: spring, cue | stage.js: el, css, pick, splitWords, SAFE, U, TL
// Boot     fonts: '900 italic 100px {display}' | setup: setupKinetic(layers) | draw: drawKinetic(t)
// Cues     kin_in, kin_out
// Wrap the one emphasised word in <em>. One mask per line; the words slide inside it.
const KIN = {
  lines: { '9x16': ['Every pastor', 'has a <em>Sunday</em>', 'problem.'], default: ['Every pastor has', 'a <em>Sunday</em> problem.'] },
  size: { '9x16': 112, '4x5': 104, '1x1': 96, '16x9': 120 },
  top: { '9x16': 0.3, default: 0.36 },
};
let KW;

function setupKinetic({ type }) {
  const base = pick(KIN.size) * U, words = [];
  const masks = pick(KIN.lines).map((html) => {
    const m = el('div', { class: 'mask display', style: { fontSize: base } }, type);
    words.push(...splitWords(el('span', { html, 'data-key': 'kinetic' }, m)));
    return m;
  });
  const size = fitSize(masks.map((m) => m.firstChild), base, SAFE.w * 0.92);
  const y0 = SAFE.y + SAFE.h * pick(KIN.top);
  masks.forEach((m, i) => css(m, { fontSize: size, left: SAFE.x, top: y0 + i * size * 1.04 }));
  KW = { masks, words, hero: words.map((w) => w.closest('em') !== null), travel: size * 1.2 };
}

function drawKinetic(t) {
  const step = 30 / TL.bpm, tIn = cue('kin_in'), tOut = cue('kin_out');   // an eighth note per word
  KW.words.forEach((w, i) => {
    const u = spring(t - tIn - i * step, KW.hero[i] ? 'heavy' : 'default');   // the emphasis lands last and heaviest
    const o = spring(t - tOut - i * 0.03, 'snappy');
    w.style.transform = `translateY(${((1 - u - o) * KW.travel).toFixed(2)}px)`;
  });
  const gone = spring(t - tOut - (KW.words.length - 1) * 0.03, 'snappy') > 0.999;
  KW.masks.forEach((m) => { m.style.visibility = t < tIn || gone ? 'hidden' : 'visible'; });
}
```

```css
/* Plus .mask, .mask > span and .display from recipe 1. */
.mask em { font-style: inherit; color: var(--c-accent, #009ACE); }
```

Knobs:
- `step`: `30 / TL.bpm` is an eighth note, `15 / TL.bpm` a sixteenth. For a voiceover, swap `tIn + i * step` for each word's own cue.
- Emphasis: wrap one word per line in `<em>`. It takes the accent and lands last, on heavy; the other words ride default.
- Words travel whole inside their line's mask. No letter-by-letter typewriter on anything over four words.
- Exit: the words leave upward in reading order, 30 ms apart, on snappy.

## 3. Marker circle draw-on

Use it for the Annotated Artifact signature: a reviewer's loop around a word, a score or a button on the real page.

Verified (render.py check + sheet), plus qa.py safezone, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: spring, clamp, noise1, cue | stage.js: el, css, U, W, H
// Boot     setup: setupMarker(layers, target) | draw: drawMarker(t)
// Cues     mark
let MK;

// Ring an element that is already laid out (a word, a button, a row) with a hand-drawn loop.
function setupMarker({ art }, target, { padX = 34, padY = 26, turns = 1.12, tilt = -0.05, seed = 41 } = {}) {
  const b = boxOf(target), cx = b.x + b.w / 2, cy = b.y + b.h / 2;
  const rx = b.w / 2 + padX * U, ry = b.h / 2 + padY * U, a0 = -2.4, pts = [];
  for (let i = 0; i <= 120; i++) {
    const s = i / 120, a = a0 + s * turns * 2 * Math.PI;
    const k = 1 + 0.035 * noise1(s * 6, seed) + 0.06 * s;   // a few percent of wobble; spirals out past the start
    const x = Math.cos(a) * rx * k, y = Math.sin(a) * ry * k;
    pts.push(`${(cx + x * Math.cos(tilt) - y * Math.sin(tilt)).toFixed(1)} ${(cy + x * Math.sin(tilt) + y * Math.cos(tilt)).toFixed(1)}`);
  }
  const svg = el('svg:svg', { class: 'ink', width: W, height: H, viewBox: `0 0 ${W} ${H}` }, art);
  const path = el('svg:path', { d: `M${pts.join(' L')}`, 'stroke-width': 9 * U }, svg);
  const len = path.getTotalLength();
  css(path, { strokeDasharray: `${len} ${len}` });
  MK = { path, len };
}

function drawMarker(t) {
  const u = clamp(spring(t - cue('mark'), 'heavy'));   // no overshoot: past 1 the stroke would un-draw its start
  css(MK.path, { strokeDashoffset: MK.len * (1 - u), opacity: u > 0.002 ? 1 : 0 });
}
```

```css
/* multiply lets the ink sit in a light page; drop it on dark artifacts. */
.ink { position: absolute; left: 0; top: 0; overflow: visible; mix-blend-mode: multiply; }
.ink path { fill: none; stroke: var(--c-accent, #009ACE); stroke-linecap: round; stroke-linejoin: round; }
```

Call it in setup once the target is laid out, since `boxOf` reads layout: `setupMarker(layers, wordEl)`.

Knobs:
- `padX` and `padY` (px on 1080) clear the target. `turns` from 1.08 to 1.15 sets how far the pen overshoots its start. `tilt` is in radians; `seed` changes the wobble.
- Pen speed: heavy draws 90% in 0.39 s and settles by 0.58 s. For a slower pen use a critically damped `{ k, d }`: k = (5.83 / T)^2, d = 2 sqrt(k). One ad eased its strokes (`P(t, t0, 0.6, E.inOutCubic)`), which also works, since a draw-on is a wipe.
- Never an overshooting spring: a dashoffset below zero un-draws the start, which is why `u` is clamped.
- Stroke width `9 * U`. `multiply` blends the ink into a light page; take it off on a dark artifact.
- Put a `scribble` SFX on the same cue.

## 4. Score ring and count-up

Use it for a score, percentage or progress number that has to land on a beat (Data Story, a scorecard).

Verified (render.py check + sheet), plus qa.py safezone, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: spring, pulse, P, E, cue | stage.js: el, css, pick, frameOf, SAFE, U, W, H, FPS
// Boot     fonts: '900 100px {display_roman}', '600 40px {body}' | setup: setupRing(layers) | draw: drawRing(t)
// Cues     score_lock (a beat: the count shows its final number on it)
const RING = {
  value: 47, of: 100, feel: 'heavy',   // a non-overshooting spring: a count must never pass its number
  at: { '9x16': { d: 640, x: 0.5, y: 0.42 }, '4x5': { d: 600, x: 0.5, y: 0.45 }, default: { d: 560, x: 0.3, y: 0.5 } },
};
let RG;

function setupRing({ art, type }) {
  const L = pick(RING.at), d = L.d * U, sw = 0.05 * d, r = (d - sw) / 2;
  const cx = SAFE.x + SAFE.w * L.x, cy = SAFE.y + SAFE.h * L.y, fs = 0.36 * d;
  const svg = el('svg:svg', { class: 'ring', width: W, height: H, viewBox: `0 0 ${W} ${H}` }, art);
  el('svg:circle', { class: 'ring-track', cx, cy, r, 'stroke-width': sw }, svg);
  const arc = el('svg:circle', { class: 'ring-arc', cx, cy, r, pathLength: 100, transform: `rotate(-90 ${cx} ${cy})` }, svg);
  const num = el('div', { class: 'abs ring-num', 'data-key': 'score', style: { left: cx - d / 2, width: d, top: cy - 0.62 * fs, fontSize: fs } }, type);
  const digits = String(RING.value).split('').map(() => el('span', { class: 'digit' }, num));   // fixed cells: tabular by construction
  el('div', { class: 'abs ring-of', 'data-key': 'score', text: `out of ${RING.of}`,
    style: { left: cx - d / 2, width: d, top: cy + 0.42 * fs, fontSize: Math.max(40 * U, 0.075 * d) } }, type);
  let lock = 0;   // seconds from release until the rounded count first shows its final value
  while (lock < 5 && Math.round(RING.value * spring(lock, RING.feel)) < RING.value) lock += 0.001;
  RG = { arc, num, digits, sw, t0: cue('score_lock') - lock };
}

function drawRing(t) {
  const u = spring(t - RG.t0, RING.feel), pct = (100 * RING.value * u) / RING.of;
  const hit = pulse(t, [cue('score_lock')], 7);   // one bump when the number locks
  css(RG.arc, { strokeDasharray: `${pct.toFixed(3)} 200`, strokeWidth: RG.sw * (1 + 0.3 * hit), opacity: pct > 0.05 ? 1 : 0 });
  // The number reads the frame's time (frameOf), so the motion-blur samples of one frame agree on one number.
  const n = Math.round(RING.value * spring(frameOf(t) / FPS - RG.t0, RING.feel));
  const s = String(n).padStart(RG.digits.length, ' ');
  RG.digits.forEach((e, i) => { e.textContent = s[i]; });
  RG.num.style.opacity = P(t, RG.t0, 0.15, E.outCubic).toFixed(3);   // no lone 0 sitting off-centre before the count
}
```

```css
.ring { position: absolute; left: 0; top: 0; overflow: visible; }
.ring circle { fill: none; }
.ring-track { stroke: color-mix(in srgb, var(--c-text, #fff) 12%, transparent); }
.ring-arc { stroke: var(--c-accent, #009ACE); stroke-linecap: round; }
/* Raleway has no tabular figures (and the italic cut has no lining ones), so each digit gets a
   fixed cell. The upright cut takes lnum; Hanken Grotesk figures are already tabular and lining. */
.ring-num { text-align: center; line-height: 1; white-space: nowrap; font-family: var(--f-display_roman, system-ui), system-ui, sans-serif;
  font-weight: 900; font-feature-settings: "lnum" 1; }
.digit { display: inline-block; width: 0.66em; text-align: center; }
.ring-of { text-align: center; line-height: 1; font-weight: 600; color: var(--c-text, #fff); }
```

Knobs:
- `RING.value` and `RING.of`. `score_lock` is the beat where the final number first shows; setup solves the release time (0.66 s before the lock for 47 on heavy).
- `feel`: heavy or default. Never playful or snappy: overshoot would show numbers past the score.
- The number steps once per frame (`frameOf`), so a frame never stacks two digits; the arc keeps its motion blur.
- Figures: no example-kit face has `tnum`, and the italic display cut has old-style figures only. So the number is set in the upright cut (`display_roman`) with `"lnum" 1`, one fixed cell per digit (0.66 em suits Raleway 900). Hanken Grotesk's figures are already tabular and lining.
- The lock bump is 30% on the stroke width through `pulse(..., 7)`. Pair it with a `bell` SFX.

## 5. Morphing container, one shape that never cuts

Use it for UI Morph: one shape that becomes the next state (button, card, chip, pill). Product reels, hero loops, service walkthroughs.

Verified (render.py check + sheet), plus qa.py safezone, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: spring, track, swapAlpha, clamp, cue | stage.js: el, css, pick, SAFE, U
// Boot     fonts: '700 48px {body}' | setup: setupMorph(layers) | draw: drawMorph(t)
// Cues     morph1, morph2, morph3
// One container that never cuts. Every state sets w, h, radius and fill (0-100% accent over bg2)
// in 1080p px; each label lives only inside its own state's window.
const MORPH = {
  states: [
    { cue: null, label: 'Plan a visit', w: 380, h: 112, r: 56, fill: 100 },   // null: holds from before frame 0
    { cue: 'morph1', label: 'Sundays at 9 and 11', w: 640, h: 240, r: 32, fill: 0 },
    { cue: 'morph2', label: 'Kids check-in', w: 460, h: 112, r: 56, fill: 0 },
    { cue: 'morph3', label: 'See you Sunday', w: 540, h: 150, r: 75, fill: 100 },
  ],
  at: { '9x16': { x: 0.06, y: 0.45 }, default: { x: 0.08, y: 0.5 } },   // left edge and vertical centre
};
let MO;

function setupMorph({ art, type }) {
  const at = pick(MORPH.at), S = MORPH.states, times = S.map((s) => (s.cue ? cue(s.cue) : -1));
  const keys = (f) => S.map((s, i) => [times[i], f(s)]);
  MO = {
    box: el('div', { class: 'abs morph' }, art),
    labels: S.map((s) => el('div', { class: 'abs morph-label', text: s.label, 'data-key': 'morph', style: { fontSize: 48 * U } }, type)),
    times, x: SAFE.x + SAFE.w * at.x, y: SAFE.y + SAFE.h * at.y,
    w: keys((s) => s.w * U), h: keys((s) => s.h * U), r: keys((s) => s.r * U), fill: keys((s) => s.fill),
  };
}

function drawMorph(t) {
  const w = track(t, MO.w), h = track(t, MO.h), fill = clamp(track(t, MO.fill), 0, 100);
  css(MO.box, { left: MO.x, top: MO.y - h / 2, width: w, height: h, borderRadius: track(t, MO.r),
    background: `color-mix(in srgb, var(--c-accent) ${fill.toFixed(1)}%, var(--c-bg2))` });
  MO.labels.forEach((lab, i) => {
    const rise = (1 - spring(t - MO.times[i] - 0.08, 'default')) * 16 * U;   // labels ride the box centre
    css(lab, { left: MO.x + w / 2, top: MO.y, opacity: swapAlpha(t, MO.times[i], MO.times[i + 1] ?? Infinity),
      transform: `translate(-50%, -50%) translateY(${rise.toFixed(2)}px)` });
  });
}
```

```css
/* Flat UI: no shadow, glow or gradient on the shape. White labels on the accent stay at 48 px or larger. */
.morph-label { font-weight: 700; line-height: 1; white-space: nowrap; color: var(--c-text, #fff); }
```

Knobs:
- `MORPH.states`: one row per state with its cue. The first state's `cue: null` holds from before frame 0, so its label is up on the first frame.
- The left edge stays put, so growth reads left to right. To travel, add `x` and `y` keys built the same way as `w`.
- Fill rides the same spring as the shape, so colour and form move as one object. Colour anywhere else eases (motion-craft.md, section 10).
- `swapAlpha` defaults: a label fades in 0.08 to 0.2 s after its morph starts and is gone 0.1 s before the next one. Keep cues at least 0.3 s apart.
- White labels on Bold Blue need 48 px or more (brand.md). Below that, set the label in ink.

## 6. Stretchy tab indicator

Use it for tab bars, segmented controls and any highlight that hops between items of different widths.

Verified (render.py check + sheet), plus qa.py safezone, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: edges, clamp, cue | stage.js: el, css, pick, SAFE, U
// Boot     fonts: '700 48px {body}' | setup: setupTabs(layers) | draw: drawTabs(t)
// Cues     tab1, tab2, tab3
const TABS = {
  names: ['Sermons', 'Events', 'Give', 'Visit'],
  go: [[null, 0], ['tab1', 2], ['tab2', 1], ['tab3', 3]],   // [cue, tab index]; null holds from before frame 0
  y: { '9x16': 0.4, default: 0.45 },
};
let TB;

function setupTabs({ type }) {
  const bar = el('div', { class: 'abs tabs', 'data-key': 'tabs',
    style: { left: SAFE.x, top: SAFE.y + SAFE.h * pick(TABS.y), padding: 8 * U, fontSize: 48 * U } }, type);
  const pill = el('div', { class: 'abs tab-pill' }, bar);
  const tabs = TABS.names.map((name) => el('div', { class: 'tab', text: name }, bar));
  const span = tabs.map((e) => [e.offsetLeft, e.offsetLeft + e.offsetWidth]);   // laid out once, fonts loaded
  const stops = (side) => TABS.go.map(([c, i]) => [c ? cue(c) : -1, span[i][side]]);
  TB = { pill, tabs, span, left: stops(0), right: stops(1), inset: 8 * U };
}

function drawTabs(t) {
  // Each edge leads on snappy and trails on default: the pill stretches toward its target, then the tail catches up.
  const x0 = edges(t, TB.left).lo, x1 = edges(t, TB.right).hi;
  css(TB.pill, { left: x0, width: x1 - x0, top: TB.inset, bottom: TB.inset });
  TB.tabs.forEach((tab, i) => {
    const [a, b] = TB.span[i], cover = clamp((Math.min(b, x1) - Math.max(a, x0)) / (b - a));
    tab.style.opacity = (0.55 + 0.45 * cover).toFixed(3);
  });
}
```

```css
.tabs { display: flex; border-radius: 999px; background: var(--c-bg2, #2A2A2B); }
.tab-pill { border-radius: 999px; background: var(--c-accent, #009ACE); }
/* position: relative paints the labels above the absolutely positioned pill. */
.tab { position: relative; padding: 0.3em 0.75em; font-weight: 700; line-height: 1; white-space: nowrap; color: var(--c-text, #fff); }
```

Knobs:
- `TABS.go`: `[cue, tab index]` pairs. `edges()` runs on both edges, so tabs of any width work and the edge facing the direction of travel always leads.
- Springs: `edges(t, stops)` leads on snappy and trails on default. Pass `'default', 'heavy'` as the last two arguments for a slower, longer stretch.
- Labels light by how much of each one the pill covers (opacity 0.55 to 1), so they brighten as the pill passes.
- A vertical list runs the same code on the top and bottom edges.

## 7. Cursor path and click

Use it for product reels and UI walkthroughs: a cursor that travels like a hand, settles, presses on the beat, and the UI answers.

Verified (render.py check + sheet), plus qa.py safezone, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: spring, track, P, E, cue | stage.js: el, css, U, W, H
// Boot     setup: setupCursor(layers, targets) | draw: drawCursor(t)
// Cues     click1, click2 (one per target; the press lands on the cue)
const CURSOR = { clicks: ['click1', 'click2'], travel: 0.6, size: 1.8, aim: [0.6, 0.62] };   // travel: release this long before each click
let CU;

// A press: down just before the click, back up just after, on snappy. Multiply presses together.
const pressAt = (t, c, depth = 0.84) => track(t, [[-1, 1], [c - 0.06, depth], [c + 0.06, 1]], 'snappy');

// targets: laid-out elements to click, in cue order. from: the start point (default: below the frame).
function setupCursor({ type }, targets, from = [0.7 * W, H + 80 * U]) {
  const times = CURSOR.clicks.map((c) => cue(c));
  const pts = targets.map((e) => { const b = boxOf(e); return [b.x + b.w * CURSOR.aim[0], b.y + b.h * CURSOR.aim[1]]; });
  const ripples = pts.map(() => el('div', { class: 'abs ripple' }, type));   // created first: under the cursor
  const root = el('div', { class: 'abs cursor' }, type);
  const px = CURSOR.size * U;   // px per arrow unit: 1.8 draws a 61 px arrow on a 1080 frame
  const svg = el('svg:svg', { width: 28 * px, height: 40 * px, viewBox: '-2 -2 28 40', style: { left: -2 * px, top: -2 * px } }, root);
  el('svg:path', { d: 'M0 0 V29.5 L7.5 22.5 L12.5 33.5 L17.5 31.5 L12.5 20.5 H22 Z' }, svg);   // tip at the origin
  const keys = (axis) => [[-1, from[axis]], ...pts.map((p, i) => [times[i] - CURSOR.travel, p[axis]])];
  CU = { root, ripples, times, pts, x: keys(0), y: keys(1) };
}

function drawCursor(t) {
  const x = track(t, CU.x, 'default'), y = track(t, CU.y, 'heavy');   // x and y on different springs: the path arcs
  const s = CU.times.reduce((p, c) => p * pressAt(t, c), 1);
  css(CU.root, { transform: `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) scale(${s.toFixed(4)})` });
  CU.ripples.forEach((r, i) => {
    const c = CU.times[i], [px, py] = CU.pts[i], R = 84 * U * spring(t - c, 'default');
    css(r, { left: px - R, top: py - R, width: 2 * R, height: 2 * R, opacity: t < c ? 0 : 0.8 * (1 - P(t, c, 0.5, E.outQuad)) });
  });
}
```

```css
.cursor { transform-origin: 0 0; }   /* presses scale around the tip */
.cursor svg { position: absolute; overflow: visible; }
.cursor path { fill: #fff; stroke: var(--c-ink, #0F172A); stroke-width: 1.6; stroke-linejoin: round; }
.ripple { box-sizing: border-box; border-radius: 50%; border: calc(4px * var(--U)) solid var(--c-text, #fff); }   /* reads on the accent the button turns */
```

Call `setupCursor(layers, [buttonA, buttonB])` in setup after the targets exist, with one click cue per target. A target answers its click by scaling with `pressAt(t, cue('click1'), 0.95)` and changing colour on an ease from the same cue.

Knobs:
- `travel`: 0.6 s gives heavy time to settle before the press. The press bottoms out on the cue.
- Springs: x on default, y on heavy. Swap them to bow the arc the other way.
- `aim`: where on the target the tip lands, as fractions of its box. Off-centre keeps the arrow off the label.
- `size`: 1.8 draws a 61 px arrow on a 1080 frame. Press depth 0.84 on the cursor, 0.95 on buttons.
- The ripple is white, grows to 84 px on default and is gone after 0.5 s, so it reads on the accent the button turns.
- In a loop the cursor ends where it started, at rest (playbooks/loop.md).

## 8. Card stack that ranks

Use it for lists that re-sort: scores, results, before and after rankings, Annotated Artifact rows that re-rank.

Verified (render.py check + sheet), plus qa.py safezone, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: spring, track, stagger, P, E, clamp, cue, settleTime, SPRINGS | stage.js: el, css, pick, SAFE, U, TL
// Boot     fonts: '700 44px {body}' | setup: setupRank(layers) | draw: drawRank(t)
// Cues     rank_in (rows tick in on sixteenths), rank (rows re-sort; the leader lights up)
// Real numbers only, each in docs/sources.md. These are real: each spring preset's settle time, from the engine.
const RANK = {
  rows: Object.keys(SPRINGS).map((name) => ({ name, value: settleTime(name), label: `${settleTime(name).toFixed(2)} s` })),
  order: (a, b) => a.value - b.value,   // fastest first
  at: { '9x16': { x: 0, y: 0.12, w: 1 }, '4x5': { x: 0, y: 0.1, w: 1 }, default: { x: 0, y: 0.1, w: 0.5 } },
};
let RK;

function setupRank({ type }) {
  const L = pick(RANK.at), x = SAFE.x + SAFE.w * L.x, w = SAFE.w * L.w, rowH = 104 * U, gap = 18 * U;
  const slot = (k) => SAFE.y + SAFE.h * L.y + k * (rowH + gap);
  const sorted = [...RANK.rows].sort(RANK.order);
  RANK.rows.forEach((_, k) => el('div', { class: 'abs rank-num', text: String(k + 1), 'data-key': 'rank',   // slots stay put
    style: { left: x, top: slot(k), height: rowH, fontSize: 44 * U } }, type));
  const rows = RANK.rows.map((r, i) => {
    const row = el('div', { class: 'abs rank-row', 'data-key': 'rank', style: { left: x + 76 * U, width: w - 76 * U, height: rowH, fontSize: 44 * U } }, type);
    const lit = el('div', { class: 'rank-lit' }, row);
    el('span', { text: r.name }, row);
    el('b', { text: r.label }, row);
    return { row, lit, from: slot(i), to: slot(sorted.indexOf(r)), first: sorted[0] === r };
  });
  RK = { rows };
}

function drawRank(t) {
  const tIn = cue('rank_in'), tRank = cue('rank'), step = 15 / TL.bpm;   // a sixteenth note
  RK.rows.forEach(({ row, lit, from, to, first }, i) => {
    const t0 = tIn + stagger(i, step), rise = (1 - spring(t - t0, 'default')) * 40 * U;
    const y = track(t, [[-1, from], [tRank + (to < from ? 0 : 0.05), to]], 'default');   // risers lead
    css(row, { top: y + rise, opacity: clamp((t - t0) / 0.16), zIndex: to < from ? 2 : 1 });   // risers pass in front
    css(lit, { opacity: first ? P(t, tRank + 0.35, 0.25, E.inOutSine) : 0 });
  });
}
```

```css
.rank-num { display: flex; align-items: center; font-weight: 700; color: var(--c-accent, #009ACE); font-variant-numeric: tabular-nums; }
.rank-row { display: flex; align-items: center; justify-content: space-between; box-sizing: border-box; padding: 0 0.8em;
  border-radius: calc(14px * var(--U)); background: var(--c-bg2, #2A2A2B); font-weight: 700; line-height: 1; white-space: nowrap; overflow: hidden; }
.rank-row b { font-weight: 700; font-variant-numeric: tabular-nums; }
/* The leader's light: a bar of the accent, not text on blue (white on Bold Blue needs 48 px). */
.rank-lit { position: absolute; left: 0; top: 0; bottom: 0; width: calc(10px * var(--U)); background: var(--c-accent, #009ACE); }
```

Knobs:
- `step`: a sixteenth (`15 / TL.bpm`) ticks rows in with the music; 30 to 60 ms reads calmer. `stagger(i, step, 0.02, 7)` adds seeded jitter.
- `RANK.order` sets the new order. The slots and their numbers stay still; only the cards move. Cards moving up go 0.05 s early and pass in front.
- The leader's accent bar lights 0.35 s after the move starts, once the move reads as settled.
- Real numbers only. The demo rows are real: the engine's own settle times.

## 9. Logo lockup reveal with the real PNG

Use it for the end-card sign-off with your real logo lockup: the mark rises and lands on the downbeat, then the two wordmark halves wipe out of it.

Verified (render.py check + sheet), plus qa.py safezone, in 4x5 and 9x16 on the meta-ad grid. The settled frame is byte-identical to the plain PNG drawn at the same place.

```js
// Imports  motion.js: spring, P, E, settleTime, cue | stage.js: css, pick, IMG, BRAND, SAFE, U
// Boot     images: BRAND.logos.full_color_on_dark | setup: await setupLogo(layers) | draw: drawLogo(t)
// Cues     logo (a downbeat: the bug lands on it)
// The real lockup (PNG or SVG) as three copies, each clipped to one part (left wordmark, the mark, right wordmark) along the
// PNG's transparent gaps. At rest they add up to the untouched PNG.
const LOGO = {
  key: 'full_color_on_dark',
  cuts: [0.4555, 0.5692],   // gap centres as fractions of the width, measured on the kit's full_* lockups (re-measure for your logo)
  width: { '9x16': 760, '4x5': 700, '1x1': 640, '16x9': 900 },   // px on 1080: at least 120
  y: { '9x16': 0.5, '4x5': 0.42, default: 0.45 },               // vertical centre in the safe rect
};
let LG;

async function setupLogo({ type }) {
  const img = IMG[BRAND.logos[LOGO.key]], w = pick(LOGO.width) * U, h = (w * img.naturalHeight) / img.naturalWidth;
  if (w < 120 * U) throw new Error(`logo lockup ${Math.round(w)} px wide is under the 120 px minimum`);
  const x = SAFE.x, y = SAFE.y + SAFE.h * pick(LOGO.y) - h / 2;
  const parts = [0, 1, 2].map(() => {
    const p = img.cloneNode();
    css(p, { position: 'absolute', left: x, top: y, width: w, height: h });
    p.dataset.key = 'logo';
    return type.appendChild(p);
  });
  await Promise.all(parts.map((p) => p.decode()));   // the clones are decoded before frame 0
  // The bug is the lockup's full height, so clear space is h on every side: keep everything else out of LG.clear.
  LG = { parts, h, clear: { x: x - h, y: y - h, w: w + 2 * h, h: 3 * h } };
}

function drawLogo(t) {
  const [c1, c2] = LOGO.cuts.map((c) => c * 100), [left, bug, right] = LG.parts;
  const go = cue('logo') - settleTime('heavy', 0.1);   // released early enough to read as arrived on the downbeat
  const u = spring(t - go, 'heavy'), wipe = P(t, cue('logo') - 0.05, 0.5, E.outCubic);
  css(bug, { clipPath: `inset(0 ${100 - c2}% 0 ${c1}%)`, transformOrigin: `${(c1 + c2) / 2}% 50%`, opacity: P(t, go, 0.12, E.outCubic),
    transform: `translateY(${((1 - u) * 0.9 * LG.h).toFixed(2)}px) scale(${(0.7 + 0.3 * u).toFixed(4)})` });
  css(left, { clipPath: `inset(0 ${100 - c1}% 0 ${((1 - wipe) * c1).toFixed(3)}%)` });            // the left wordmark wipes out of the mark
  css(right, { clipPath: `inset(0 ${((1 - wipe) * (100 - c2)).toFixed(3)}% 0 ${c2}%)` });       // the right wordmark wipes the other way
}
```

Knobs:
- `LOGO.key`: `full_color_on_dark` on dark canvases. `full_white` and `full_black` share the same cuts.
- `width` per format. Under 120 px (times U) setup throws, so `render.py check` fails loudly. The 24 px minimum is for the mark used alone.
- Timing: the mark releases `settleTime('heavy', 0.1)` (0.39 s) before `cue('logo')`, so it reads as arrived on the downbeat. The words wipe for 0.5 s from 0.05 s before it.
- Clear space: `LG.clear` is the lockup plus one mark height on every side. Place the CTA and everything else outside it.
- Uniform scale and translation only, ending at exactly 1 and 0. Never rotate, recolour, stretch or add effects. To move the shapes of the mark themselves, trace vectors with tools/logo_vectors.py.

## 10. Lower third for overlays

Use it for YouTube overlays: a name and title over talking-head footage, rendered with alpha at 3840x2160 and 29.97.

Verified (render.py check + sheet), plus qa.py safezone, at 16x9-4k with alpha. The first and last frames have alpha extrema (0, 0).

```js
// Imports  motion.js: spring, P, E, cue | stage.js: el, css, Q, SAFE, U
// Boot     fonts: '900 italic 60px {display}', '600 36px {body}' | setup: setupLower(layers) | draw: drawLower(t)
// Cues     lt_in (at least one frame after 0), lt_out (the exit takes 0.4 s and ends at least four frames before the end)
// One scene, every name: render.py final --query "name=..." --query "title=..." --tag <slug>.
// The fallback is the longest pair, so tests size the plate for the worst case.
let LT;

function setupLower({ type }) {
  const name = Q.get('name') || 'Jane Doe', title = Q.get('title') || 'Communications Director';
  const root = el('div', { class: 'abs lt', style: { left: SAFE.x, top: SAFE.y + SAFE.h * 0.72 } }, type);
  const plate = el('div', { class: 'lt-plate' }, root);
  const bar = el('div', { class: 'lt-bar' }, root);
  const lines = [[name, 'lt-name', 60], [title, 'lt-title', 36]].map(([text, cls, px]) => {
    const m = el('div', { class: 'lt-mask', style: { fontSize: px * U } }, plate);   // house minimum: 48 / 30 px on 1080
    return el('span', { class: cls, text, 'data-key': 'lower-third' }, m);
  });
  LT = { root, plate, bar, lines };
}

function drawLower(t) {
  const tIn = cue('lt_in'), tOut = cue('lt_out');
  css(LT.root, { visibility: t >= tIn && t < tOut + 0.4 ? 'visible' : 'hidden',   // frames outside stay fully transparent
    opacity: 1 - P(t, tOut, 0.4, E.inOutCubic), transform: `translateX(${(spring(t - tOut, 'default') * 40 * U).toFixed(2)}px)` });
  css(LT.bar, { clipPath: `inset(${((1 - P(t, tIn, 0.3, E.outExpo)) * 100).toFixed(2)}% 0 0 0)` });          // grows up
  css(LT.plate, { clipPath: `inset(0 ${((1 - P(t, tIn + 0.06, 0.5, E.outExpo)) * 100).toFixed(2)}% 0 0)` });   // wipes right
  LT.lines.forEach((s, i) => {
    s.style.transform = `translateY(${((1 - spring(t - tIn - 0.12 - 0.1 * i, 'default')) * 1.3).toFixed(4)}em)`;
  });
}
```

```css
/* Contrast over footage comes from the plate, never a shadow or glow. No grain or vignette on overlays. */
.lt-plate { padding: calc(22px * var(--U)) calc(44px * var(--U)) calc(26px * var(--U)) calc(52px * var(--U));
  background: color-mix(in srgb, var(--c-bg, #1A1A1B) 88%, transparent); }
.lt-bar { position: absolute; left: 0; top: 0; bottom: 0; width: calc(12px * var(--U)); background: var(--c-accent, #009ACE); }
.lt-mask { overflow: hidden; padding-right: 0.2em; line-height: 1.2; }
.lt-mask > span { display: inline-block; white-space: nowrap; }
.lt-name { font-family: var(--f-display, system-ui), system-ui, sans-serif; font-weight: 900; font-style: italic; color: var(--c-text, #fff); }
.lt-title { font-weight: 600; color: color-mix(in srgb, var(--c-text, #fff) 82%, transparent); }
html[data-alpha] #grain, html[data-alpha] #vignette { display: none; }
```

Knobs:
- Scaffold with `--alpha`. `lt_in` sits at least one frame after 0 (0.05 s), and the exit ends at least four frames before the end, so the edge frames' blur samples stay empty.
- Batch one render per person with `--query` and `--tag` (the comment in the code). A plain check uses the longest pair, so it sizes the plate for the worst case.
- Sizes: name 60 px and title 36 px on 1080 (120 and 72 at 4K), above the 48 and 30 px minimums.
- The plate, bg at 88%, carries contrast over footage. Never a drop shadow or glow.
- In about 0.6 s, hold 4 to 6 s, out in 0.4 s (playbooks/youtube-kit.md).

## 11. Bar chart that draws itself

Use it for Data Story proof: a handful of real values with one hero.

Verified (render.py check + sheet), plus qa.py safezone, in 16x9, 9x16 and 4x5.

```js
// Imports  motion.js: spring, stagger, P, E, cue, settleTime, SPRINGS | stage.js: el, css, pick, frameOf, SAFE, U, FPS
// Boot     fonts: '700 40px {body}' | setup: setupChart(layers) | draw: drawChart(t)
// Cues     chart_in (the baseline draws first; the bars follow)
// Real numbers only, each sourced in docs/sources.md. These are real: the engine's settle time per spring preset.
const CHART = {
  data: Object.keys(SPRINGS).map((name) => [name, settleTime(name)]),
  format: (v) => `${v.toFixed(2)} s`,
  at: { '9x16': { x: 0, y: 0.12, w: 1, h: 0.62 }, '4x5': { x: 0, y: 0.1, w: 1, h: 0.66 }, default: { x: 0.42, y: 0.1, w: 0.58, h: 0.66 } },
};
let CH;

function setupChart({ art, type }) {
  const L = pick(CHART.at), x0 = SAFE.x + SAFE.w * L.x, w = SAFE.w * L.w, h = SAFE.h * L.h, base = SAFE.y + SAFE.h * (L.y + L.h);
  const slot = w / CHART.data.length, bw = slot * 0.56, fs = 40 * U;
  const max = Math.max(...CHART.data.map(([, v]) => v));
  const axis = el('div', { class: 'abs chart-axis', style: { left: x0, top: base, width: w, height: 3 * U } }, art);
  const bars = CHART.data.map(([label, v], i) => {
    const x = x0 + i * slot + (slot - bw) / 2, box = { left: x0 + i * slot, width: slot, fontSize: fs };
    return {
      cat: el('div', { class: 'abs chart-cat', 'data-key': 'chart', text: label, style: { ...box, top: base + 20 * U } }, type),
      bar: el('div', { class: `abs chart-bar${v === max ? ' hero' : ''}`, style: { left: x, width: bw } }, art),   // the accent marks the hero only
      val: el('div', { class: 'abs chart-val', 'data-key': 'chart', style: box }, type),
      v, h: (v / max) * h,
    };
  });
  CH = { axis, bars, base, gap: fs * 1.45 };
}

function drawChart(t) {
  const t0 = cue('chart_in'), tf = frameOf(t) / FPS;   // labels read the frame's time: one number per frame
  css(CH.axis, { transform: `scaleX(${P(t, t0, 0.5, E.inOutCubic).toFixed(4)})` });
  CH.bars.forEach(({ cat, bar, val, v, h }, i) => {
    const tb = t0 + 0.35 + stagger(i, 0.06);
    cat.style.opacity = P(t, t0 + 0.1 * i, 0.3, E.outCubic).toFixed(3);   // labels ride in with the baseline
    const u = spring(t - tb, 'default');   // the bar and its count read one spring, so they always agree
    css(bar, { top: CH.base - u * h, height: u * h });
    css(val, { top: CH.base - u * h - CH.gap, opacity: P(t, tb + 0.12, 0.18, E.outCubic) });   // in once the bar slows: no smeared digits
    val.textContent = CHART.format(v * spring(tf - tb, 'default'));
  });
}
```

```css
.chart-axis { transform-origin: 0 50%; background: color-mix(in srgb, var(--c-text, #fff) 40%, transparent); }
.chart-bar { border-radius: calc(6px * var(--U)) calc(6px * var(--U)) 0 0; background: color-mix(in srgb, var(--c-text, #fff) 22%, var(--c-bg, #1A1A1B)); }
.chart-bar.hero { background: var(--c-accent, #009ACE); }
/* Hanken Grotesk figures are tabular and lining by default, so the count never jitters. */
.chart-val, .chart-cat { text-align: center; line-height: 1; white-space: nowrap; font-weight: 700; font-variant-numeric: tabular-nums; }
.chart-cat { font-weight: 600; color: color-mix(in srgb, var(--c-text, #fff) 75%, transparent); }
```

Knobs:
- `CHART.data` and `format`. The tallest bar takes the accent; pick a different hero by name when the story needs it.
- The baseline draws first (a 0.5 s wipe), then the bars, 0.35 s later and 60 ms apart, on default.
- Values fade in 0.12 s after their bar starts, once it slows. A number moving at full speed smears into stacked copies under motion blur.
- Each value counts on the same spring as its bar, stepped per frame.
- Real numbers only, each sourced in docs/sources.md, and example data labelled as an example. The demo values are the engine's own settle times.

## 12. Film grain and beat pulse

Use it for texture on any piece that isn't an overlay, plus one small accent locked to the music.

Verified (render.py check + sheet), plus qa.py safezone and determinism, in 16x9, 9x16 and 4x5, and checked under alpha at 4K.

```js
// Imports  motion.js: rng, hash1, pulse | stage.js: el, css, frameOf, ALPHA, BEATS, TL, W, H
// Boot     setup: setupGrain(layers); setupBeatPulse(accentEl) | draw: drawGrain(t); drawBeatPulse(t)
// Cues     none: the pulse reads BEATS (timeline grid or bpm)
const GRAIN = { plates: 4, size: 512, amp: 70, seed: 91 };   // amp: half-range in levels (sd is about amp / 2)
let GR, BP;

// Once #camera has a transform, overlay grain blends only with what sits under it inside the camera,
// so the background plate lives in #art. Over a transparent #art the grain is a grey veil.
function setupGrain({ art, grain }) {
  art.prepend(el('div', { class: 'plate' }));   // first child: under everything else in #art
  const g = grain.getContext('2d'), n = GRAIN.size;
  const plates = Array.from({ length: GRAIN.plates }, (_, k) => {
    const c = el('canvas', { width: n, height: n }), cx = c.getContext('2d'), img = cx.createImageData(n, n), r = rng(GRAIN.seed + k);
    for (let p = 0; p < img.data.length; p += 4) {
      img.data[p] = img.data[p + 1] = img.data[p + 2] = 128 + (r() + r() + r() - 1.5) * GRAIN.amp;   // close to gaussian
      img.data[p + 3] = 255;
    }
    cx.putImageData(img, 0, 0);
    return g.createPattern(c, 'repeat');
  });
  GR = { g, plates };
}

function drawGrain(t) {
  if (ALPHA) return;   // overlays carry no grain
  const f = frameOf(t), { g, plates } = GR, n = GRAIN.size;   // one plate and offset per frame: all sub-samples agree
  const ox = Math.floor(hash1(f, 5) * n), oy = Math.floor(hash1(f, 6) * n);
  g.setTransform(1, 0, 0, 1, -ox, -oy);
  g.fillStyle = plates[Math.floor(hash1(f, 7) * plates.length)];
  g.fillRect(ox, oy, W, H);
}

// A beat accent: one small element bumps on every beat, harder on downbeats. Scale only: no flashes.
function setupBeatPulse(target) {
  const per = TL.beats_per_bar ?? 4, step = 60 / TL.bpm, off = TL.beat_offset || 0;
  const downs = TL.grid.downbeats.length ? TL.grid.downbeats   // filled by beats.py analyze --write
    : BEATS.filter((b) => ((Math.round((b - off) / step) % per) + per) % per === 0);
  BP = { target, downs };
}

function drawBeatPulse(t) {
  const k = 0.2 * pulse(t, BEATS, 9) + 0.35 * pulse(t, BP.downs, 6);
  css(BP.target, { transform: `scale(${(1 + k).toFixed(4)})` });
}
```

```css
/* inset -4%: camera pushes never show the plate's edge. Overlays drop plate and grain. */
.plate { position: absolute; inset: -4%; background: var(--c-bg, #1A1A1B); }
#grain { mix-blend-mode: overlay; opacity: 0.16; }
html[data-alpha] .plate, html[data-alpha] #grain { display: none; }
```

Knobs:
- `amp` 70 gives plates a standard deviation near 35 levels. At overlay opacity 0.16 on a dark canvas that measured 1.1 levels: felt, not seen. Light canvases show far more; judge on a full-size still.
- Four plates of 512 px. Each frame picks a plate and an offset from `frameOf`, so every sub-sample of a frame agrees.
- Keep the plate. Once `#camera` has any transform, a transparent `#art` turns the grain into a grey veil (measured: the background lifted from 27 to 42 levels).
- The pulse weighs 0.2 on beats and 0.35 on downbeats, decaying at 9 and 6. Scale only, never brightness, so it can't count as a flash.
- Hero loops: grain bloats web files (playbooks/loop.md). In a loop `frameOf` wraps, so the grain loops too.

## 13. Hold and glide across one world

Use it when a piece travels between places in one world: the steps of a process, three promises, a page and then its detail. The camera holds each framing and glides to the next, landing on its cue.

Verified (render.py check + sheet + strips through both glides), plus qa.py text and lint, in 4x5 and 9x16. qa.py safezone SKIPs by design: the words leave the frame mid-glide, so none carries data-key.

```js
// Imports  camera.js: glide, applyCamera, parallax, screenLock | motion.js: noise1, hash1 | stage.js: el, css, SAFE, U, W, H, LAYERS
// Boot     fonts: '900 italic 100px {display}' | setup: setupGlide(layers) | draw: drawGlide(t)
// Cues     shot1, shot2
const GLIDE = { words: ['Welcome.', 'Grow.', 'Serve.'], top: 0.42, size: 150, grid: [12, 4], dot: 28, clear: 48, depth: 0.45 };
let GL;

// One world three frames wide; each panel is a full frame laid side by side. The words leave the frame
// mid-glide on purpose, so they carry no data-key (qa.py safezone SKIPs); qa.py text still checks them at rest.
// Each word is centred in its panel, so the last shot's zoom grows it about its own centre.
function setupGlide({ art, type }) {
  const shots = [{ at: -1, x: W / 2, y: H / 2 }, { at: 'shot1', x: W * 1.5, y: H / 2 }, { at: 'shot2', x: W * 2.5, y: H / 2, zoom: 1.08 }];
  const y0 = SAFE.y + SAFE.h * GLIDE.top, size = GLIDE.size * U;
  GLIDE.words.forEach((word, i) => el('div', { class: 'abs glide-word', text: word,
    style: { left: i * W + SAFE.x, top: y0, width: SAFE.w, fontSize: size } }, type));
  // A jittered grid across the 3:1 world (hash1: the same scatter on every worker). No dot sits in the band around
  // a word where its shot lands; the field has shifted by its parallax by then, so each band moves with it.
  const [cols, rows] = GLIDE.grid, cw = (W * 3) / cols, ch = H / rows, r = (GLIDE.dot / 2) * U, pad = GLIDE.clear * U;
  const bands = shots.map((s, i) => {
    const dx = parallax(s, GLIDE.depth, W, H).dx;
    return { x0: i * W + SAFE.x - dx, x1: i * W + SAFE.x + SAFE.w - dx };
  });
  const far = el('div', { class: 'abs glide-far', style: { left: 0, top: 0, width: W * 3, height: H } }, art);
  for (let k = 0; k < cols * rows; k++) {
    const x = ((k % cols) + 0.15 + 0.7 * hash1(k, 11)) * cw, y = (Math.floor(k / cols) + 0.15 + 0.7 * hash1(k, 12)) * ch;
    const nearWord = y > y0 - pad - r && y < y0 + size * 1.25 + pad + r && bands.some((b) => x > b.x0 - pad - r && x < b.x1 + pad + r);
    if (!nearWord) el('div', { class: 'abs glide-dot', style: { left: x - r, top: y - r, width: 2 * r, height: 2 * r } }, far);
  }
  GL = { far, shots };
}

function drawGlide(t) {
  const cam = glide(t, GL.shots, { spring: 'heavy' });
  cam.x += 3 * U * noise1(t * 0.2, 31);   // life keyed to global t, never to the shot
  applyCamera(LAYERS.camera, cam, W, H);
  css(LAYERS.grain, { transformOrigin: '0 0', transform: screenLock(cam, W, H) });   // #grain rides #camera: pin it to the frame
  const p = parallax(cam, GLIDE.depth, W, H);   // the dot field sits further away: it slides less
  css(GL.far, { transform: `translate(${p.dx.toFixed(2)}px, ${p.dy.toFixed(2)}px)` });
}
```

```css
.glide-far { pointer-events: none; }
.glide-dot { border-radius: 50%; background: var(--c-accent, #009ACE); opacity: .35; }
.glide-word { font-family: var(--f-display); font-weight: 900; font-style: italic; color: var(--c-text, #fff); white-space: nowrap; text-align: center; }
```

Knobs:
- `GL.shots`: one framing per cue, in world px. `at: -1` holds from before frame 0. Zoom glides in log space, so the last shot's 1.08 reads as a slow push.
- The spring sets the lead. `glide` releases each move at `cue - (settleTime(p, 0.01) + 0.001)` and lands it within 1% on the cue: heavy leads 0.66 s, gentle 0.86 s. Cues closer together than the lead merge into one gesture (camera.md, rule 3).
- Life is 3 px of `noise1` drift on global t. Keyed to the shot index, it would restart at every glide and read as shake.
- `GLIDE.depth` 0.45: the dot field slides 45% as far as the words. Depth 1 rides the camera plane; depth 0 stays fixed to the frame.
- `screenLock(cam, W, H)` pins #grain to the frame. Without it the grain canvas pans away with the world on a glide and magnifies on a zoom.
- Each word is centred in its panel, so the zoom grows it about its own centre. Left-aligned on the safe edge, the last word would sit 15 px from the frame edge at 1.08.
- Art covers every framing the camera visits: the far field is three frames wide, and its parallax shift still covers the last shot.
- The dots sit on a 12 x 4 jittered grid (`hash1`, so every worker places them alike). None falls in the band around a word where its shot lands: each band is offset by the field's parallax at that shot, so no dot sits behind a resting word.

## 14. Whip pan with a cut at peak velocity

Use it for a hard jump between two places or two states at Meta-ad energy: before and after, the problem and the answer. A whip is camera level 4, so never in church rooms.

Verified (render.py check + sheet + strip through the cut + motion-blurred stills of frames 75 to 82), plus qa.py text and lint, in 4x5 and 9x16. qa.py safezone SKIPs by design (the header says why).

```js
// Imports  motion.js: spring, velocity, smear, cue | stage.js: el, css, SAFE, U, W, H
// Boot     fonts: '900 italic 100px {display}' | setup: setupWhip(layers) | draw: drawWhip(t)
// Cues     whip, on a beat (the cut sits 0.053 s later, at snappy's peak velocity: list it in timeline.cuts
//          and in timeline qa.sync.off_grid_ok, or qa.py sync fails it as 53 ms off the grid)
// No data-key: both words whip off-frame by design, so qa.py safezone SKIPs. qa.py text still checks them at rest.
// travel 1: B waits one frame to the right of A. At the cut snappy has covered 31% of it, so B's word is already
// in frame and moving at A's speed; further away, the first frame after the cut would be empty.
const WHIP = { travel: 1, peak: 0.053, bg: ['#F4EFE6', '#0F172A'] };
let WP;

function setupWhip({ type }) {
  // Each shot is one frame wide, so the backdrop behind them takes the live shot's colour: the bare stage never shows.
  const back = el('div', { class: 'abs', style: { left: 0, top: 0, width: W, height: H } }, type);
  const scene = (word, bg) => {
    const s = el('div', { class: 'abs whip-scene', style: { left: 0, top: 0, width: W, height: H, background: bg } }, type);
    el('div', { class: 'abs whip-word', text: word, style: { left: SAFE.x, top: SAFE.y + SAFE.h * 0.42, fontSize: 150 * U } }, s);
    return s;
  };
  WP = { back, a: scene('Before', WHIP.bg[0]), b: scene('After', WHIP.bg[1]) };
  WP.b.querySelector('.whip-word').style.color = '#FFFFFF';
}

const camX = (t) => WHIP.travel * W * spring(t - cue('whip'), 'snappy');

function drawWhip(t) {
  const cut = cue('whip') + WHIP.peak, x = camX(t), s = smear(velocity(camX, t), 0.0004, 0.6);
  // A leaves left; B arrives from the right already moving. The swap happens at peak velocity, inside the blur.
  // The stretch is anchored at the leading (left) edge, so the smear trails behind.
  const a = -x, b = WHIP.travel * W - x;
  WP.back.style.background = WHIP.bg[t < cut ? 0 : 1];
  css(WP.a, { visibility: t < cut ? 'visible' : 'hidden', transform: `translateX(${a.toFixed(1)}px) scaleX(${s.stretch.toFixed(4)})` });
  css(WP.b, { visibility: t >= cut ? 'visible' : 'hidden', transform: `translateX(${b.toFixed(1)}px) scaleX(${s.stretch.toFixed(4)})` });
}
```

```css
.whip-scene { transform-origin: 0% 50%; }   /* the leading edge: a leftward smear trails to the right */
.whip-word { font-family: var(--f-display); font-weight: 900; font-style: italic; color: var(--c-ink, #0F172A); white-space: nowrap; }
```

Knobs:
- The release sits on the beat and the cut comes `WHIP.peak` later, where snappy is fastest (0.077 s on default, 0.100 s on heavy; transitions.md). List the cut in `timeline.cuts`, so motion blur never blends the two shots, and in `qa.sync.off_grid_ok`: without it qa.py sync fails the cut as 53 ms off the grid.
- `travel` 1: B starts one frame to the right of A. At the cut snappy has covered 31% of the travel, so the first frame after the cut, rendered with motion blur, already shows B's word smearing in from the right. At 1.6 that frame was empty navy.
- `smear(v, 0.0004, 0.6)` reaches its cap at 1,500 px/s, so the stretch holds through the whole whip and fades as B lands.
- At full size the frames around the cut show the 8 sub-frames as separate copies about 18 px apart (peak speed about 8,800 px/s). For the final, raise `subframes` (motion-craft.md, section 8).
- The stretch is anchored at the leading edge (`transform-origin: 0% 50%`), so the smear trails the motion and B's word decelerates straight into place. Anchored at the centre, it threw the word past the frame edge for three frames after the landing.
- The backdrop takes the live shot's colour. Each shot is one frame wide, so without it the bare stage shows beside B while B is still arriving.
- For real shots, swap each scene's flat background and word for its content. The swap stays a hard visibility flip at the listed cut.

## 15. Rack focus with depth

Use it to move attention from one line to another without moving either: the welcome, then the call to action.

Verified (render.py check + sheet + strip through the rack), plus qa.py safezone, text and lint, in 4x5 and 9x16.

```js
// Imports  camera.js: rackFocus, parallax, glide, applyCamera | motion.js: cue | stage.js: el, css, SAFE, U, W, H, LAYERS
// Boot     fonts: '900 italic 100px {display}', '600 40px {body}' | setup: setupRack(layers) | draw: drawRack(t)
// Cues     rack, push
const RACK = { planes: [{ depth: 0.5, y: 0.18, text: 'Sunday 9:00 & 11:00', size: 44 }, { depth: 1.0, y: 0.45, text: 'You belong here.', size: 120 },
  { depth: 1.35, y: 0.78, text: 'Plan your visit', size: 56 }], blur: 7, fit: 0.86 };
let RF;

// Each plane is a sharp copy over a pre-blurred copy. Blur is set once, in setup, never animated.
// Planes fit RACK.fit of the safe width: the push and the near plane's parallax need the rest.
function setupRack({ type }) {
  RF = RACK.planes.map((p, i) => {
    const g = el('div', { class: 'abs rack-plane', style: { left: SAFE.x, top: SAFE.y + SAFE.h * p.y, fontSize: p.size * U } }, type);
    el('div', { class: 'rack-copy rack-soft', text: p.text, style: { filter: `blur(${RACK.blur * U}px)` } }, g);
    const sharp = el('div', { class: 'abs rack-copy', 'data-key': `plane${i}`, text: p.text, style: { left: 0, top: 0 } }, g);
    css(g, { fontSize: fitSize([sharp], p.size * U, SAFE.w * RACK.fit) });
    return { g, sharp, depth: p.depth };
  });
}

function drawRack(t) {
  // The push trucks left, so the left-aligned planes drift right (the near one most) and stay inside the safe rect.
  const cam = glide(t, [{ at: -1, x: W / 2, y: H / 2 }, { at: 'push', x: W / 2 - 60 * U, y: H / 2, zoom: 1.04 }], { spring: 'gentle' });
  applyCamera(LAYERS.camera, cam, W, H);
  const s = rackFocus(t, cue('rack'), 0.6, { from: 1, to: 2, count: 3 });
  RF.forEach((p, i) => {
    const o = parallax(cam, p.depth, W, H);
    css(p.g, { transform: `translate(${o.dx.toFixed(2)}px, ${o.dy.toFixed(2)}px)` });
    p.sharp.style.opacity = s[i].toFixed(3);
  });
}
```

```css
.rack-plane { color: var(--c-text, #fff); white-space: nowrap; }
.rack-plane:nth-child(2) { font-family: var(--f-display); font-weight: 900; font-style: italic; }
.rack-plane:not(:nth-child(2)) { font-family: var(--f-body); font-weight: 600; }
.rack-copy { white-space: nowrap; }
```

Knobs:
- `rackFocus(t, cue('rack'), 0.6, { from: 1, to: 2, count: 3 })`: 0.6 s is 18 frames, inside the 12 to 20 frame range. Plane 0 is never in focus; a soft far line still sets the depth.
- Each plane stacks a sharp copy over one copy pre-blurred at 7 px times U, set once in setup. Never animate `filter: blur` live (motion-craft.md).
- The soft copies need no `data-qa-ignore`: each box matches its sharp twin's, and qa.py text skips any pair where one box contains the other.
- Depths 0.5, 1.0 and 1.35. Under the push the near call to action slides most and the far line least.
- The push trucks 60 px left and zooms 1.04 on gentle, released after the rack ends, so the two never overlap. Trucked right, it took the left-aligned near plane 50 px off the frame's left edge (measured). Run each key rect through `keepOut` when you change the push.
- Planes fit 86% of the safe width (`RACK.fit`), which leaves room for the push and the parallax. At 120 px, "You belong here." measured 955 px, wider than the 950 px 9x16 safe rect.
- Church rooms: keep the rack and drop the push, or slow it to a push-in (camera level 2).

## 16. Kinetic type set: rise with smear, blur-resolve, colour sweep

Use it for a set of type moves on separate lines, each voiced for its weight: the black display line rises on heavy, the regular body line resolves on default, and an accent sweeps through a word.

Verified (render.py check + sheet + strips at the rise and the sweep), plus qa.py safezone, text and lint, in 4x5 and 9x16.

```js
// Imports  motion.js: spring, velocity, smear, P, E, back, clamp, cue | stage.js: el, css, SAFE, U
// Boot     fonts: '900 italic 100px {display}', '400 40px {body}' | setup: setupKineticSet(layers) | draw: drawKineticSet(t)
// Cues     rise, resolve, sweep
const KS = { pop: back(0.05) };
let KN;

function setupKineticSet({ type }) {
  const at = (y) => ({ left: SAFE.x, top: SAFE.y + SAFE.h * y });
  const riseMask = el('div', { class: 'abs mask', style: { ...at(0.12), fontSize: 120 * U } }, type);
  const rise = el('div', { class: 'ks-display', 'data-key': 'rise', text: 'Rise with smear' }, riseMask);
  const res = el('div', { class: 'abs', style: { ...at(0.42), fontSize: 64 * U } }, type);
  const soft = el('div', { class: 'ks-body ks-soft', text: 'A blur that resolves', style: { filter: `blur(${10 * U}px)` }, 'data-qa-ignore': 'overlap contrast' }, res);
  const sharp = el('div', { class: 'abs ks-body', 'data-key': 'resolve', text: 'A blur that resolves', style: { left: 0, top: 0 } }, res);
  const sweep = el('div', { class: 'abs ks-display ks-sweep', 'data-key': 'sweep', 'data-qa-ignore': 'contrast', text: 'Colour sweep',
    style: { ...at(0.68), fontSize: 110 * U } }, type);   // color is transparent (background-clip text): judge it by eye
  KN = { rise, soft, sharp, sweep, d: 1.25 * 120 * U };
}

function drawKineticSet(t) {
  // Black display weight is mass: heavy spring. The scaleY stretch follows the rise's own speed.
  const y = (tt) => (1 - spring(tt - cue('rise'), 'heavy')) * KN.d, st = smear(velocity(y, t), 0.0006, 0.25).stretch;
  css(KN.rise, { transform: `translateY(${y(t).toFixed(2)}px) scaleY(${st.toFixed(4)})`, transformOrigin: '0% 100%' });
  // Blur-resolve: the soft copy fades out while the sharp copy fades in from 1.04 to 1.00 (Regular weight: default spring).
  const u = spring(t - cue('resolve'), 'default');
  KN.soft.style.opacity = (clamp((t - cue('resolve') + 0.3) / 0.3) * (1 - u)).toFixed(3);
  css(KN.sharp, { opacity: u.toFixed(3), transform: `scale(${(1.04 - 0.04 * u).toFixed(4)})`, transformOrigin: '0% 50%' });
  // Colour sweep inside the line: the accent half of a 200%-wide gradient slides across, with a small pop.
  const p = P(t, cue('sweep'), 0.7, E.inOutCubic);
  css(KN.sweep, { backgroundPosition: `${(100 - 100 * p).toFixed(2)}% 0`, transform: `scale(${(0.96 + 0.04 * KS.pop(clamp((t - cue('sweep')) / 0.4))).toFixed(4)})` });
}
```

```css
/* Plus .mask from recipe 1. */
.ks-display { font-family: var(--f-display); font-weight: 900; font-style: italic; color: var(--c-text, #fff); white-space: nowrap; }
.ks-body { font-family: var(--f-body); font-weight: 400; color: var(--c-text, #fff); white-space: nowrap; }
.ks-sweep { background: linear-gradient(90deg, var(--c-accent, #009ACE) 50%, var(--c-text, #fff) 50%); background-size: 200% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent; transform-origin: 0% 50%; }
```

Knobs:
- Rise: the line travels 1.25 em up through a `.mask` (recipe 1's CSS). The scaleY smear reads the rise's own velocity, `smear(v, 0.0006, 0.25)`, anchored at the baseline: it stretches upward while fast and settles to 1.
- Blur-resolve: the soft copy fades in over the 0.3 s before `resolve`, then hands over to the sharp copy, which scales from 1.04 to 1.00 on default. The soft copy carries `data-qa-ignore="overlap contrast"`: a blurred twin under the sharp line is intended.
- Colour sweep: a 200%-wide gradient clipped to the text slides from the text colour to the accent over 0.7 s on `E.inOutCubic`, while the scale eases from 0.96 to 1 on `back(0.05)` for a small pop. The stop is hard at 50%, so the line shows two flat colours and a moving edge, never a blend: the accent stays out of visible gradients (brand rule).
- The sweep's fill is transparent, so qa.py text can't measure its contrast (`data-qa-ignore="contrast"`). Check it by eye on a still.
- Recipe 2 already owns `setupKinetic` and `drawKinetic`, so this set uses `setupKineticSet` and `drawKineticSet`.

## 17. Shared element with a ghost of its start state

Use it when a card becomes the next screen: a tab that opens into its page, a sermon card that opens into the player.

Verified (render.py check + sheet + strip through the open), plus qa.py safezone, text and lint, in 4x5 and 9x16.

```js
// Imports  motion.js: spring, lerp, scaleLerp, clamp, cue | stage.js: el, css, SAFE, U
// Boot     fonts: '700 40px {body}' | setup: setupShared(layers) | draw: drawShared(t)
// Cues     open
let SH;

// Three cards; the middle one travels to become the workspace. A dashed ghost holds its start rect and fades.
// The workspace opens above the row, never over the start slot, or the travelling card would hide its own ghost.
function setupShared({ type }) {
  const gap = 24 * U, cw = (SAFE.w - 2 * gap) / 3, ch = cw * 1.25, y = SAFE.y + SAFE.h * 0.5;
  const cards = [0, 1, 2].map((i) => el('div', { class: 'abs sh-card', style: { left: SAFE.x + i * (cw + gap), top: y, width: cw, height: ch } }, type));
  const ghost = el('div', { class: 'abs sh-ghost', style: { left: SAFE.x + cw + gap, top: y, width: cw, height: ch } }, type);
  const label = el('div', { class: 'abs sh-label', 'data-key': 'label', text: 'Sermons', style: { fontSize: 34 * U } }, cards[1]);
  SH = { cards, ghost, label, from: { x: SAFE.x + cw + gap, y, w: cw, h: ch }, to: { x: SAFE.x, y: SAFE.y, w: SAFE.w, h: SAFE.h * 0.46 } };
  cards[1].style.zIndex = 2;
}

function drawShared(t) {
  const u = spring(t - cue('open'), 'heavy'), f = SH.from, g = SH.to;
  const w = scaleLerp(f.w, g.w, u), h = scaleLerp(f.h, g.h, u);   // size grows geometrically: even-feeling growth
  css(SH.cards[1], { left: lerp(f.x, g.x, u), top: lerp(f.y, g.y, u), width: w, height: h });
  SH.ghost.style.opacity = (0.6 * clamp((t - cue('open')) / 0.15) * (1 - clamp((t - cue('open') - 0.5) / 0.5))).toFixed(3);
  [0, 2].forEach((i) => { SH.cards[i].style.opacity = (1 - 0.7 * u).toFixed(3); });   // the others wait, dimmed
}
```

```css
.sh-card { background: #FFFFFF; border-radius: calc(28px * var(--U)); box-shadow: 0 calc(8px * var(--U)) calc(24px * var(--U)) rgba(15, 23, 42, .12); overflow: hidden; }
.sh-ghost { border: calc(3px * var(--U)) dashed var(--c-accent, #009ACE); border-radius: calc(28px * var(--U)); opacity: 0; }
.sh-label { left: calc(24px * var(--U)); top: calc(20px * var(--U)); font-family: var(--f-body); font-weight: 700; color: var(--c-ink, #0F172A); }
```

Knobs:
- One heavy spring drives position and size, so the card travels as one object. Position lerps; width and height use `scaleLerp`, so the growth feels even.
- The ghost, a dashed accent outline at 0.6 opacity, holds the start rect: in over 0.15 s, out from 0.5 to 1.0 s after `open`. It shows where the card came from.
- The workspace opens above the row. Opened over its own start slot, the card hid its ghost for the whole move.
- The other cards dim to 30% and wait. `zIndex` 2 keeps the travelling card above them.
- Radius, border and shadow scale with `--U` in the CSS, so 4K matches 1080.

## 18. GSAP lane: SplitText, DrawSVG and MotionPath

Use it when a move needs a GSAP plugin: per-character type, a stroke that draws itself, a dot that rides a path. Everything else stays on motion.js springs.

Verified (render.py check + sheet + strips at the split and the draw), plus qa.py safezone, text, lint and determinism (`--t` with 0, 0.1 and 0.55, before the first start), in 4x5 and 9x16.

```js
// Imports  gsap_lane.js: lane, SplitText | motion.js: cue | stage.js: el, SAFE, U
// Boot     fonts: '900 italic 100px {display}' | setup: setupGsap(layers) | draw: drawGsap(t)
// Cues     split, draw
let GS;

// SplitText chars, a DrawSVG stroke and a dot on a MotionPath, all on the lane's paused root, seeked by t.
function setupGsap({ type }) {
  const line = el('div', { class: 'abs gs-line', 'data-key': 'line', text: 'Letters on a lane',
    style: { left: SAFE.x, top: SAFE.y + SAFE.h * 0.2, fontSize: 110 * U } }, type);
  const svg = el('svg:svg', { class: 'abs', width: SAFE.w, height: SAFE.h * 0.3, viewBox: '0 0 1000 300',
    style: { left: SAFE.x, top: SAFE.y + SAFE.h * 0.5 } }, type);
  // CSS variables only resolve in style, never in SVG presentation attributes.
  const path = el('svg:path', { d: 'M20 260 C 250 20, 750 20, 980 260', style: { fill: 'none', stroke: 'var(--c-accent, #009ACE)', strokeWidth: '14', strokeLinecap: 'round' } }, svg);
  const dot = el('svg:circle', { r: 18, style: { fill: 'var(--c-text, #fff)' } }, svg);
  GS = lane();
  const split = SplitText.create(line, { type: 'chars', autoSplit: false });
  // Entrances keep the default immediateRender, so every worker shows the from-state before each start.
  GS.tl.fromTo(split.chars, { yPercent: 110, opacity: 0 }, { yPercent: 0, opacity: 1, duration: 0.55, ease: 'expo.out', stagger: 0.035 }, cue('split'));
  GS.tl.fromTo(path, { drawSVG: '0%' }, { drawSVG: '100%', duration: 1.1, ease: 'power2.inOut' }, cue('draw'));
  GS.tl.fromTo(dot, { opacity: 0 }, { opacity: 1, duration: 0.2 }, cue('draw'));
  // Path motion computes its own start: to() with immediateRender: true parks the dot at the path start.
  GS.tl.to(dot, { duration: 1.1, ease: 'power2.inOut', motionPath: { path, align: path, alignOrigin: [0.5, 0.5] }, immediateRender: true }, cue('draw'));
}

function drawGsap(t) { GS.seek(t); }
```

```css
.gs-line { font-family: var(--f-display); font-weight: 900; font-style: italic; color: var(--c-text, #fff); white-space: nowrap; }
```

Knobs:
- One `lane()` per scene: a paused root timeline, built once in setup and seeked by t. Every tween goes on `GS.tl`. A tween on GSAP's global timeline fails `render.py check`, and qa.py lint fails it too.
- Entrances use `fromTo` with the default immediateRender, so every worker shows the from-state before the start. `immediateRender: false` goes only on a later tween of the same target and property.
- Path motion uses `to(dot, { motionPath, immediateRender: true })`, which parks the dot at the path start. Its fade is a separate opacity `fromTo` at the same position.
- Never hide an entrance with `tl.set(..., 0)`: seek(0) does not render a zero-duration child at 0.
- The characters stagger 35 ms on `expo.out`. The stroke draws over 1.1 s on `power2.inOut`, and the dot rides the same duration and ease, so it leads the stroke's tip.
- SplitText runs once, with `autoSplit: false`. Character spans break kerning: this line has no tight pairs (checked on a full-size still), but for pairs like AV, To and Ty keep character reveals to tracked caps (motion-craft.md).
- SVG colours go in `style`: CSS variables never resolve in presentation attributes.
- Run `qa.py determinism --t` with 0 and a frame before the first start.

## 19. Lottie icon trio

Use it for an illustration or icon move that would take hours in code: a check that draws itself, an icon set, a simple character. Type, UI and brand marks stay code (recipes 1 to 18), and the logo is always the real file (recipe 9).

Verified on the round tiles (render.py check + sheet + strips across each of the three cues + stills before the first cue, mid-entrance and on the hold), plus qa.py safezone, text, lint and determinism (`--t` with 0, 0.45, 0.6, 0.8, 1.25, 1.95 and 3.0, re-run after the tiles went round), in 4x5 and 9x16.

```js
// Imports  lottie_lane.js: lottie | motion.js: cue, spring | stage.js: el, css, SAFE, U
// Boot     setup: await setupTrio(layers) | draw: drawTrio(t)
// Cues     icon1, icon2, icon3
let TR;

// Three recoloured Lotties enter on three cues. Each tile lands on a spring (things with mass get springs), then its
// Lottie draws itself on inside and holds its last frame. Never call play(): the lane parks every frame.
async function setupTrio({ art }) {
  const icons = [
    { src: 'assets/lottie/check.json', cue: 'icon1' },
    { src: 'assets/lottie/dot.json', cue: 'icon2', speed: 2 },   // its 2 s inflate in 1 s, in rhythm with the others
    { src: 'assets/lottie/ring.json', cue: 'icon3' },
  ];
  const size = 240 * U, gap = 56 * U, x0 = SAFE.x + (SAFE.w - (3 * size + 2 * gap)) / 2, y = SAFE.y + SAFE.h * 0.38;
  TR = [];
  for (const [i, ic] of icons.entries()) {
    const tile = el('div', { class: 'abs trio', 'data-key': ic.cue, style: { left: x0 + i * (size + gap), top: y, width: size, height: size } }, art);
    // Await every lottie() in setup: an un-awaited one fails render.py check. The Lottie starts 0.2 s after its
    // tile's cue, as the tile comes to rest (snappy settles in about 0.21 s); 'hide' keeps it hidden until then.
    await lottie(tile, ic.src, { at: cue(ic.cue) + 0.2, speed: ic.speed ?? 1, w: 0.75 * size, h: 0.75 * size, hold: { before: 'hide' } });
    TR.push({ tile, at: cue(ic.cue) });
  }
}

// No alpha fade: a light tile fading over the dark canvas shows grey frames. Hidden until its cue, then it rises.
function drawTrio(t) {
  for (const { tile, at } of TR) {
    const s = spring(t - at, 'snappy');
    css(tile, { visibility: t < at ? 'hidden' : 'visible', transform: `translateY(${((1 - s) * 40 * U).toFixed(2)}px) scale(${(0.86 + 0.14 * s).toFixed(4)})` });
  }
}
```

```css
.trio { display: flex; align-items: center; justify-content: center; transform-origin: 50% 70%;
  background: var(--c-warm_white, #FFFDFA); border-radius: 50%; }
```

Knobs:
- `at`: the second the segment starts. Each Lottie's `at` is its tile's cue + 0.2 s: the Lottie starts as its tile comes to rest (snappy settles in about 0.21 s), so the container move and the Lottie entrance never stack.
- `speed`: a multiplier on the file's own frame rate. The dot plays at `speed: 2`, so its 2 s inflate takes 1 s, in rhythm with the 0.8 s check and the 1 s ring.
- `segment: [in, out)` in file frames, half-open like the file's ip/op (default `[ip, op]`). One pass shows `in` to `out - 1`, so check.json's `[0, 46)` ends on frame 45. Play part of a file with a narrower segment.
- `hold: { before, after }`: `'first'` parks on `in`, `'last'` on `out - 1`, `'hide'` hides the Lottie. The defaults are `'first'` and `'last'`. Here `before` is `'hide'`, so each tile lands empty and its Lottie appears on its first drawn frame.
- `loop`: `true` repeats with a period of `out - in` frames, so a seamless loop never shows one picture twice. A number plays that many passes, then holds `after`.
- `fit`: `'contain'` (default) letterboxes the file in its `w` by `h` box, `'cover'` fills the box and crops. `w` and `h` default to the file's own size. Here each Lottie fills 75% of its 240 px tile.
- The tile is a circle and lands on snappy: a 40 px rise and scale 0.86 to 1, from a `transform-origin` low in the tile. It is hidden until its cue (visibility on the tile, which the Lottie inherits) and appears at full opacity. No alpha fade: a light tile fading over the dark canvas shows grey frames.

Traps:
- Never call `play()`, `loadAnimation()` or `autoplay: true`, and never give an element the class `lottie` or `bodymovin`: each one runs the player on the wall clock. qa.py lint fails all four in scene.js, and render.py check fails a scene where one runs. The lane parks every frame from seek(t).
- Recolour on import. `python capture.py lottie <file or URL> --map "#hex=token,..." --author ... --licence ...` maps every colour to a brand token and saves the file in assets/lottie/. A raw LottieFiles palette never ships. Map each Lottie colour to the piece's own palette (its accent, ink, paper); never borrow a service accent (grant, seo, social) as a generic warm colour. These three are the in-repo test Lotties, recoloured: check to `ink`, dot to `accent`, ring to `accent_deep`.
- Log the licence. capture.py appends the source, author and licence to docs/sources.md, and qa.py lint WARNs about a Lottie the log doesn't name or that says licence unknown. make.py logs these test assets as own work when it copies them.
- Await `lottie()` inside setup: an un-awaited call fails render.py check.
- Animate a parent, never the Lottie's own box: the lane writes that box's visibility on every seek. To hide a Lottie, hide a parent.
- In a Meta ad, avoid checkbox imagery: a check never sits in a square box unless intake confirms against Meta's current policy that it is fine (styles.md, Native UI). Keep the tiles round, or drop the tile.
- `ink` disappears on the dark canvas, so these icons sit on round warm-white tiles. On a light canvas, drop the tile and spring the Lottie's parent. Check every recoloured Lottie against its surface on a still.
