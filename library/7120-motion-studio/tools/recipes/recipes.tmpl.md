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
{{helpers}}
```

## 1. Mask-slide headline

Use it for any headline of one to three lines in the display face: hooks, end-card lines, Editorial Kinetic. Lines rise through clipped masks one after another and leave upward through the same masks.

Verified (render.py check + sheet), plus qa.py safezone and determinism, in 16x9, 9x16 and 4x5.

```js
{{01.js}}
```

```css
{{01.css}}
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
{{02.js}}
```

```css
{{02.css}}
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
{{03.js}}
```

```css
{{03.css}}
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
{{04.js}}
```

```css
{{04.css}}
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
{{05.js}}
```

```css
{{05.css}}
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
{{06.js}}
```

```css
{{06.css}}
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
{{07.js}}
```

```css
{{07.css}}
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
{{08.js}}
```

```css
{{08.css}}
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
{{09.js}}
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
{{10.js}}
```

```css
{{10.css}}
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
{{11.js}}
```

```css
{{11.css}}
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
{{12.js}}
```

```css
{{12.css}}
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
{{13.js}}
```

```css
{{13.css}}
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
{{14.js}}
```

```css
{{14.css}}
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
{{15.js}}
```

```css
{{15.css}}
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
{{16.js}}
```

```css
{{16.css}}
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
{{17.js}}
```

```css
{{17.css}}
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
{{18.js}}
```

```css
{{18.css}}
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
{{19.js}}
```

```css
{{19.css}}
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
