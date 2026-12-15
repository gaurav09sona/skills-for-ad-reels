# Phase 3b · The picture never blanks and never freezes

This is Contract 2 from [SKILL.md](../SKILL.md). It gets its own phase because it is the failure that most damages the work: the visitor scrolls, and the picture sits there white, or black, or frozen on one frame. Everything else on the page can be perfect and the site is still broken, because the one thing it promised is that scrolling moves the film.

It cannot be fixed by being careful, because it is not one bug. It is at least eleven, and most of them only appear on someone else's device:

| cause | where it bites |
| --- | --- |
| `playsinline` missing | iOS Safari refuses to render inline and hands the video to the fullscreen player |
| element not actually muted | autoplay and programmatic priming are blocked, so the first seek paints nothing |
| blob fetch fails (CORS, offline, quota) | there is no `src` at all, so the stage is empty |
| decoder never primed | the first seeks land on an undecoded frame and show blank |
| seek issued before `readyState >= 1` | silently ignored, the picture never moves off frame zero |
| `currentTime` written while `seeking` is already true | dropped, and if the code is waiting on `seeked` it deadlocks |
| `seeked` never fires | some browsers drop it, the coalescer stays `busy` forever and the film freezes |
| tab backgrounded, then restored | the decoder was released, the element repaints blank until forced to re-seek |
| bfcache restore (back button) | same, plus the scroll engine may resume at a stale offset |
| iOS Low Power Mode | `play()` rejects outright, so any pipeline that awaits it never continues |
| iOS memory ceiling on a large blob | decode fails partway through with no useful error |

Being careful does not survive that list. The picture has to be **engineered** so that it keeps moving even when video decoding is completely dead.

---

## 1. The element contract

```jsx
<video
  ref={videoRef}
  muted
  playsInline
  preload="auto"
  disablePictureInPicture
  disableRemotePlayback
  poster="/stills/poster.jpg"
  className="stage-video"
/>
```

Then, in an effect, set the properties as well as the attributes. React does not reliably reflect `muted` to the DOM property, and a video that is not muted at the property level is treated as unmuted by autoplay policy:

```js
const v = videoRef.current;
v.muted = true;
v.defaultMuted = true;
v.playsInline = true;
```

Two layout rules that are easy to violate by accident:

- **Never `display: none` the video stage,** and never `visibility: hidden` it. Several browsers stop decoding for an element that is not being painted, and you get a blank on the way back. If the stage must be hidden during a horizontal interlude, use `opacity: 0` with `pointer-events: none`, and keep it in the layout.
- **The element must have non-zero layout size** at all times, for the same reason.

The `poster` is not decoration. It is the floor of the fallback ladder: if literally everything else fails, the visitor still sees a real frame from the film rather than a void.

## 2. The fallback ladder

Four rungs. Implement all four. The build is not done when the happy path works; it is done when rung four works.

```
1  blob URL from a full fetch          fastest, most reliable seeking
2  direct src, ordinary range requests works when blob is blocked or memory-capped
3  forced reload and re-seek           recovers a released or wedged decoder
4  scroll-driven still sequence        works with video decoding entirely dead
```

**Rung 1, the blob.** Stream the response, count bytes against `Content-Length` for an honest progress bar, and pick the mobile master before fetching (see [architecture.md](architecture.md)). Wrap the whole thing so a failure falls through instead of throwing into nothing:

```js
async function loadSource(video, url) {
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(res.status);
    const blob = await res.blob();
    video.src = URL.createObjectURL(blob);
    return 'blob';
  } catch {
    video.src = url;          // rung 2, let the browser range-request it
    return 'direct';
  }
}
```

Revoke the object URL on unmount, `URL.revokeObjectURL(video.src)`, or a route change leaks the whole file.

**Rung 2 also covers the iOS memory ceiling.** A mobile master over roughly 12 MB is where blob decode starts failing on older iPhones. Keep to the budget in [encoding.md](encoding.md) and rung 2 stops being needed in practice, but keep it anyway.

## 3. Prime the decoder, without depending on it

```js
async function prime(video) {
  video.currentTime = 0.001;
  try {
    await video.play();
    video.pause();
  } catch {
    // iOS Low Power Mode, or no user gesture yet. Not fatal.
    // The seek path still works; do not block the pipeline on this.
  }
}
```

The `catch` is the important part. A pipeline that awaits `play()` without catching stalls forever in Low Power Mode, and the symptom the user reports is "the video just doesn't play."

Run the same `play()` then `pause()` pair on whatever gesture dismisses the preloader. That doubles as the user-gesture unlock some mobile browsers require before allowing programmatic playback at all.

## 4. Seek coalescing with a watchdog that escalates

The coalescer in [architecture.md](architecture.md) keeps at most one seek in flight. Its watchdog exists because `seeked` is genuinely dropped by some browsers, and without it the film freezes permanently on one frame. Here it also becomes the escalation trigger:

```js
const EPS = 0.0009;   // nudge, so a repeat seek is not deduped as "same time"

function apply(t) {
  const v = videoRef.current;
  if (!v || v.readyState < 1) { s.pending = t; return; }   // not seekable yet
  if (v.seeking || s.busy) { s.pending = t; return; }

  s.busy = true;
  s.applied = t;
  clearTimeout(s.timer);
  s.timer = setTimeout(() => onStuck(t), 320);
  v.currentTime = t;
}

function settle() {
  clearTimeout(s.timer);
  s.busy = false;
  s.misses = 0;
  if (s.pending != null) { const t = s.pending; s.pending = null; apply(t); }
}

function onStuck(t) {
  s.busy = false;
  s.misses = (s.misses || 0) + 1;
  const v = videoRef.current;
  if (s.misses === 1) { apply(t + EPS); return; }            // nudge
  if (s.misses === 2) { v.load(); apply(t); return; }        // rung 3
  if (s.misses === 3 && s.mode === 'blob') {                 // rung 2
    v.src = SRC_URL; v.load(); apply(t); s.mode = 'direct'; return;
  }
  engageStillMode();                                          // rung 4
}

video.addEventListener('seeked', settle);
video.addEventListener('error', () => onStuck(s.applied ?? 0));
video.addEventListener('stalled', () => onStuck(s.applied ?? 0));
```

Note `readyState < 1` queues rather than discards. Discarding is how the picture ends up stuck on frame zero: the early seeks are thrown away and nothing re-issues them.

## 5. Prove frames are actually painting

A `seeked` event means the browser thinks it seeked. It does not mean a frame reached the screen. `requestVideoFrameCallback` does mean that, where it exists:

```js
function watchPaint(video, onFrame) {
  if (typeof video.requestVideoFrameCallback !== 'function') return () => {};
  let live = true;
  const tick = (now, meta) => {
    if (!live) return;
    onFrame(meta.mediaTime);
    video.requestVideoFrameCallback(tick);
  };
  video.requestVideoFrameCallback(tick);
  return () => { live = false; };
}
```

Firefox does not implement it, so treat its absence as "unknown", never as "broken".

For the blank case specifically, sample the picture itself. Draw the video into a tiny offscreen canvas and measure variance; a genuinely blank frame is a flat colour:

```js
const probe = document.createElement('canvas');
probe.width = 32; probe.height = 18;
const pctx = probe.getContext('2d', { willReadFrequently: true });

function isBlank(video) {
  try {
    pctx.drawImage(video, 0, 0, 32, 18);
    const d = pctx.getImageData(0, 0, 32, 18).data;
    let min = 255, max = 0;
    for (let i = 0; i < d.length; i += 4) {
      const l = (d[i] * 299 + d[i + 1] * 587 + d[i + 2] * 114) / 1000;
      if (l < min) min = l;
      if (l > max) max = l;
    }
    return max - min < 4;        // flat within noise, treat as blank
  } catch {
    return false;                 // tainted canvas, cannot tell, do not escalate
  }
}
```

Keep the video and stills same-origin under `public/` so this never taints. If it does taint, the `catch` deliberately returns `false`: an unknown is not a licence to tear down a working video.

Sample it a few times per second **only while the scroll is moving**, and escalate after three consecutive blank readings, not one. A single blank sample during a legitimate hard cut to black in the footage is normal, and tearing down the decoder because the film cut to black would be its own bug.

## 6. Recover on visibility and history restores

Two events, both cheap, both fix a real blank:

```js
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) apply(s.applied + EPS);   // force a repaint
});
window.addEventListener('pageshow', (e) => {
  if (e.persisted) { videoRef.current?.load(); apply(s.applied ?? 0); }
});
```

The `+ EPS` matters. Re-seeking to the identical `currentTime` is frequently a no-op, so the blank stays on screen.

## 7. Rung four, the still-frame scrubber

This is what makes the guarantee real rather than aspirational. Phase 2 harvests a still ladder alongside the masters: one frame every **0.4 s** of usable footage, 640 px wide, WebP:

```bash
mkdir -p public/stills/ladder
ffmpeg -v error -y -i public/video/scrub.mp4 \
  -vf "fps=2.5,scale=640:-2:flags=lanczos" -q:v 72 \
  public/stills/ladder/f%04d.webp
```

At 2.5 fps a 53 second film is about 133 files and well under 2 MB in total, and no byte of it is fetched unless the ladder engages.

```jsx
<img
  ref={stillRef}
  className="stage-still"
  alt=""
  aria-hidden="true"
  decoding="async"
/>
```

```js
function engageStillMode() {
  if (s.stillMode) return;
  s.stillMode = true;
  stageEl.dataset.mode = 'stills';     // CSS fades the video out, the img in
  console.warn('[stage] video decode unrecoverable, scrubbing stills');
}

// in the same lerp loop that drives currentTime:
function paintStill(t) {
  const i = Math.min(LADDER_COUNT, Math.max(1, Math.round(t * 2.5) + 1));
  if (i === s.stillIndex) return;
  s.stillIndex = i;
  stillRef.current.src = `/stills/ladder/f${String(i).padStart(4, '0')}.webp`;
}
```

The browser caches each frame after first paint, so a second pass over the same stretch is instant. The result is a page that still **scrubs a moving picture in response to scroll** on a device where video decoding is entirely unavailable. It is visibly lower fidelity, and it is not blank and not frozen, which is the whole point.

Do not preload the ladder eagerly. It is dead weight on the 99% of sessions where the video works.

## 8. The other kind of static

"The picture does not move" is sometimes not a decoder problem at all. Three non-video causes, all of which look identical to the visitor:

- **The scroll subscriber is not firing.** The lenis instance was created but never driven by a `requestAnimationFrame` loop, so `scroll` never updates. Check that the loop calls `lenis.raf(time)` every frame.
- **The lerp loop is not running.** The film time eases toward its target in its **own** rAF loop, separate from the scroll subscriber. If it only advances inside the scroll callback, the picture stops the instant the user stops scrolling instead of settling.
- **Cached element offsets went stale,** so the scroll-to-time mapping collapsed to a constant. Refresh on `ResizeObserver`, `window.resize` and `document.fonts.ready`, and observe `document.body` as well as the element.

Assert the mapping directly rather than trusting it: log the derived film time at three scroll positions and confirm it actually changes.

## 9. Prove it, do not assert it

`scripts/verify-video.mjs` is the acceptance test for this whole phase. It drives a real browser, jumps to a spread of scroll positions, captures the painted video frame at each, and fails on either of the two symptoms:

- **blank**: a frame whose luminance range is flat
- **frozen**: two consecutive sampled positions whose frames are identical

Run it at a desktop viewport and at a mobile viewport. Both must pass before handover. A build that has not run it has not satisfied Contract 2, regardless of how it looked when you scrolled it by hand.
