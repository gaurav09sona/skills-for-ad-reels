# Motion engine

## Contract

Every composition exposes four globals:

```js
window.READY = false;   // true only after fonts, images, audio decoded
window.END = 62.4;      // exact film duration in seconds
window.EV = [           // timing events, sorted by t
  { t: 0.0, type: "scene", id: 1 },
  { t: 0.8, type: "vo", text: "Why is the night sky dark?" },
  { t: 1.2, type: "anim", target: "guide", action: "point" }
];
window.seek = (t) => { /* draw frame at t, pure function */ };
```

`seek(t)` must be idempotent and independent of call order. Rendering frame 900 directly must match
frame 900 during playback.

Optional but strongly recommended:

```js
window.auditBoxes = (t) => [
  { id: "title", kind: "text", x: 320, y: 90, w: 760, h: 120 },
  { id: "guide", kind: "character", x: 660, y: 500, w: 240, h: 360 }
];
```

The overlap auditor uses these screen-space boxes. Expose every text block and every character head
or body at minimum. Boxes may be approximate; they must not be absent.

## Determinism rules

- No `Date.now`, `performance.now`, `requestAnimationFrame` inside `seek`.
- No `Math.random` at render time. Use a seeded PRNG or `hash(index)`.
- All assets decoded and fonts loaded before `READY = true`.
- No CSS transitions or animations driving visible state.
- Audio never drives frame timing; alignment data is baked into `EV`.
- Round frame indices, not times: `t = frame / fps`.
- Every scene starts from a full reset of the properties it animates. Never inherit state from the
  previous scene or from a previous seek call.
- One owner per animated element. Do not mix a CSS entrance and a timeline tween on the same node.

## Project skeleton

Start from `assets/timeline-starter/index.html`. It includes the camera, easing, layered scene,
character rig, seek bar, chapters, keyboard navigation, and audit boxes.

```js
const cameraAt = (t) => ({
  x: 960 + 40 * easeInOut(span(t, 0, 6)),
  y: 540,
  zoom: 1 + 0.08 * easeInOut(span(t, 0, 6))
});

function applyCamera(cam, parallax = 1) {
  const z = 1 + (cam.zoom - 1) * parallax;
  ctx.setTransform(z, 0, 0, z, 0, 0);
  ctx.translate(960 - cam.x * parallax, 540 - cam.y * parallax);
}
```

Draw order: background (parallax 0.15–0.3), midground (0.5–0.7), foreground (1.0), UI/text (screen
space). Apply the same camera math to every layer with different parallax factors.

## Easing and springs

```js
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const span = (t, a, b) => clamp((t - a) / (b - a), 0, 1);
const easeInOut = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
const easeOut = (t) => 1 - Math.pow(1 - t, 3);
const easeOutBack = (t) => 1 + 2.2 * Math.pow(t - 1, 3) + 1.2 * Math.pow(t - 1, 2);
const spring = (t, freq = 3.4, damp = 6) => 1 - Math.exp(-damp * t) * Math.cos(freq * Math.PI * t);
```

Use springs for entrances and landings, cubic ease for camera, linear only for continuous drift.
Large objects get longer durations and lower overshoot than small ones.

## Animation principles in code

| Principle | Implementation |
| --- | --- |
| Anticipation | prepend a 0.10–0.18 s opposite offset before the main move |
| Squash and stretch | scale x/y inversely around the contact point, preserve area |
| Overshoot | spring or `easeOutBack` on arrival, settle within 0.3 s |
| Follow-through | drive wings, antennae, cloth from a delayed, damped copy of body motion |
| Stagger | offset child entrances by index × 0.06–0.12 s |
| Secondary motion | particles, blinking lights, swaying plants, smoke, liquid ripple, glow pulse |
| Appeal | asymmetric poses, one emotion per beat, no mirrored limbs |

Character defaults: head rotation ±3–8°, blink every 2.5–4 s with a 0.12 s close, body bob 2–5 px,
gesture begins 0.1 s before the matching word.

Deterministic blink:

```js
const blink = (t, seed) => {
  const period = 2.5 + hash(seed) * 1.5;
  const local = (t + hash(seed + 1) * period) % period;
  return local < 0.12 ? Math.sin((local / 0.12) * Math.PI) : 0;
};
```

## Camera grammar

- Establishing: wide, slow drift, 1.0 → 1.03.
- Push-in: 1.0 → 1.08–1.15 over 2–4 s, ease in-out.
- Pullback: reveal scale, 1.15 → 0.95, slower at the end.
- Pan/track: move x with the character, background at 0.3× speed.
- Crash zoom: 1.0 → 1.35 in 0.25 s, only on a reveal.
- Never zoom on every shot. Vary hold, travel, and direction.

## Transitions

Implement as pure time functions over a 0.25–0.6 s window:

- Hard cut: swap at the frame boundary.
- Whip pan: translate both scenes, directional smear on the outgoing layer.
- Object wipe: a foreground shape crosses and masks the cut.
- Color wipe: a solid fills the frame, next scene emerges from it.
- Scale transition: zoom into a circular detail that becomes the next scene.
- Shape morph: interpolate matched silhouettes; only for related objects.

No transition may exist without a narrative reason. No random transitions.

## Text

Draw in screen space after camera transforms. Use loaded webfonts. Animate with scale pop (0.85 →
1.02 → 1.0), stagger words by 0.05 s, or mask reveal. Keep titles inside safe margins (5%). Never
cover a face or the focal prop.

## Player

A seekable preview is part of the deliverable, not a dev extra. The starter exposes:

```js
window.__film = {
  seek(t), play(), pause(), toggle(),
  duration: END,
  chapters: [0, 4.2, 11.0],
  sceneAt(t)
};
```

Chrome: progress bar with click-to-seek, chapter ticks, prev/next, space to play, arrows to step,
`?t=` to freeze a frame, `?play` to autoplay. Reduce motion: start paused if the OS asks for it.
The player is allowed to use wall-clock; `seek` is not.

## Performance

- Pre-render static plates to offscreen canvases.
- Group particles into one path or one sprite batch.
- Avoid per-frame image decode, gradient recreation, and shadow blur on large areas.
- Target < 40 ms per frame at 1920×1080 in headless Chromium.
- Cache text layout when the string and font have not changed.

## Frame capture

`assets/timeline-starter/render.mjs` drives Playwright.

```bash
node render.mjs                          # full film, skip existing frames
FPS=60 START=0 END=6 node render.mjs     # half-res-style animatic range
WORKERS=4 node render.mjs                # parallel pages
```

Rules that prevent drift and blur:

1. Render at native target resolution. Never capture small and upscale.
2. Drive time explicitly with `seek(frame / fps)`; never rely on screenshot timing.
3. Write `frames.json` with each frame's logical time and index.
4. Skip frames that already exist so a failed run resumes instead of restarting.
5. Encode from the numbered sequence, not from a screen recording.
6. Delete or archive frames only after the MP4 verifies.

If Playwright is unavailable, use an installed Chrome/Edge with the same seek-and-screenshot loop
and report which path was used.
