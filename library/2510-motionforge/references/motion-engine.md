# Motion engine — architecture and the "why"

Every decision here was wrong once before it was right. The "why" matters more
than the code.

## File structure

```
project/
├── index.html          all scene markup + SVG motion-blur filters + inlined window.CONFIG
├── project.config.json editable source of truth (inlined into index.html at build)
├── assets/             transparent PNG cutouts, clips, audio
└── (optional working files)
    css/app.css         color tokens, scene layout, hidden initial states
    js/three-scene.js   state-driven WebGL world (background, particles, ornaments, bloom)
    js/timeline.js      the ONLY place time is written (GSAP master timeline)
    js/util.js          splitChars + blurTween (directional motion blur)
    js/main.js          glue: fit stage, render loop, control panel
```

The deliverable is a single `index.html` with CSS and JS inline (so it opens
under `file://`). The split layout above is a working convenience once scenes
exceed 3; collapse it into one file to ship.

## The stage: pinned 1920×1080, then scaled

```css
#stage{position:fixed;left:50%;top:50%;width:1920px;height:1080px;
  transform:translate(-50%,-50%) scale(var(--fit));overflow:hidden}
```
```js
const s = Math.min(innerWidth/1920, innerHeight/1080);
```

**Why:** composition must not change with the window size. A position approved
on a 27" monitor must be identical when recorded. Window size changes zoom only,
not layout. For 9:16 set the stage to 1080×1920, for 1:1 to 1080×1080; every
recipe still works.

## The camera rig `#world`

```
#stage
└── #world            ← camera rig: SCALED/TRANSLATED by the timeline
    ├── <canvas>      ← WebGL (3D background)
    ├── .bgfx         ← gradient overlay (screen blend)
    └── #dom          ← all text/UI scenes
├── .leak             ← light leak: OUTSIDE world, topmost layer
├── .vignette, .grain
```

**Why the world wraps the canvas too:** when the camera zooms, both the text AND
its background must scale. Zooming only the text layer feels fake; zooming the
whole world feels like a camera. The light leak must be OUTSIDE the world: it is
light in front of the lens, not part of the world.

## State-driven WebGL

The Three.js scene knows nothing about time. It exposes one object:

```js
const S = {
  grid: 0, dust: .5, nebula: .6, stars: 0, tunnel: 0, flow: 0,
  camX: 0, camY: 0, camZ: 16, camRoll: 0, bloom: .85, shake: 0,
  heroO: 0, heroS: 1, heroX: 0, heroY: 0, heroZ: 6,
};
```

The GSAP timeline tweens those numbers. `render(t)` takes `t = tl.time()`.

**Why:** one source of truth for time. Scrub, pause, and automated export are
all correct because WebGL has no clock of its own.

**The `flow` rule:** flowing things (tunnel, particle rain) are stored as a
DISTANCE that is tweened (`flow: '+=300'`), and each particle's position =
`(seed + flow*speed) % span`. Never `pos += speed*dt` — that is accumulation
that makes scrub and export non-reproducible.

## Timeline: absolute seconds

The GSAP master timeline is `paused`, and every scene is placed at an absolute
second (`tl.to(..., at)`). The config's `scenes[].start` maps directly to those
`at` values. Nothing is chained by relative offsets that drift when a duration
changes.

## Determinism (Law #2), concretely

Banned in the render path:
- `Date.now()`, `performance.now()`, `Math.random()` per frame.
- `setInterval` / `setTimeout` driving visuals.
- Accumulation (`x += v*dt`).

Allowed and encouraged:
- `f(t)` where `t = tl.time()`: sines for shimmer and shake, `slice()` for
  typing, tweened distances for flow.
- Seeded randomness computed once at setup (particle seeds), then read as
  `sin(t + seed)`.

The payoff: `OPENER.seek(t)` gives the exact same frame every time, so
`snap.mjs` verification and `export-frames.mjs` MP4 are frame-accurate.

## The seek contract

The page exposes `window.OPENER = { tl, DURATION, seek, ready }`. `seek(t)`:

```js
const seek = t => { tl.pause(); tl.time(t, false); if (gsap.ticker.tick) gsap.ticker.tick(); render(t); };
```

It pauses, sets the time, forces GSAP to write styles now (rAF can be throttled
in a hidden tab), and renders. `snap.mjs` and `export-frames.mjs` call it (and
`seekFrame` when video clips are present, to wait for the clip frame).

## Player, autoplay, loop

The default deliverable has no on-screen player. It autoplays on open and loops
(`onComplete → play(0)`). Hidden controls: R restart, Space pause. The scrub
panel appears only with `?debug=1`; `?clean=1` holds autoplay for export. With
audio, try `play()` directly; if the browser blocks it, hold at frame 0 and
start on the first click — with no "tap to start" text.

## Common traps (and cures)

| Symptom | Cause | Cure |
|---|---|---|
| Whole frame glows white | low bloom threshold + additive layers | threshold ≥ .5; background NormalBlending |
| Element appears before its animation | a CSS selector more specific than the initial `opacity:0` | don't write opacity in a more specific selector; let GSAP set the final value |
| JS edits "have no effect" | browser caches the module | no-store dev server (`serve.py`) |
| 3D ornament becomes a white line | a flat object rotated fully on Y | sine wobble, not full rotation |
| Blur tail clipped | default filter region 110% | x/y -70%, width/height 240% |
| Text looks "dark/dull" | stacked glow eating contrast | remove title glow, full white |
| Bright band cutting text at the horizon | grid lines pile up at the meeting point | fade the grid before the horizon |
| Scrub gives different frames | randomness/accumulation in render | see the determinism bans |
| Text breaks/wrong width on split | split before the font loaded | wait for `document.fonts.ready` |
| Letter/pill "flash" before entry | `set(autoAlpha:1)` then `fromTo(...immediateRender:false)` a few frames later | initial state of `.ch`/`.hl-t` = `opacity:0` in CSS, not just the wrapper |
| Control card jitters width as a number runs | proportional digits (1 narrower than 8) | `font-variant-numeric:tabular-nums` + `min-width` |
| Scrub screenshot is one step behind | GSAP writes styles lazily on the next tick, canvas waits for rAF | use `OPENER.seek(t)` = `tl.pause(); tl.time(t); gsap.ticker.tick(); render(t)` |
