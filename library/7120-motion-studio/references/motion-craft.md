# Motion craft

How to make motion feel expensive in this engine. house-rules.md holds the render contract and the banned looks. This file is the craft: springs, timing, type, transitions, camera, layout, blur, loops, texture, canvas work, the GSAP lane and Lottie.

Every snippet uses the lib/ modules as shipped (motion.js, stage.js, camera.js, gsap_lane.js). If you need a helper that is not listed here, write it in scene.js as a pure function of t. Never assume an API exists.

## The toolbox

| Import | Returns | Use for |
|---|---|---|
| `spring(t, p)` | 0 to 1 from release at t = 0 (may overshoot) | anything with mass that moves, scales, rotates or resizes |
| `springV(t, p)` | velocity of `spring`, units per second | loop seams, whip cut timing |
| `settleTime(p, tol = 0.02)` | seconds until it stays within tol | planning holds and loop seams |
| `track(t, keys, p)` | a value with several targets; `keys = [[time, value], ...]` | cursors, container sizes, camera, anything retargeted |
| `edges(t, stops, lead = 'snappy', trail = 'default')` | `{ lo, hi }` | stretchy pills, highlight bars, progress heads |
| `swapAlpha(t, tIn, tOut, opts)` | 0 to 1 | text inside a morphing container |
| `pulse(t, times, decay = 8)` | 1 at each hit, decaying | beat accents, light flickers, meter hits |
| `P(t, start, dur, ease)` with `E.*` | eased 0 to 1 | fades, wipes, colour, blur amount, stroke draw-on; exits and travel between rests by role (Easing roles, section 2) |
| `stagger(i, step, jitter = 0, seed = 1)` | start offset for item i | groups |
| `noise1(x, seed)` | smooth noise in [-1, 1] | drift, handheld life, wobble |
| `hash1(n, seed)` | stateless value in [0, 1) | per-index constants, per-frame grain choice |
| `rng(seed)` | seeded generator | constants drawn once at load |
| `loopT(t, dur)` | t wrapped into [0, dur) | loops |
| `beatTime(n)`, `barTime(n)`, `cue(name)` | seconds from timeline.json | every time in the scene |
| `voLine(id)`, `voWord(id, n)` | a voice line `{start, end, words}`, or word n of it `{w, start, end}` (n from 1), from timeline.vo | motion synced to the voice (Word-synced motion, below) |
| `clamp`, `lerp`, `invlerp`, `remap`, `within` | arithmetic | |
| `back(o)`, `elastic(period, amp)`, `bezier(x1, y1, x2, y2)`, `E.outBack`, `E.inOutBack`; `springBy({ duration, bounce })` (motion.js) | an ease of u, for `P`; springBy gives a `{ k, d }` spring | emphasis pops under 9% overshoot (elastic in playful pieces only), curves measured from a reference, springs set by how long they look (Easing roles, section 2) |
| `scaleLerp(a, b, u)`, `velocity(f, t)`, `smear(v)`, `timeWarp(t, pairs)` (motion.js) | a scale, units per second, `{ stretch, blur }`, a remapped time | zoom and scale steps, smear and whip blur, landing a hero moment on the drop |
| `glide`, `applyCamera`, `cameraTransform`, `screenLock`, `zoomAbout`, `parallax`, `dollyZoom`, `rackFocus`, `keepOut` (camera.js) | a framing `{ x, y, zoom, rot }`, its transform, layer offsets, per-plane sharpness, a zoomed rect | every camera move (camera.md) |
| `lane()`, `ease(name)`, `seededStagger(n, seed)`, `SplitText` and the GSAP plugins (gsap_lane.js) | a paused root timeline with `seek(t)`, a GSAP ease as a function of u, a shuffled order | SplitText, DrawSVG, MorphSVG and MotionPath work (section 12) |
| `lottie(parent, src, opts)`, `frameAt(t, item.opts)` (lottie_lane.js) | awaited in setup: a Lottie the lane parks on the frame t maps to; the frame and visibility at t, where `item` is what `lottie()` returned (the opts you passed have no frame rate, so they throw) | icons, illustrations and simple characters from LottieFiles (section 13, references/lottie.md) |

stage.js gives `boot({ setup, draw, fonts, images })`, `pick(table)`, `css(el, styles)`, `el(tag, props, parent)` (number styles become px; an `svg:` tag prefix makes SVG elements), `splitWords(node)`, `splitChars(node)`, `family(role)`, `frameOf(t)`, `keyRect(key, x, y, w, h)`, and the live bindings `TL`, `FMT`, `W`, `H`, `SAFE`, `U`, `FPS`, `BEATS`, `BRAND`, `IMG`, `LAYERS`, `Q`, `ALPHA`, `PLATE`, `DEBUG`. `boot()` sets the bindings, so read them inside `setup()` or `draw(t)`, never at module load. Build the DOM once in `setup(LAYERS)`, which runs after fonts and images load (so text measures true), and set every animated property inside `draw(t)`. references/recipes.md has nineteen tested moves built this way.

## 1. Springs

Anything that moves or scales rides a spring. Don't animate the position, scale, rotation, size or radius of a physical thing with a bare easing curve: a curve has no mass and reads as cheap. Easing (`P` with `E.*`) is for things that should not feel physical: opacity, clip and mask wipes, stroke draw-on, colour, blur amount, light intensity. Easing roles in section 2 covers the other cases where a spring is not the tool: exits, travel between rests, measured reference curves.

| Preset | k | d | zeta | Overshoot | Reads as arrived (90%) | Settles (2%) | Role |
|---|---|---|---|---|---|---|---|
| snappy | 400 | 34 | 0.85 | 0.6% | 0.16 s | 0.21 s | buttons, toggles, cursor presses, UI leading edges |
| default | 170 | 26 | 1.00 | none | 0.30 s | 0.45 s | cards, containers, short camera moves |
| heavy | 100 | 20 | 1.00 | none | 0.39 s | 0.58 s | big type, logo lockups, large objects, morph progress |
| gentle | 60 | 15.5 | 1.00 | none | 0.50 s | 0.75 s | church rooms, scripture, cinematic titles; `glide()` defaults to it |
| playful | 260 | 16 | 0.50 | 17% | 0.13 s | 0.50 s | mascots, stickers, celebration pops only |

zeta = d / (2 sqrt(k)). Pick by role, not by taste. Tiny overshoot on UI, none on type.

```js
// draw(t): a card rises 160 px on the default spring; its opacity is easing territory.
const t0 = cue('cards');
const u = spring(t - t0, 'default');
card.style.transform = `translateY(${lerp(160, 0, u).toFixed(2)}px)`;
card.style.opacity = P(t, t0, 0.25, E.outCubic).toFixed(3);
```

- Overshoot carries through `lerp`: playful pushes `lerp(a, b, u)` 17% of the travel past b. Never use it on type or on morph progress, where values past 1 distort the shape.
- Any `{ k, d }` object works wherever a preset name does. For a slow settle longer than gentle, use a critically damped spring: k = (5.83 / T)^2, d = 2 sqrt(k) settles in T seconds. T = 2.25 s gives `{ k: 6.72, d: 5.19 }`; `settleTime` confirms it.
- A value with more than one target uses `track`, never a restarted spring. Each change adds its own spring released at its own time, so motion stays continuous through retargets and frame 812 needs no history.
- `edges` runs the leading edge on snappy and the tail on default. On a 300 px move the pill is 84 px longer than rest 0.1 s after release and back to rest 0.7 s after.
- `pulse` is 1 on a hit and e^(-decay x dt) after. At decay 8 it is 0.135 after 0.25 s and 0.018 one beat (0.5 s at 120 BPM) later.

```js
// Cursor: x and y on different springs, so the path curves like a hand instead of a ruler.
const STOPS = [[-1, 540, 1500], [cue('tap1'), 300, 980], [cue('tap2'), 760, 1120]];
const cx = track(t, STOPS.map(([ts, x]) => [ts, x]), 'default');
const cy = track(t, STOPS.map(([ts, , y]) => [ts, y]), 'heavy');

// Tab pill that stretches toward its target, then the tail catches up. TAB_W: the pill's rest width.
const { lo, hi } = edges(t, [[-1, 40], [cue('tab2'), 300]]);
pill.style.left = `${lo.toFixed(2)}px`;
pill.style.width = `${(hi - lo + TAB_W).toFixed(2)}px`;

// Beat accent on downbeats. grid.downbeats is empty until beats.py analyze --write, so fall back to the bpm.
const bar = ((TL.beats_per_bar ?? 4) * 60) / TL.bpm;
const downs = TL.grid.downbeats.length ? TL.grid.downbeats
  : Array.from({ length: Math.ceil((TL.dur - TL.beat_offset) / bar) + 1 }, (_, n) => barTime(n));
glow.style.opacity = (0.22 + 0.7 * pulse(t, downs, 8)).toFixed(3);   // example lock glow levels from a 15 s ad
```

## 2. Timing

The beat grid is the clock. At 120 BPM a beat is 0.5 s, a bar 2 s and 8 bars 16 s. Read every time from timeline.json: `cue(name)`, `beatTime(n)`, `barTime(n)`, or `TL.grid.beats`, `TL.grid.downbeats` and `TL.grid.hits` once `beats.py analyze --write` has filled them. `beats.py snap --write` moves cues onto the grid.

| Event | Where it lands |
|---|---|
| Hard cut | on a beat, listed in `timeline.cuts` |
| New line, new card, state change | on a beat or half-beat |
| Big moment: logo, payoff number, title | on a downbeat |
| SFX transient | on the visual event it belongs to, ideally a measured hit |
| Items ticking with the music | sixteenths (0.125 s at 120 BPM) |

- Proven: in a 15 s ad the track was stretched from 120.25 to 120 BPM so bars land on 1.5 + 2k s. The ring spins up from 10.5, splits on the 11.0 beat, and the logo lands on the 11.5 s downbeat under the biggest impact and a bell chord.
- Decide whether the beat marks a start or a landing. Starts (cuts, pops, reveals) release on the beat. Landings (a lockup arriving, a number locking) release one "reads as arrived" earlier: a heavy lockup for the 11.5 downbeat releases at 11.11 s.
- `snap` moves cues, not cuts. After `beats.py snap --write`, copy any snapped cue that is a hard cut into `timeline.cuts`. In the scene, switch shots at `TL.cuts[i]`.

### Holds

house-rules.md sets the minimums. A hold starts when the entrance spring has settled within 2% and opacity is at least 0.95.

| Context | Minimum hold |
|---|---|
| Social ads | the larger of 2.0 s and 0.5 s + words / 3 |
| Church screens | the larger of 1.5 s and 0.5 s + words / 2.5; scripture and key cards 2.0-2.5 s |
| End cards | 2.5 s |
| YouTube lower thirds | 4-6 s |

```js
const holdAd = (words) => Math.max(2.0, 0.5 + words / 3);
const exitAt = cue('hook') + settleTime('heavy') + holdAd(7);   // a 7-word line can leave 3.42 s after release
```

Reading time, for in-scene supers and labels (cards follow the table above, and nothing here goes below it): at least 1.0 s for a short phrase, plus 0.25 s per word beyond three; at least 2.0 s for the final hook and the CTA. Rotated text adds hold x |angle| / 90.

A social hook builds in; it never opens on finished text. Release the eyebrow within 0.1 s and the headline words 70-90 ms apart, each on a heavy spring, so the last word settles by about 1.0-1.3 s (its release plus settleTime('heavy'), 0.58 s). The artifact or UI rises in with them. The Feed thumbnail comes from poster_t, a finished frame (1.5 s by default for a meta-ad). Opening on a finished headline is retired.

### Easing roles

Use a spring for anything with mass; use these eases when a spring is not the tool (fades, wipes, measured reference curves, travel between rests).

| Role | Curve | Notes |
|---|---|---|
| Landing (arrives and stops) | decelerate: a spring for anything with mass; `E.outExpo` or `E.outQuart` only for non-physical properties (opacity, colour, wipes) or a measured reference curve | most moves land on a spring |
| Leaving (exits frame or fades) | accelerate: `E.inCubic`, `E.inExpo` | runs about half the entrance time; a spring cannot accelerate, so exits take an ease |
| Travelling (moves between two rests) | `E.inOutCubic`, or a spring with a lead | camera glides, shared elements |
| Emphasis pop | `back(0.06)` to `back(0.08)` | keep overshoot under 9% outside playful pieces |
| Measured from a reference | `bezier(x1, y1, x2, y2)` | paste the curve the reference ad uses |
| Designed by feel | `springBy({ duration, bounce })` | bounce 0 = no overshoot |
| Scale and zoom | `scaleLerp(a, b, u)` | equal steps of u read as equal growth |

- Nothing grows from zero: arrive from 0.6-0.85 scale, or through a mask.
- The median move is about 10 frames at 30 fps. The slowest scene runs at least 3 times the fastest.
- Offset the first motion 0.1-0.3 s after a cut or a hold.
- Land a hero moment on the drop with `timeWarp(t, [[filmT, sceneT], ...])` instead of retiming every cue.

### Rhythm: fast, slow, fast

Contrast carries energy. A wall of same-speed moves reads as noise.

- A 15 s ad: four marker events in 1.2 s (0.30, 0.84, 1.25, 1.52), score rows ticking in on sixteenths from the 3.5 downbeat, about 3 s on the "fix first" cards (5.5 to 8.55), spin, split and lockup inside 1 s (10.5 to 11.5), then a 3.5 s end-card hold.
- Church series bumper (31 s): a 4 s opening card, 41 names igniting on an accelerating cadence (gaps shrink from 0.70 s to 0.06 s) into the title-word swell at 9.3 s, four cards of 2.4 to 2.85 s, then long holds. Calm, never empty.

### Anticipation

A big move reads stronger with a small counter-move first: a visible dip of 6-10% of the travel. Do it with `track`, never a curve.

| Move spring | Anticipation key | Lead before the go | Visible dip |
|---|---|---|---|
| snappy | -8% of travel | 0.15 s | 7.0% |
| default | -10% of travel | 0.20 s | 7.4% |
| heavy | -10% of travel | 0.25 s | 7.1% |

```js
const go = cue('cards_out'), D = x1 - x0;
const x = track(t, [[0, x0], [go - 0.2, x0 - 0.1 * D], [go, x1]], 'default');
```

Use it on the hero move of a beat, not on every move. Church pieces rarely need it.

### Overlap, stagger, follow-through, settle

| Group | Step | Source |
|---|---|---|
| Items in a grid or list | 30-60 ms, optional seeded jitter | course grid stagger: 30 ms plus up to 100 ms jitter |
| Lines of one headline | 70-80 ms | a 15 s ad |
| Rows ticking with the music | one sixteenth, 125 ms at 120 BPM | a 15 s ad |
| Characters of a tracked caps line | 18 ms | a scripture card |
| Hero word, centre-out | 100-110 ms per character from the centre | a bumper's title words |

- `stagger(i, 0.04)` gives 40 ms steps; `stagger(i, 0.04, 0.02, 7)` adds seeded jitter in [0, 0.02).
- Overlap motion, never reading. The next element may start moving before the last one settles. The next line to read waits until the current one has held its minimum.
- Follow-through: secondary parts settle after the lead. Put a card on default and its label on heavy, released 40 ms later. The label lands last and the card feels like it has mass.
- Settle before the next read: plan every exit from `settleTime(p)` plus the hold, never from a guess.

## 3. Animation principles, applied

- **Staging.** One focal point per moment. The moving thing wins the eye, so everything else holds still or drops in contrast. A sensible house direction: enter from the left or bottom, exit right or top, no bouncing or wobbling. Follow your brand kit's rule if it sets one.
- **One hero motion at a time.** One primary move per beat. A secondary move is smaller, lower in contrast, and starts after the hero reads as arrived.
- **Arcs for organic objects.** Hands, paper, a thrown sticker, a falling leaf travel on arcs: drive x and y with different springs, or drive an angle with `spring` and place the object with cos and sin. UI moves in straight lines.
- **Secondary action.** It supports the hero. In one ad the giant background gauge fills with the ring's value, the brand texture drifts at 2.8% opacity, and a shock ring expands at the split. None of it competes.
- **Exaggeration, sparingly.** One exaggerated moment per piece. One ad saved its 720-degree spin and 1.12x swell for the 1 s before the logo. Scale changes on type and buttons stay small: 0.94 to 1.0 on its CTA pill, 1.05 to 1.0 on a church bumper's card words.
- **Solid volume, consistent light.** One light direction per piece; shadows fall one way and belong only to physical objects (a phone, paper, a card lifted off a page), never to UI chrome. One perspective per object: a phone mock-up sat in `perspective(2600px)` with rotations easing from (7, -9, 1.2) degrees toward (3, -3, 0.4) while it scaled 1.00 to 1.07 over 2.6 s.
- **Appeal.** Clear silhouettes, real content, generous negative space, nothing jittering. Mass and settle are what read as expensive.

## 4. Kinetic typography

### Mask-slide reveals

A line rides up inside an `overflow: hidden` wrapper with class `mask`. KEY_RECTS clips data-key rects by `.mask` ancestors, so safe-zone QA sees only the revealed part. Italic overhang and descenders clip unless the mask is padded: `.24em` on the right (and left when centred) and `.18em` at the bottom. A heavy italic display face needed it in one ad.

```css
.mask { position: absolute; overflow: hidden; padding: 0 .24em .18em 0; }
.mask.center { padding: 0 .24em .18em .24em; text-align: center; }
.mask > span { display: inline-block; white-space: nowrap; }
.display { font-family: var(--f-display); font-weight: 900; font-style: italic; }  /* brand display */
```

```js
let lines;
function setupTitle({ type }) {                           // from boot's setup: type is the #type layer (section 6)
  lines = ['See your', 'church’s score.'].map((text, i) => {
    const m = el('div', { class: 'mask display' }, type);
    const s = el('span', { text, 'data-key': `title-${i}` }, m);
    return { m, s };
  });
}

function drawTitle(t) {
  const L = pick({ '9x16': { size: 98 }, '4x5': { size: 104 }, default: { size: 96 } });
  const lh = L.size * 1.14;
  lines.forEach(({ m, s }, i) => {
    Object.assign(m.style, { left: `${SAFE.x + 8}px`, top: `${SAFE.y + i * L.size * 0.98}px`,
      fontSize: `${L.size}px`, lineHeight: `${lh}px` });
    const u = spring(t - cue('end') - stagger(i, 0.08), 'heavy');
    s.style.transform = `translateY(${((1 - u) * 1.1 * lh).toFixed(2)}px)`;   // travel: 1.1 line heights
    s.style.visibility = u > 0 ? 'visible' : 'hidden';                         // no ascender peeking at rest
  });
}
```

Sizes from one end card: (98 px in 9:16, 104 px in 4:5). Exit through the same mask: upward, on the same spring.

### Line, word or character

| Unit | Reads as | Use for | Timing |
|---|---|---|---|
| Line | a sentence arriving | headlines, anything read fast | 70-80 ms between lines |
| Word | voice and rhythm | short lines locked to a voiceover or the beat | eighths (`30 / TL.bpm` s) or the voice's word times (`voWord`) |
| Character | ceremony and texture | tracked caps, one or two words, titles | 18 ms in sequence, or 100-110 ms per step centre-out |

- Word reveals: `splitWords(span)` once in setup (it returns the words as inline-block spans), then slide the words inside the line's mask in `draw(t)`. Typewriter reveals on anything over four words are banned.
- Character spans break kerning and ligatures. Keep character reveals for tracked caps, where wide tracking hides it, and check pairs like AV, To and Ty on a full-size still.
- Emphasis on one word per line, by weight, scale or colour: `words[k].style.color = 'var(--c-accent)'`. One bumper set a closing word at 142 px, weight 600, in gold under a 74 px, weight 300 line.

```js
// Centre-out character reveal with a 26 px rise (a bumper's title word).
// setup, once: splitChars returns inline-block spans. Splitting again in draw would nest spans every frame.
const chars = splitChars(heroSpan);
const mid = (chars.length - 1) / 2;
// draw(t):
chars.forEach((c, k) => {
  const t0 = cue('title') + Math.abs(k - mid) * 0.1;
  c.style.transform = `translateY(${((1 - spring(t - t0, 'gentle')) * 26).toFixed(2)}px)`;
  c.style.opacity = P(t, t0, 0.25, E.outCubic).toFixed(3);
});

// Tracking settles from wide to set on a slow spring (one bumper: 78 to 36 px on 158 px type).
heroSpan.style.letterSpacing = `${lerp(78, 36, spring(t - cue('title'), { k: 6.72, d: 5.19 })).toFixed(2)}px`;
```

letter-spacing adds space after the last glyph too, so centred tracked text sits left by half the tracking. Add an equal `padding-left` to compensate.

### Moves with a voice

| Move | How | Use |
|---|---|---|
| Rise with smear | translateY on a spring; scaleY = `smear(velocity(y, t)).stretch` about the baseline (`y` is the position as a function of t) | headlines with energy |
| Pop with x-decay | scale from 0.85 on snappy plus a small x settle (`back(0.05)`) | single-word hits on a beat |
| Blur-resolve | a pre-blurred copy fades out while the sharp copy fades in from 1.04 to 1.00 scale; never animate `filter: blur` live | calm reveals, church rooms |
| Colour sweep | `background: linear-gradient(90deg, accent 50%, ink 50%)`, `background-size: 200%`, `-webkit-background-clip: text`, position on `P` | emphasis inside a line |

- Weight is mass: Black and Heavy faces ride heavy springs, Regular rides default, Light rides gentle.
- Exits speak the same voice as their entrance (a smear rise exits with an accelerating smear up).
- No typed-on headlines.

Recipe 16 shows three of the four: rise with smear, blur-resolve and colour sweep.

### Word-synced motion

When a voice leads, its word times sit in timeline.vo (voice.py writes them). Read them with `voLine(id)` and `voWord(id, n)` from lib/motion.js; both throw on a typo, like `cue()`. A hit synced to a word lands 2 frames before the word starts, `voWord(id, n).start - 2 / FPS` (FPS from lib/stage.js), because a picture that lands on the sound itself reads late. A cut, a colour flip or the first frame of a pop sits on that frame. Motion that travels starts early, so it arrives on that frame (`land` below): release its spring at `land - (settleTime(p, 0.01) + 0.001)`, the lead camera.md uses for a glide.

```js
const land = voWord('offer', 3).start - 2 / FPS;            // "offer" line, word 3, 2 frames early
const u = spring(t - (land - (settleTime('snappy', 0.01) + 0.001)), 'snappy');   // travels in, within 1% on that frame
```

For a hit that several things share, put it in `vo_cues` instead (`"offer": "offer.w3-0.067"` at 30 fps) and read it with `cue('offer')`, so `voice.py cues --write` moves it with every new take. Never copy a word time into the scene as a number: the next take moves the word.

### Type as image, widows, one line at a time

- Type as image: one huge word can be the whole composition (one bumper's title at 236 px, rising out of the horizon with a sheen pass). A giant word cropped by the frame edge is decoration. If it must be read, it sits fully inside the safe rect.
- No widows in headlines. Break lines by hand per format with `pick({ '9x16': [...], '4x5': [...] })`.
- When reading matters, only one line animates at a time.

### Text inside morphing containers

The container morphs with `track`; each label lives only inside its own state window. `swapAlpha` fades a label in from 0.08 s to 0.2 s after its morph starts, and it is gone 0.1 s before the next morph starts. Labels never overlap.

```js
const S = [[-1, 520], [cue('kids'), 440], [cue('times'), 400]];   // [state start, pill width]
pill.style.width = `${track(t, S, 'default').toFixed(2)}px`;
labels.forEach((lab, i) => {
  const tOut = i + 1 < S.length ? S[i + 1][0] : Infinity;
  lab.style.opacity = swapAlpha(t, S[i][0], tOut).toFixed(3);
});
```

Start the first state at -1 so its label is visible on frame 0.

### Premium is

- One object changing shape beats a fade between two pictures.
- Something stays alive in every hold: a drift, a breathing accent, a pulse on the beat.
- A shared element shows a ghost of its start state while it travels (recipe 17).
- One boss per moment: one thing moves, the rest wait.

## 5. Transitions

references/transitions.md: choose by what changes, energy sets duration, one primary plus accents, the transition is the exit, the catalogue and the don't-use list.

```js
// Spring push: line A leaves upward while line B rises into the same mask.
const u = spring(t - cue('swap'), 'default'), d = 1.1 * lh;
a.style.transform = `translateY(${(-u * d).toFixed(2)}px)`;
b.style.transform = `translateY(${((1 - u) * d).toFixed(2)}px)`;
a.style.visibility = u >= 0.999 ? 'hidden' : 'visible';
b.style.visibility = u > 0 ? 'visible' : 'hidden';
```

## 6. Camera

references/camera.md: the move vocabulary, the energy dial, motivation, hold and glide, altitudes, spotlight luma, keep-out, push-ins and parallax. The layer shell below stays the same.

The engine's fixed shell, scene.html, lays the stage out in these layers. Never edit it. Move only `#camera`. Art and type ride the camera, with the grain canvas between them so grain never crosses text edges. The vignette and captions stay fixed to the frame. setup() receives the layers as `LAYERS` (`camera`, `art`, `grain`, `type`, `vignette`, `captions`, plus `stage`).

```html
<div id="stage">
  <div id="camera"><div id="art"></div><canvas id="grain"></canvas><div id="type"></div></div>
  <div id="vignette"></div>
  <div id="captions"></div>
</div>
```

```css
/* scene.css. stage.js already sizes every layer (and the grain canvas) to W x H; only per-piece looks go here. */
#grain { mix-blend-mode: overlay; opacity: .065; }
```

## 7. Layout per format

Compose each format for itself with `pick()`. Never crop 16:9 to vertical.

| Format | Size | Safe rect (x, y, w, h) | Rule |
|---|---|---|---|
| 9x16 | 1080 x 1920 | 65, 269, 950, 979 | fill the band x 65-1015, y 269-1248; top 14% is header UI, bottom 35% is caption and CTA UI, right edge holds icons |
| 4x5 | 1080 x 1350 | 54, 135, 972, 1080 | logo, headline and faces inside the centre 1080 x 1080; backgrounds fill the frame |
| 1x1 | 1080 x 1080 | 54, 54, 972, 972 | 5% margins |
| 16x9 | 1920 x 1080 | 96, 54, 1728, 972 | title-safe 90%; on YouTube keep the lower right clear for the last 5-20 s |
| 16x9-4k | 3840 x 2160 | 192, 108, 3456, 1944 | the 16x9 layout at 2x |

- 9:16 fills its safe band (wasted space reads as unfinished): headline at the top of the band, hero in the middle, CTA near y 1248. Only decoration crosses the band edges.
- Type scale: social headlines 88-128 px on the 1080 side, anything read at least 42 px, nothing under 28 px. One ad used a 120 px hook, 58 px subline and 48 px eyebrow in 9:16, and 128, 62 and 50 px in 4:5. Church 1080p: scripture 48-72 px, references at least 26 px. Lower thirds: name at least 48 px, title at least 30 px (double on 4K).
- `render.py phone` shrinks frames to 360 px wide: a 42 px line becomes 14 px and a 28 px line about 9 px. If it fails there, it fails on a phone.
- With captions on (a voice-led piece), lay out inside `freeRoom()` from lib/stage.js instead of SAFE: the free part of the safe rect above or below the caption band (SAFE itself when captions are off). `CAPTION_BAND` is the band, `{top, bottom}` in px. Both are ready in setup(), so lay out there. The type floors above still hold in the smaller room. No cards exist until the voice does, so the layout changes after the first `voice.py clone` or `take`: render the stills again then.

```js
const L = pick({
  '9x16': { size: 120, x: SAFE.x + 8, y: SAFE.y + 56, lines: ['Your church', 'already has an', 'online score.'] },
  '4x5':  { size: 128, x: SAFE.x + 8, y: SAFE.y,      lines: ['Your church', 'already has an', 'online score.'] },
  default: { size: 112, x: SAFE.x,   y: SAFE.y,      lines: ['Your church already', 'has an online score.'] },
});
```

## 8. Motion blur

The renderer averages `subframes` screenshots per frame across `shutter` of the frame interval.

| timeline key | Typical | Meaning |
|---|---|---|
| `subframes` | 8; 4 for 60 fps church pieces; 1 = off | samples per frame |
| `shutter` | 0.5 | 180-degree shutter |
| `shutter_phase` | `centered` | samples straddle the nominal time; `forward` only re-renders legacy scenes |
| `cuts` | `[]` | hard cuts; samples never blend across one |

- Sub-images sit `speed x shutter / (fps x subframes)` px apart: at 30 fps, 0.5 and 8, a 2,400 px/s move leaves 5 px steps and a 9,600 px/s whip 20 px steps. If `render.py strip` shows separate copies, raise `subframes` or slow the move.
- An unlisted hard cut ghosts the next shot into the frame before it. List every one.
- Cost per format is dur x fps x subframes screenshots: 3,600 for a 15 s Meta ad, 7,200 for a 30 s bumper at 60 fps and 4 subframes, 14,400 for a 60 s explainer. Static frames cost two shots: if the first and last samples match byte for byte, the rest are skipped. Outlier samples (more than 4 levels off the median) are re-shot, up to 3 passes.
- Anything keyed to the frame index must use stage.js `frameOf(t)`: it rounds `t * FPS` at the exact NTSC rate, wraps loops and handles the legacy forward shutter. Centered samples straddle i / fps, so `Math.floor` splits one frame's samples across two values, and the frame stops counting as static.
- Exposure on twos (the Paper and Collage look): every animated value reads a held time. Held frames have identical samples, so they render once.

```js
const f = frameOf(t);
const tq = (f - (f % 2)) / FPS;   // pass tq, not t, to every animated value in the shot
```

- CSS `filter: blur()` is a look, not motion blur, and it is slow on every sample. A phone mock-up blurred 0 to 10 px on its exit as a depth cue.

## 9. Loops

Set `"loop": true`. The renderer wraps sample times into [0, dur), the same math as `loopT`, and `qa.py loop` checks the seam and builds out/loop_check_<fmt>.mp4 (two passes back to back).

- Duration is a whole number of bars: the loop default is 8 s, 4 bars at 120 BPM. Start on a downbeat.
- Every periodic motion has a period that divides dur: `Math.sin(2 * Math.PI * n * u / TL.dur)` with integer n.
- Discrete moves return to their first value, and the last retarget lands at least twice `settleTime(p)` before dur. At 2x the residual speed of a 300 px move at 30 fps is under 0.06 px per frame. At 1x it is 1.3 to 8.8 px per frame, a visible hitch.
- The last frame equals the first, position and velocity both, cursor included.
- `noise1` is not periodic. Crossfade it with its own shifted copy; the smooth weight keeps both value and slope continuous at the seam.

```js
const u = loopT(t, TL.dur);
const loopNoise = (rate, seed) =>
  lerp(noise1(u * rate, seed), noise1((u - TL.dur) * rate, seed), E.inOutCubic(u / TL.dur));
const x = track(u, [[0, 0], [2.0, 300], [5.0, 0]], 'default');   // home 3 s before an 8 s seam
const frame = frameOf(t);   // frameOf wraps when timeline.loop is true, so the grain index wraps too
```

## 10. Texture and colour

- Grain: frame-indexed, about 2-4% strength, felt and never seen. Generate a few plates once at load with `rng`, then pick the plate and offset per frame with `hash1`. The `#grain` canvas sits above the art and below the type (section 6), so it never crosses text edges. Overlay grain blends only with what sits under it inside `#camera` once the camera has a transform, so the background plate must live in `#art` (the starter's `.bg`); over a transparent `#art` the grain turns into a grey veil (measured at opacity 0.16: a #1A1A1B background lifted from 27 to 42 levels). Shipped levels: one ad ran overlay opacity 0.065; a church bumper ran overlay alpha 0.16 on plates with a standard deviation of about 35 levels. Judge on a full-size still.

```js
const PLATES = [0, 1, 2, 3].map((k) => {                // load time: constants drawn once
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d'), img = g.createImageData(512, 512), r = rng(77 + k);
  for (let i = 0; i < img.data.length; i += 4) {
    img.data[i] = img.data[i + 1] = img.data[i + 2] = 128 + (r() + r() + r() - 1.5) * 70;
    img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  return c;
});
const grain = document.getElementById('grain');           // the layer from section 6; stage.js sizes it to W x H

function drawGrain(t) {
  const f = frameOf(t);                                   // one plate and offset per frame; wraps for loops
  const g = grain.getContext('2d');
  const ox = Math.floor(hash1(f, 6) * 512), oy = Math.floor(hash1(f, 7) * 512);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, W, H);
  g.setTransform(1, 0, 0, 1, -ox, -oy);
  g.fillStyle = g.createPattern(PLATES[Math.floor(hash1(f, 5) * PLATES.length)], 'repeat');
  g.fillRect(ox, oy, W, H);
}
```

- One accent colour per piece, from tokens.json (`var(--c-accent)`). Semantic data colours, like an amber for low scores, carry meaning and are not a second accent.
- Value contrast carries hierarchy before colour does. Check contrast on rendered pixels after grain and compression.
- Colour changes use easing (`E.inOutSine`), never a spring.
- Vignette, as shipped: one ad, `radial-gradient(130% 95% at 50% 45%, transparent 55%, rgba(0,0,0,.45) 100%)`; a church bumper, black from 0 at 380 px to 0.62 at 1150 px from centre.
- Bloom, as shipped in a church bumper: the light layer downsampled to 1/4 (blur 3 px) and 1/8 (blur 6 px), added back with `lighter` at 0.75 and 0.6. That bumper drew its type on canvas so the bloom caught it. Here type lives in the DOM, so if bloom must catch a line, draw a copy of it into the bloom source only.

## 11. Canvas and generative work

- Size canvases to W x H stage pixels and draw in stage pixels. Canvas-drawn text that must stay readable registers `keyRect(key, x, y, w, h)` every frame.
- Per-particle constants come from `hash1(i, seed)` (stateless) or `rng(seed)` at load. Position is a closed-form function of t. Never integrate velocity from frame to frame.
- Particles need a job: carry light, mark one story event, or show data (one dot per real thing). Generic bursts, rising embers, bokeh orbs and lens flares are banned looks. One bumper's star burst and glint were tied to its single title moment. That is the ceiling, not a template.
- Heavy work multiplies by `subframes`. Blur on small buffers (one bumper blurred at 1/4 and 1/8 size), never full-frame `ctx.filter` blurs on every sample.

```js
// A burst tied to one story event: constants from hash1, closed-form drag, no simulation.
// ctx: the effects canvas; CX, CY: the burst centre in stage pixels.
const age = t - cue('star');
for (let i = 0; i < 170 && age > 0; i++) {
  const a = 2 * Math.PI * hash1(i, 11), v = 350 + Math.pow(hash1(i, 12), 1.6) * 1500;
  const life = 0.7 + 1.1 * hash1(i, 13);
  if (age >= life) continue;
  const d = (v * (1 - Math.exp(-3.2 * age))) / 3.2;   // decelerates under drag k = 3.2
  ctx.globalAlpha = (1 - age / life) * 0.9;
  ctx.fillRect(CX + Math.cos(a) * d, CY + Math.sin(a) * d * 0.9, 2, 2);
}
ctx.globalAlpha = 1;
```

## 12. GSAP lane

GSAP 3.15.0 is vendored at lib/vendor/gsap/ under the GSAP Standard "No Charge" License: free for commercial use with all plugins. We ship MP4s, so no end user runs it.

- **Level 1:** `ease('expo.out')` returns any GSAP ease, or a CustomEase, as a pure function of u. It is safe anywhere.
- **Level 2** is for SplitText, DrawSVG, MorphSVG and MotionPath:

```js
import { lane, SplitText } from './lib/gsap_lane.js';
let L;
// setup(), after fonts load:
L = lane();
const split = SplitText.create(line, { type: 'chars', autoSplit: false });
L.tl.fromTo(split.chars, { yPercent: 120 }, { yPercent: 0, duration: 0.5, ease: 'expo.out', stagger: 0.04 }, cue('hook'));   // entrance: default immediateRender
// draw(t):
L.seek(t);
```

Rules for the lane:
- Build once, in setup.
- SplitText runs once at load, in setup after fonts, with `autoSplit: false`: splitting again in `draw` nests spans every frame.
- Positions come from cues.
- No callbacks, no `repeat: -1`, no `'+='` or `'-='`, no DOM-reading function values.
- Entrances keep GSAP's default `immediateRender` (true): the from-state is written when setup builds the tween, so every render worker shows it before the start, and a backward seek restores it.
- `immediateRender: false` goes only on a later tween of the same target and property (an exit, a second move). Otherwise its from-values overwrite the entrance's from-state at build time.
- The from-vars must equal the tween's own start. Plugins that compute their own start break this: motion along a path is `to(el, { motionPath: {...}, immediateRender: true })`, never a `fromTo` with unrelated from-vars.
- Never hide an entrance with `tl.set(..., 0)` on the paused root: seek(0) does not render a zero-duration child at 0.
- A GSAP scene's determinism check lists t = 0 and a frame just before the first start (`qa.py determinism --t 0,0.1,...`): determinism compares seek orders and cannot see a wrong but consistent pre-start state.
- `ticker.sleep()` is undone by the first seek; that is harmless because the paused root never advances on its own.
- Random staggers become `seededStagger(n, seed)`.
- Build every tween on `lane().tl`. The stray guard counts only unpaused animations outside the root: `render.py check` fails one left playing when setup ends, and `qa.py lint` counts them at every sample. A paused stray, or GSAP imported straight from lib/vendor/, gets past both. `qa.py lint` also flags the hazards in source.
- Every GSAP scene must pass `qa.py determinism`.

## 13. Lottie inside the scene

Lottie is for illustration and character motion that code would take hours to draw; type, UI and brand marks stay code. The container moves and the Lottie draws: spring the Lottie's parent like any object with mass, and let the file's own motion play inside it. Land, then draw. A container move and a Lottie entrance never stack, so start the Lottie (`at`) once its container has landed, as recipe 19 does: each tile lands on snappy at its cue, and its Lottie starts at the cue + 0.2 s. If the file has its own entrance, hold the container still or cut that entrance off with `segment`, so its easing never fights the scene's springs. Fit its rhythm to the grid with `speed` and `segment`, never by calling the player. The import, the recolour map, the lane's options and its rules are in references/lottie.md.
