# Animation recipes

How to add each animation from the menu, how to build a custom scene, and the rules that keep motion smooth. Everything here uses `public/assets/css/motion.css` and `public/assets/js/motion.js` from the starter; each block in those files has a comment with the same code. The live gallery (`_gallery/index.html` in the project) is a working example of every recipe: copy from it.

Contents: [How the toolkit works](#how-the-toolkit-works) · [Recipes A](#a--always-running) · [Recipes S](#s--scroll) · [Recipes I](#i--hover-and-click) · [Custom scenes](#custom-scenes) · [Smooth motion rules](#smooth-motion-rules) · [When something looks wrong](#when-something-looks-wrong)

## How the toolkit works

- `motion.js` adds the class `motion` to `<html>` when it starts. Every hidden "before" state in `motion.css` sits behind `.motion`, so if the script fails, the whole page is still visible. Follow the same rule in any CSS you write: never hide content without `.motion` in front of the selector.
- **Scroll scenes read one number.** Put `data-progress` on a wrapper and the script writes `--p` (0 to 1) on it as it scrolls. Children animate with plain `calc()` over `var(--p)`. No per-element JavaScript.
- **Stories are timelines in the HTML.** `data-story` on a container and `data-at` on its children.
- The script does all its measuring first and all its writing second, once per frame, only for scenes near the screen. Do not add your own scroll listeners; hook into `--p`, `data-step` or the `scene:step` event instead.
- Loops pause off screen, on the visitor's pause control, and under reduced motion (which shows each finished state).
- **The toolkit moves things; it does not style them.** Class names in these recipes such as `.bubble`, `.think` or `.wall` are examples that you style yourself in `site.css`. The gallery's `<style>` block shows one way, and `site.css` has a small mock-up kit (`.ui-panel`, `.ui-win`, `.ui-row`, `.ui-tag`, `.ui-bubble`, `.ui-stats`) and a `.tabs` layout ready to use.
- **Two test switches.** Add `?motion=off` to a page address for the reduced-motion version, or `?motion=none` to see the page as if the script had not loaded.

Timing tokens to reuse: `--ease-out` (default), `--ease-in-out` (things crossing the screen), `--ease-spring` (small pops only), `--dur-1` 160ms hover, `--dur-2` 320ms, `--dur-3` 600ms reveals, `--dur-4` 900ms hero.

## A · Always running

**A1 Logo marquee**
```html
<div data-marquee data-speed="40" data-scroll-boost data-pause-on-hover>
  <img src="assets/img/logos/a.svg" alt="Acme" height="30"> … six or more items …
</div>
```
`data-speed` is pixels per second. The script repeats the items to fill the strip. `--gap` on the element sets spacing. Give logos one visual height (about 28 to 34px) and similar visual weight; a strip of mismatched logos looks broken however well it moves.

**A2 Testimonial wall** Two or three columns, each a vertical marquee in a fixed-height grid:
```html
<div class="wall"> <!-- display:grid; grid-template-columns: repeat(3,1fr); gap:16px; height:440px -->
  <div data-marquee data-direction="up" data-speed="26" style="--gap:16px; height:100%">…cards…</div>
  <div data-marquee data-direction="down" data-speed="20" style="--gap:16px; height:100%">…</div>
</div>
```
Different speeds per column are what make it feel natural. Only real quotes with real names.

**A3 Orbit**
```html
<div class="orbit">
  <ul class="orbit__ring" data-orbit data-reverse style="--dur: 80s"><li class="orbit__item">…</li>…</ul>
  <ul class="orbit__ring" data-orbit style="--dur: 46s; --inset: 22%">…</ul>
  <div class="orbit__core breathe">logo</div>
</div>
```
Items stay upright. `--inset` shrinks a ring; `--size` sets item size. Slow is better: 40 to 90 seconds a turn.

**A4 Flow lines** An inline SVG. Each connector is a `path.flow-line` with an id; each travelling dot is a circle with `<animateMotion><mpath href="#id"/></animateMotion>`. Stagger `dur` and `begin` so dots never move in step. See gallery A4.

**A5 Looping product story**
```html
<div class="mock" data-story data-hold="3600" data-phases="1900:thinking, 3300:answered">
  <div class="bubble" data-at="300" data-do="type">Who is the best plumber near me?</div>
  <span class="think shimmer">Thinking…</span>            <!-- shown by the .thinking phase class -->
  <p data-at="3400" data-do="type" data-speed="16">Most people recommend…</p>
  <span data-at="+250" data-do="pop">● source.com</span>
  <b data-at="+200" data-do="count">128</b>
</div>
```
- `data-at="600"` is milliseconds from the start. `data-at="+250"` means 250ms after the previous item has finished, which is how you chain things after typing without doing arithmetic.
- `data-do`: `show` (default, rise in), `pop`, `slide`, `type`, `count` (the HTML holds the final number), `press` (a visible button dips as if clicked).
- `data-phases="ms:class, …"` adds classes to the story root at set times. Use it for anything the steps cannot say: a scan bar sweeping, a row highlighting, a panel swapping. Style those in your own CSS under `.thinking { … }`.
- `data-hold` is how long the finished frame rests before it fades and replays; `data-loop="false"` plays once.
- Write the mock-up as real UI at real proportions first, static and finished. Then add the timings. A story is only as convincing as the mock-up it animates.
- Keep a full cycle between 6 and 12 seconds.

**A6 Rotating words** `<span data-typer="ChatGPT.|Perplexity.|Google AI.">ChatGPT.</span>` types and erases. `<span data-roll="faster|calmer|smarter">faster</span>` rolls. Put the changing word at the end of a line or on its own line so the headline does not reflow. Keep options similar in length.

**A7 Living backgrounds** Inside a section with `position: relative; isolation: isolate; overflow: hidden`:
```html
<div class="bg-aurora" aria-hidden="true"><i style="--x:20%; --y:16%"></i><i style="--x:82%; --y:30%; --i:1; --o:.16; --c:#7FA6FF"></i></div>
<div class="bg-grid" aria-hidden="true"></div>
<svg class="bg-contours" data-contours viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true"></svg>
```
Add `bg-grain` to a section for film grain (`--grain` sets strength). Keep backgrounds faint; if you notice them before the headline, halve the opacity.

**A8 Small signs of life** `<i class="pulse-dot"></i>`, `class="float"` (stagger with `--i`), `class="breathe"`.

**A9 Self-advancing tabs** `class="tabs" data-tabs data-autoplay="6"` on a block that follows the standard tab pattern (`role="tablist"`, `role="tab"` with `aria-controls`, panels with `role="tabpanel"`, every panel but the first carrying `hidden`). Arrow keys work. See gallery A9.

## S · Scroll

**S1 Reveal** `data-reveal` (rise), or `="blur|scale|left|right|clip|fade"`. Put `data-stagger` on a parent to make its revealing children arrive as a wave (`data-stagger="children"` reveals every direct child). `style="--delay: 200ms"` adds a delay. Do not reveal the header, the first screen's main heading (use `data-enter`), or anything the visitor needs instantly.

**S2 Headline word reveal** `data-split` on a heading. Markup inside (like an accent span) is kept.

**S3 Scroll-lit paragraph** `data-split data-scrub` on one short paragraph (15 to 35 words). One per page.

**S4 Pinned hero with fly-ins**
```html
<div class="pin" data-progress="pin" data-progress-media="(min-width: 1000px)" style="--pin-len: 200">
  <section class="pin__stage hero"> …centred copy…
    <article class="card" data-fly="left"  style="--x:4%; --y:12%; --s:0;   --e:.35; --r:-4deg; --drift:60px">…</article>
    <article class="card" data-fly="right" style="--x:5%; --y:18%; --s:.15; --e:.5;  --r:3deg">…</article>
  </section>
</div>
```
- `--pin-len` is the scroll length in viewport heights (200 = one extra screen of scrolling). 180 to 240 feels right; longer feels like the page is stuck.
- `--s` and `--e` are when each card starts and finishes arriving (0 to 1). Overlap them so there is always something moving. `--r` is the resting tilt, `--sc` the resting scale (use .9 for "far" cards), `--drift` a slow vertical drift for depth.
- You position the cards when the scene is live (`.is-live .card { position: absolute; top: var(--y) }`, left or right from `--x`) and give them a normal stacked or swipe-row layout otherwise. `data-progress-media` keeps the pin off phones.
- Put a soft halo behind the copy (a radial gradient of the page colour) so cards drifting near it never hurt legibility.
- Add a small "scroll" cue that fades as `--p` grows: `opacity: calc(1 - var(--p) * 6)`.

**S5 Sticky step scene**
```html
<div class="scene" data-scene>
  <div class="scene__steps">
    <div data-scene-step><div><span class="step__num">Week 1</span><h3>…</h3><p>…</p></div></div> ×3 to 5
  </div>
  <div class="scene__stage-wrap"><div class="scene__stage" data-scene-stage>
    <div data-scene-panel="1" data-story>…mock-up for step 1…</div> ×3 to 5
  </div></div>
</div>
```
The step crossing the middle of the screen becomes active; its panel shows and any story in it restarts. The stage is half the screen tall on phones and up to 620px on desktop (set `.scene__stage { height: … }` under `.motion` to change it), so design each panel to fit about 560 x 480 and centre it (`class="ui-panel"` does this). On phones the stage pins to the top half and the steps scroll beneath it. For one continuous canvas that changes across steps (instead of separate panels), leave the panels out and style from `.scene[data-step="2"] …`, or listen for `scene:step`. Three to five steps; more and people stop reading.

**S6 Sideways scroll**
```html
<div class="pin" data-progress="pin" data-progress-media="(min-width: 900px)" style="--pin-len: 260">
  <div class="pin__stage"><div class="hscroll"><div class="hscroll__track"> …cards… </div></div></div>
</div>
```
Make `--pin-len` roughly 100 + 40 per card. Not live, it is a swipe row with snap.

**S7 Stacking cards** `<div class="stack-cards">` with children carrying `style="--i: 0"`, `1`, `2`. Each needs an opaque background.

**S8 Headline swap** Inside any live progress scene: `<div class="swap"><h2>first</h2><h2>second</h2></div>`. `--at` (default .4) sets when it happens. Without motion both show, stacked.

**S9 Count-up** `<b data-count>4.4x</b>`. The HTML holds the true value. `data-from="10"` counts down from 10 (ranks); `data-from="0 keep"` leaves the second number in the text alone. Use tabular numbers (`font-variant-numeric: tabular-nums`) so digits do not jiggle.

**S10 Line draw** `<path data-draw …>` draws when its SVG scrolls in. Inside a `data-progress` wrapper, `data-draw data-scrub` follows the scroll.

**S11 Depth** `data-depth-scope` on the section; on layers, `data-parallax="0.12"` (how much it lags the scroll; negative leads) and `data-lean="20"` (pixels it shifts away from the mouse). Nearer layers get larger numbers. Keep text layers at 0 to 6.

**S12 Growing panel** `<div data-progress="enter"><div class="expand">…</div></div>`.

**S13 Scroll-played film**
```html
<div class="pin" data-progress="pin" style="--pin-len: 180">
  <section class="pin__stage hero">
    <video data-scrub-video muted playsinline preload="auto" poster="assets/img/hero-poster.jpg" src="assets/video/hero.mp4"></video>
    …copy on top…
  </section>
</div>
```
The video must be encoded with a keyframe on every frame or scrubbing stutters: `ffmpeg -i in.mp4 -an -vf scale=1920:-2 -g 1 -crf 24 -movflags +faststart hero.mp4`. Keep it 5 to 10 seconds and under about 6 MB; give phones the poster image only (`data-progress-media`). Always include a poster so the hero is never blank.

## I · Hover and click

- **I1** `data-glow` on a card (`--glow` colour, `--glow-size`).
- **I2** `data-tilt="6"` (max degrees). Not on cards containing small text links.
- **I3** `data-magnetic="0.3"` on the one main button per screen. Add `<span class="arrow">→</span>` inside `.btn` for the arrow nudge.
- **I4** Accordion: `data-accordion="single"` > `.acc__item` > `button.acc__trigger` + `.acc__panel > div`. Add `data-preview-list` on the container and `data-preview="image.jpg"` on rows for the floating picture.
- **I5** `data-enter` on hero pieces with `style="--i: 0"`, `1`, `2` for order; `data-enter="scale"` for the hero visual.
- **I6** `data-header` on the header (adds `.is-scrolled`); `data-header="autohide"` to slide it away on the way down. `<div data-scroll-bar></div>` for the progress line.
- **I7** On by default in `motion.css` (`@view-transition`).
- **I8** `<button data-motion-toggle data-label-on="Play animations">Pause animations</button>`. The starter footer has one.

## Custom scenes

The menu is a starting point. When the site deserves its own animation, build it from the same three pieces instead of new machinery:

1. **A state machine in CSS.** Draw the scene finished and static. Then define its states as classes or attributes on one root (`data-step="2"`, `.scan`, `.found`) and let CSS transitions move between them. Only `opacity` and `transform` change.
2. **Something that sets the state.** A story's `data-phases` for time, a scene's `data-step` for scroll position, or `--p` for continuous scrubbing.
3. **Offsets with custom properties.** Give repeated items an index (`style="--k: 2"`) and delay or position with `calc(var(--k) * 120ms)`.

Worked patterns from the two original sites:

- **A fixed-size canvas scaled to fit** (Redditraffic "how we work"): lay the scene out at one size, for example 680 x 560 with absolutely positioned pieces, then scale the whole canvas into its stage with one `transform: scale()` set from a `ResizeObserver`. Layout stays exact at every screen size.
- **Layers that spread then merge** (Revyve): each plate offsets by `calc(var(--k) * 65px * (1 - var(--spread) + var(--lock)))`, two progress numbers driving one transform.
- **A conversation inside a device** (Revyve phone): position the chat with percentages of the artwork and size text in container units (`cqw`) so it scales with the image.
- **A scan** (Redditraffic step 1): one highlight bar translates down a list on a phase class, then tags pop in with `calc(var(--k) * 120ms)` delays.

## Smooth motion rules

Each of these fixed a real problem on the original sites.

1. **Animate only `opacity` and `transform`** (plus `clip-path` and `stroke-dashoffset`). Animating width, height, top, left, margin or box-shadow makes the browser redo layout or repaint every frame. To animate height, animate `grid-template-rows` from `0fr` to `1fr` as the accordion does.
2. **Never transform or filter a full-screen layer that repaints.** A fixed, screen-sized element with animated contents plus `transform`, `filter` or `will-change` made Chrome blink the whole hero and drop the header. Move such layers "paint-only": shift an SVG's `viewBox` or a `background-position` instead.
3. **`will-change` only on small things that are about to move**, and never on screen-sized planes.
4. **No live blur or noise filters over moving content.** Grain is a static image. Soft glows are radial gradients, not `filter: blur()`.
5. **Round scroll-driven translations to whole pixels** when thin lines are involved, or they shimmer.
6. **Keep shadows off elements whose contents change.** Put a large `drop-shadow` on the static image, not on the wrapper holding live text, or every typed character re-renders the shadow.
7. **Easing:** things arriving use `--ease-out`; things travelling use `--ease-in-out`; never `linear` except loops and progress bars; never bounce on anything larger than a badge.
8. **Durations:** hover 120 to 200ms, small changes 250 to 400ms, reveals 500 to 900ms. Stagger 60 to 100ms and cap a wave at about six items. Ambient loops 6 to 90 seconds.
9. **Distances are small.** Reveals travel 12 to 24px. Large travel reads as cheap.
10. **Pinned scenes need room and an exit.** At least 80 viewport-heights of scroll per beat, and the last beat holds for a moment before the page moves on.
11. **Scroll scenes must reverse.** Scroll back up through every one.
12. **Do not hijack scrolling.** No smooth-scroll libraries, no scroll snapping on the page, no wheel listeners. All three reference sites use native scroll.
13. **Motion off still works.** Under reduced motion show the finished state; pinned scenes become normal sections; nothing is lost.
14. **Start loops only when seen, stop them when not.** The toolkit does this for its own loops; do the same for any `setInterval` you add.

## When something looks wrong

| Symptom | Likely cause and fix |
|---|---|
| Content invisible | A hidden state without `.motion` in front, or `motion.js` failed (check the console) |
| Scene stutters | Too many elements reading `--p` (keep under about 40), a filter or shadow on a moving element, or an oversized image |
| Whole section blinks | Rule 2: a transform, filter or `will-change` on a screen-sized layer |
| Marquee jumps at the loop | `--gap` set on the track only. Set it on the `data-marquee` element |
| Pinned hero cut off on short laptops | Add a `max-height` media query that shrinks the headline, as Redditraffic does |
| Sticky stage does not stick | An ancestor has `overflow: hidden` or `auto`. Remove it or move the scene out |
| Text jumps while typing | The typed element had no height when the page loaded. Give it a `min-height` |
| Horizontal scrollbar on phones | A fly-in or wide row outside a clipped parent. Add `overflow: hidden` to the section (not to an ancestor of a sticky stage) |
| Counts never run | The element sits inside a `data-story`; give it `data-at` and `data-do="count"` instead |
