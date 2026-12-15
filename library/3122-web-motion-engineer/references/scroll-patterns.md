# Scroll patterns: beat sheet, kit and checks

Load when building a scroll-driven stage. The *why* (feeling curve, peak-end, scrubbed video) lives in [scroll storytelling](scroll-storytelling.md); this file is the *how*. Code lives in [`assets/scroll-kit.js`](../assets/scroll-kit.js): copy it into the project instead of retyping helpers.

**Surface gate.** Only **Persuade** and **Experience** surfaces get a scroll stage. **Operate** (dashboards, admin, tables, forms, settings) and **Read** (docs, articles) keep native scroll and, at most, quiet one-time reveals. A page gets **one** scroll moment; a second heavy stage needs ordinary sections between them and never shares a viewport with the first.

## 1. Beat sheet before code

Write the stage as windows of progress (0..1 through the pinned section). One row per beat:

| Window | What changes on screen | Why (feeling or fact it carries) | Reduced motion |
| --- | --- | --- | --- |
| 0.00–0.20 | subject rises into frame | arrival | final pose, no travel |
| 0.25–0.40 | **hold**: card 01 in | the first proof | card visible |

From a reference: run the checkpoint tool on it (section 4), read its contact sheets, and write this table from what the scroll *does*, never from its assets, copy or layout. Implement from the table; then shoot your build at the same stops and compare pacing, not pixels.

Section length is pacing: about 80–120 svh feels brisk, 220–360 svh contemplative; a hold needs room for one checkpoint to land fully inside it.

## 2. The engine

```js
import { startLoop, drive, range, easeOutCubic, lerp } from './scroll-kit.js';
// 0.00-0.50  subject climbs   0.10-0.50  title resolves   0.70-1.00  scene lifts away
const BEATS = { climb: [0, 0.5], title: [0.1, 0.5], exit: [0.7, 1] };
drive(document.querySelector('#rise'), (p) => {
  const c = easeOutCubic(range(p, ...BEATS.climb));
  subject.style.transform = `translate3d(0, ${lerp(30, 0, c) - range(p, ...BEATS.exit) * 20}vh, 0)`;
});
startLoop(); // once per page; startLoop({ smoother }) accepts any object with raf(time), e.g. Lenis
```

```css
.stage { position: relative; height: 320svh; }          /* svh: mobile bars never resize the stage */
.stage__pin { position: sticky; top: 0; height: 100svh; overflow: hidden; }
html, body { overflow-x: clip; }                         /* clips without breaking sticky */
```

- One loop per page; it measures every stage before rendering any. Never add a CSS `transition` to a property the loop writes.
- Sticky stops pinning under any ancestor with `overflow: hidden|auto|scroll` or a `transform`. The checkpoint tool reports it as a blank band.
- Discrete changes (chapter label, step caption, React state) update only when the step index changes.
- React/Vue/Svelte: start the loop in one top-level effect and return `stopLoop`; each section calls `drive(ref, …)` in its own effect and returns the unsubscribe; write to `ref.style`, not state. Next.js App Router: these are client components.
- Simple parallax or reveals with no beats: prefer CSS scroll-driven animations (`animation-timeline: view()`) inside `@supports`, with the static layout as the fallback. No JS, runs on the compositor.

## 3. Choose the pattern by moment and cost

| Moment | Pattern | Cost and risk |
| --- | --- | --- |
| Depth from stills, a scene that parts | Layered stage | 4–6 transparent WebP layers per aspect; cheap |
| A camera move or a turn the visitor plays | Frame sequence, or scrubbed video ([storytelling §3](scroll-storytelling.md)) | Frames: N × 15–40 KB, exact scrub and holds. Video: smaller, seek-bound, needs tight GOP |
| A route, process or timeline with an order | Drawn path | SVG only; cheap |
| 3–6 stills or cards in sequence | Sideways reel | Layout reads per frame; keep it to one row |
| Big type as the event | Fitted wordmark, resolving title | No media at all |

**Layered stage.** Cut every layer from **one** render at the same canvas size so they stay registered; share one `object-position`; order far to near. Far layers travel little, near layers a lot, and exit multipliers grow from far to near (e.g. 12, 26, 44, 78 vh) so the scene tilts away instead of sliding as one sheet. Put the title *between* the middle and near layers. The last layer carries a block of the next section's colour below it, so the hand-off has no seam.

**Frame sequence.** One continuous shot, 12–20 s at 24 fps, landscape and portrait sets (`ffmpeg -vf "fps=24,scale=1600:-2" -c:v libwebp -quality 72`). Stream with `loadFrames(i => url(i), count, { onFrame })` (coarse to fine, `HTMLImageElement`, never `ImageBitmap`), paint `nearestFrame` with `drawCover` and a focal point, map progress to film time with `createRemap([[0,0],[0.25,10],[0.39,10],[1,20]])` (equal values = a hold), and lift the poster once every 16th frame has landed or after 6 s. Above ~500 frames or on a tight data budget, use scrubbed video instead.

**Drawn path.** One `<path pathLength="1" stroke-dasharray="1 1">` per leg, `strokeDashoffset = 1 - k` within each leg's slice; place a rider with `getPointAtLength(getTotalLength() * k)`. A per-frame counter gets `aria-live="off"`; the step caption, which changes a few times, gets `aria-live="polite"`.

**Sideways reel.** Translate the track by `-k × (track.offsetLeft + scrollWidth − 0.94 vw)`; read every card rect first, then write opacity/scale by distance from a focus line. About 80–90 svh of scroll per card. Keep it a real `<ol>` so keyboard and screen readers get a plain list.

**Type.** `fitText(el)` makes one line span its container exactly and re-fits after the web font loads. A resolving title closes tracking and blur over a window, then clears `filter` at 0. One emphasised word per headline.

**Reveals below the stages.** Hide `[data-reveal]` only under `html.js` and never under reduced motion; `watchReveals()` adds `.is-in` once and shows anything still pending after a fallback timeout. Elements inside a pinned stage are driven by the stage, not by reveals.

**Reduced motion.** The visitor still drives the mapping with the scrollbar, so stages keep it; the smoother turns off (the kit does this) and ambient drift stops. Every beat's final state must read as a composed poster.

## 4. Check down the whole scroll

```bash
python <frontend-visual-qa>/scripts/scroll_checkpoints.py http://localhost:5173 --out shots
python <frontend-visual-qa>/scripts/scroll_checkpoints.py dist --stops 30,33,36,39 --views desktop --throttle
```

Read `sheet-*.png` first to see the whole scroll and find flagged stops. Then judge type, sharpness and craft on single shots of the key beats and every flagged stop, taken with `--full-res` and viewed at 1:1 crops: a sheet is a map, not the review. Fix every blocking item. Notes are leads: "differs on the way back up" is a bug for a scrubbed stage and expected for one-time reveals; "frame pacing" under `--throttle` means work in the loop is too heavy for a low-end phone. Then run the Cold Feel-Check in [scroll storytelling §4](scroll-storytelling.md).
