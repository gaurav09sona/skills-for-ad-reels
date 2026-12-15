# Phase 3 · Build the engine

This is the part of the build that stays constant regardless of subject. A resume reel and a product film use the exact same scroll engine, video engine, and positioning math, only the content and design tokens change.

**Required stack:** Next.js (App Router) + vanilla CSS + `lenis` for smooth scrolling. This is Contract 1 and it is not a suggestion; [preflight.md](preflight.md) covers why a static page or a different bundler cannot deliver what this skill promises, and Phase 0 gates on it. Vanilla CSS specifically because this kind of page lives or dies on precise, hand-tuned transforms and transitions that a utility framework fights rather than helps.

**The video engine described below is the happy path only.** It is necessary and it is not sufficient. Every rung of the fallback ladder, the frame-paint watchdog, and the recovery handlers live in [video-playback.md](video-playback.md), and a build that implements this section without that one will blank on somebody's phone. Read them together.

Package note: `@studio-freight/lenis` is deprecated. Install `lenis`.

## Suggested file layout

```
app/          layout · page · globals.css
lib/          content.js (all copy + timing, one file) · scroll.js (engine)
components/   VideoStage · Preloader · Hud · ChapterRail
              Beat · Pivot · Marquee · HorizontalGallery · Hotspots
              InteractiveControl · SpecGrid · Cursor
public/       video/*.mp4 · stills/*.jpg · stills/ladder/*.webp · poster.jpg
```

## One shared scroll loop, subscribers, zero re-renders

Non-negotiable for smoothness. A single provider owns the smooth-scroll instance and one `requestAnimationFrame` loop holding a `Set` of callbacks. Components subscribe and **write directly to the DOM through refs**, React must never re-render in response to scroll position, or the page will visibly stutter under any real content load.

```js
const loop = (time) => {
  lenis.raf(time);
  state.y = lenis.scroll;
  for (const fn of state.subs) fn(state);
  raf = requestAnimationFrame(loop);
};
```

Hold each subscriber's callback in a ref so a parent re-render never leaves the loop calling a stale closure:

```js
export function useScrollSub(cb) {
  const held = useRef(cb);
  held.current = cb;
  useEffect(() => {
    const fn = (s) => held.current(s);
    engine.current.subs.add(fn);
    return () => engine.current.subs.delete(fn);
  }, [engine]);
}
```

## Measure once, read every frame

Never call `getBoundingClientRect()` inside the scroll loop, it forces layout and will tank frame rate immediately. Cache each element's document offset in a `useLayoutEffect`, and refresh the cache on `ResizeObserver`, `window.resize`, and `document.fonts.ready`. Observe **`document.body` as well as the element itself**, sections elsewhere on the page can resize and shift this element's position without the element itself ever changing size, and a cache that only watches itself will silently go stale.

## The blob-fetch video engine

Standard HTTP range requests break reliable seeking, so the whole video is fetched as a blob before the page becomes interactive.

- Stream the response body and count bytes against the `Content-Length` header to drive an honest 0–100% loading bar. Fall back to `response.blob()` if the header is absent.
- Pick a smaller mobile master via `matchMedia('(max-width: 820px)')` before fetching, so mobile visitors don't download the desktop file.
- On `loadedmetadata`, set `currentTime = 0.001` and run a `play()` → `pause()` pair immediately. This primes the decoder so the very first seeks land instantly instead of showing a blank frame.
- **Coalesce seeks.** Writing `currentTime` on every animation frame will lock up mobile decoders on a fast scroll. Keep at most one seek in flight and at most one pending:

```js
const apply = (t) => {
  if (s.busy) { s.pending = t; return; }
  s.busy = true;
  s.applied = t;
  s.timer = setTimeout(settle, 260); // watchdog, some browsers drop `seeked`
  video.currentTime = t;
};
video.addEventListener('seeked', settle);
```

- Lerp toward the scroll-derived target time at roughly **0.085** per frame, snap when the remaining delta is under ~0.001s, and only issue a new seek when the delta exceeds about 1/90th of a second (finer than a typical source frame, so no wasted seeks).
- Run this lerp in its **own** `requestAnimationFrame` loop, separate from the scroll subscriber, so the picture keeps easing toward its target even after the user stops scrolling.
- Whatever gesture dismisses the preloader (a "begin" button, etc.) should also trigger a `play()`/`pause()` pair, it doubles as the user-gesture unlock some mobile browsers require before allowing programmatic video playback at all. Give that control a `data-begin` attribute; `scripts/verify-video.mjs` looks for it.
- **Wrap all of the above in the fallback ladder from [video-playback.md](video-playback.md).** In particular, never `await video.play()` without a `catch`: iOS Low Power Mode rejects it, and an unhandled await there is the literal cause of "the video just doesn't play".

## Scroll segments and horizontal interludes

This is the structural idea that makes the page feel built rather than like a video with captions on top.

Cut the trimmed footage into **2 to 4 scroll segments**, split on real structural boundaries identified in the Shot Map (an act break, a tonal shift, a location change), not on arbitrary time intervals. Between segments, the video **holds its last frame, blurs slightly, and dims**, and the page moves **sideways** instead of continuing to scrub. Film, then explore, then film again.

```js
export const SEGMENTS = [
  { id: 'opening',  from: 0,    to: 17.3, vh: 520, act: 'I'   },
  { id: 'core',     from: 17.3, to: 42.2, vh: 780, act: 'II'  },
  { id: 'closing',  from: 42.2, to: 52.6, vh: 380, act: 'III' },
];
```

Pace at roughly **30vh of scroll per second of film** as a starting point, then reduce by about a third on mobile viewports where users scroll faster and have less patience for a long unbroken film section.

The video-stage component resolves scroll position to film time: inside a segment, interpolate normally. In the gap *between* two segments, hold the outgoing segment's `to` time and drive a `focus` value from 1 down to 0 and back up, feeding blur, brightness, and scale on the video so it visibly recedes while the horizontal content takes over.

> **Placement lesson:** end a segment *just before* a hard cut or title card, not exactly on it, otherwise the interlude sits frozen on a black or transitional frame instead of a live shot. See the failure-modes reference for the concrete version of this bug.

## Author in timecode, render in scroll space

The single most valuable trick in the whole architecture. Every line of copy, every "beat", carries the exact second of footage it belongs to, not a scroll pixel offset. Layout converts:

```js
pos = ((beat.t - segment.from) / (segment.to - segment.from)) * 100
```

```css
.beat {
  position: absolute;
  top: calc(50vh + (var(--pos) / 100) * (100% - 100vh));
}
```

That `100% - 100vh` term is exactly the same scroll travel the video is being seeked over inside that segment, so a beat is dead-centre on screen at the exact instant its corresponding frame is on screen, at any viewport height. Retiming the whole film to feel faster or slower is a single number change in the segment definition; every beat repositions itself automatically. Copy can never drift out of sync with the picture, because it was never authored against scroll position in the first place.

## Adaptive fade windows

*The single fix that matters most for this kind of page.*

A fixed fade window (say, always fading a beat in and out over a fixed number of viewport-heights) fails because beats are spaced by the **edit**, not by a grid. During a fast sequence of cuts, several beats end up on screen simultaneously and the page looks visually broken. During a slow, held shot, a single beat's text hangs alone for far longer than it needs its fade to last.

Instead, give every beat a fade window sized to **half the distance to its nearest neighboring beat**, expressed as a fraction of that segment's total scroll travel:

```js
const nearest = Math.min(thisBeat.t - prevBeat.t, nextBeat.t - thisBeat.t);
const half = nearest / 2 / (segment.to - segment.from);
```

```js
const win = clamp(half * travel, viewportHeight * 0.18, viewportHeight * 0.5);
const d = (elementCenter - viewportCenter) / win;       // 0 = centred, ±1 = fully gone
const opacity = ease(clamp(1 - Math.abs(d)));
el.style.opacity = opacity;
el.style.transform = `translate3d(0, ${d * 34}px, 0)`;
el.style.filter = opacity > 0.985 ? 'none' : `blur(${(1 - opacity) * 5}px)`;
el.style.visibility = opacity < 0.01 ? 'hidden' : 'visible';
```

Because a neighboring beat sits at exactly `2 × win` away, it's already at zero opacity by the time this beat reaches full opacity at its centre. Overlap is eliminated by construction rather than by trial and error, and copy automatically inherits the rhythm of the edit, fast cuts get fast, brief text; slow holds get a longer, more lingering read. On a past build this took the worst-case number of simultaneously-legible text blocks from 4 down to 1.

Always set `visibility: hidden` (not just `opacity: 0`) below a small threshold, a fully transparent element still intercepts pointer events and still costs paint.
