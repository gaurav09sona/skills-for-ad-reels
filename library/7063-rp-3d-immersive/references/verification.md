# Phase 7 · Verify like a build engineer

**Do not hand over a scroll-driven experience you have not actually seen render.** Scroll-position math that's logically correct in the code can still overlap, misalign, desync from the video, or collide with other elements once real fonts, real image sizes, and real viewport dimensions are involved. This class of bug is essentially invisible from reading the code and immediately obvious from a screenshot.

## If the environment's live preview can't composite/screenshot

Some IDE or agent environments have a preview pane that renders the page but can't reliably produce a screenshot of it (a known limitation in some setups). If that happens, drive a real browser directly instead of giving up on visual verification:

```bash
npm i --no-save puppeteer-core
```

Point `executablePath` at a real installed Chrome or Edge binary on the machine, and launch with software rendering flags if there's no GPU available in the environment:

```js
const browser = await puppeteer.launch({
  executablePath: '/path/to/chrome',
  headless: 'new',
  args: [
    '--autoplay-policy=no-user-gesture-required',
    '--use-gl=angle',
    '--use-angle=swiftshader',
    '--enable-unsafe-swiftshader',
  ],
});
```

Expose the scroll engine instance on `window` from the app itself (e.g. `window.__scroll = lenisInstance`) specifically so a verification script can jump to arbitrary scroll positions deterministically:

```js
await page.evaluate((y) => window.__scroll.scrollTo(y, { immediate: true }), targetY);
```

## Log the film clock next to every screenshot

This is the proof that video and copy are actually in sync, not just visually plausible:

```
04-detail-shot   video=8.69s   00:08:20   "No. 017"
12-wide-shot     video=24.79s  00:24:23   "Under showroom light"
```

If the logged video time doesn't match what the chapter label or copy at that position implies, the segment math or beat timecodes are wrong, fix that before worrying about anything cosmetic.

## Sample horizontal sections against their own travel, not fixed offsets

A pinned horizontal rail (see horizontal-layer.md) only exists as a sticky element for as long as its own scroll travel lasts. Picking screenshot positions as `sectionTop + N * viewportHeight` will overshoot that range on any section shorter than assumed, landing the shot after the section has already scrolled away, an empty or wrong frame that is easy to mistake for a bug in the section itself. Compute the mark from the section's actual measured height instead:

```js
const rail = (sel) => {
  const el = document.querySelector(sel);
  const r = el.getBoundingClientRect();
  return { top: r.top + window.scrollY, travel: Math.max(1, r.height - window.innerHeight) };
};
const at = (r, p) => Math.round(r.top + r.travel * p); // p from 0 to 1
```

## Automate the overlap check

The single most useful assertion in the whole verification pass. Sweep scroll positions across the entire film and, at each one, count how many text blocks are simultaneously above some legibility threshold:

```js
const visible = [...document.querySelectorAll('.beat, .pivot')]
  .filter((n) => parseFloat(n.style.opacity || '0') > 0.35);
```

Run this at ~80–100 evenly spaced positions across the full scroll height and record the maximum count seen. **The target is 1.** A maximum of 2 or more means the page has a real, visible collision problem, this is not something to eyeball and hope is fine; measure it. If the adaptive fade windows from [architecture.md](architecture.md#adaptive-fade-windows) are implemented correctly, this sweep should already come back at 1 without further tuning; if it doesn't, that's the first thing to check.

## Prove the picture moves (Contract 2)

The overlap sweep checks the copy. This checks the film, and it is the assertion that catches the single worst failure this skill can ship.

```bash
node scripts/verify-video.mjs --url http://localhost:3000
node scripts/verify-video.mjs --url http://localhost:3000 --mobile
```

It jumps to a spread of scroll positions, draws the video element into a small canvas at each one, and fails on a flat-luminance frame (blank) or too few distinct frames across the sweep (frozen). **Both viewports must pass.** Desktop passing on its own means very little, because most of the causes in [video-playback.md](video-playback.md) are mobile-only.

Two things to read rather than skim in its output:

- **`mode`** on each row. If it reports `stills`, the fallback ladder engaged, which means video decode failed. That is a pass for "never blank" and a separate problem worth chasing.
- **longest identical run.** A short run is correct: the video deliberately holds its last frame during a horizontal interlude. A long one means the film has stopped following the scroll.

## Run the design audit (Contract 3)

```bash
node scripts/audit-design.mjs
```

Everything under `FAIL` gates handover. Everything under `REVIEW` needs a human to confirm it is deliberate. Fix them rather than adding `gwd-allow`, which exists for the rare genuine exception and should be visible in the diff.

## Measure the accent budget

The one house-system rule that cannot be checked by grep: the accent must cover **less than 5% of the pixels** in any full-viewport screenshot. Measure it from real screenshots, using the ffmpeg that Phase 1 already required:

```js
import { execFileSync } from 'node:child_process';
const raw = execFileSync('ffmpeg', ['-v', 'error', '-i', shot, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
  { maxBuffer: 1 << 28 });

const hue = (r, g, b) => {                       // 0..360, -1 for near grey
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  if (!d || mx < 24) return -1;
  let h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return (h * 60 + 360) % 360;
};
let hitCount = 0, total = raw.length / 3;
for (let i = 0; i < raw.length; i += 3) {
  const h = hue(raw[i], raw[i + 1], raw[i + 2]);
  if (h >= 0 && Math.min(Math.abs(h - ACCENT_HUE), 360 - Math.abs(h - ACCENT_HUE)) < 18) hitCount++;
}
console.log(`accent covers ${((hitCount / total) * 100).toFixed(1)}%`);
```

Run it on three or four representative screenshots. Over 5% consistently means the accent has stopped being an accent, and the page will read as branded rather than expensive. Note that a frame where the *footage itself* is full of that hue is not a violation; you are measuring the page's own use of it, so prefer screenshots where the video is dimmed or off screen.

## Check the credit is actually visible (Contract 4)

Present in the source is not the same as legible on screen. Screenshot the footer and read it. The audit confirms the string exists; only a screenshot confirms it has not ended up at 4px, at 3% opacity, or behind another element.

## Tile the screenshots and actually read them

Take screenshots at meaningful positions (each chapter/segment boundary, each hotspot, each interactive control, both the opening and closing states), tile them into one or two contact sheets with a tool like `ffmpeg`'s `tile` filter, and look at the result the same way footage was reviewed in Phase 1. Every remaining defect on a past build was found this way, none were found by reading the code a second time.

## Finish with

- A pass at a mobile viewport width (not just a narrower desktop window, actually set a mobile viewport and touch emulation if the tooling supports it).
- A pass with `prefers-reduced-motion` respected, confirming heavy animation is disabled or reduced rather than ignoring the media query.
- A basic keyboard-focus pass, interactive elements should remain reachable and visibly focused even though the page is scroll-driven.
- A full production build (not just the dev server) with zero build errors, confirming the final bundle actually works end to end.
- `scripts/verify-video.mjs` green at both viewports, and `scripts/audit-design.mjs` with an empty FAIL list. These are the two that other agents skip, and they are the two that catch the failures the user actually notices.

If rebuilding for production while a dev server for the same app is still running on the same port, stop the dev server first, running both against the same build output directory can leave the live server serving stale, now-deleted chunks and 404ing on its own JavaScript.

> **Gotcha:** piping a verification script's output through `head` (`node verify.mjs | head -20`) can send SIGPIPE the moment `head` has read enough lines, killing the script mid run and silently truncating a screenshot pass to whatever had completed so far. Redirect to a log file and read that instead: `node verify.mjs > run.log 2>&1; cat run.log`.
