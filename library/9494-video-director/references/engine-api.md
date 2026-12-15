# Engine API

Everything is imported from `./engine/index.js`. Coordinates are film pixels (1920x1080 by
default, y down, text y is the baseline). Times are seconds. The one hard rule: a frame depends
only on time. No `Math.random` (use `rng(seed)`), no timers, no state kept between frames.

## Film

```js
const film = new Film({ width: 1920, height: 1080, fps: 30, duration: 12, look: { vignette: 0.42, grain: 0.055 }, fonts: { key: s => `${s}px Anton` } });
export default film;

film.scene({
  id: 'desk', start: 0,                 // a scene runs until the next scene's start
  draw(g, t, env) { ... },              // g: 2D canvas context, t: seconds since start (can be negative
                                        // or past the end while a transition shows it), env: { T, W, H, s, fps, film }
  captions: [ ... ],                    // drawn on top of this scene, move with it through transitions
  portal: env => ({ x, y, w, h }),      // optional: where a dive goes
  blur: t => 1,                         // optional: sub-frames for in-scene motion blur (8 during a fast camera move)
});
film.transition('sceneId', tr.dive()); // the move INTO that scene
film.pin(caption);                      // caption above all scenes; survives cuts
film.sfx(time, 'riser', 0.3);           // manual sound cue
film.buffer('sceneId', env.T);          // another scene's rendered canvas, e.g. to show on a screen
film.prepare = () => { stills = [film.still('desk', 1.3), film.still('coral', 11.2)]; };
                                        // frozen thumbnails of the film's own scenes, for proof cards.
                                        // still() is only safe inside prepare, never inside a draw.
```

9:16 film: `width: 1080, height: 1920`. Lay every scene out again for it; do not crop.

## Voice clock

```js
const W = await loadWords('./assets/words.json');
W.t('camera')        // start of the first "camera"
W.t('no', 2)         // start of the third "no"
W.end('keyframes')   // end of the word
W.t('maybe', 0, 3.2) // with a fallback when the word may be missing
```
A missing word throws and lists every word in the file. Check `python tools/words.py` output for
how Whisper spelled things ("keyframes" vs "key frames").

## Captions

```js
{ text: 'NO CAMERA.', font: 'key', t: W.t('no'), out: 3.0, x: 130, y: 930, size: 190,
  color: '#fff', rot: -3, align: 'left', anim: 'letters', stagger: 0.028,
  strike: 2.7, strikeColor: ACCENT, strikeDim: 0.55, sfx: 'impact', gain: 0.6 }
```
`anim`: `'rise'` (default for thin), `'letters'` (default for key), `'type'` (default for mono), `'pop'`.
`row(film, { x, y, size, font, out }, [{ text, t }, ...])` returns one caption per word on a line.
`widthOf(film, caption)` measures.

Fonts: `await loadFont('Anton', './assets/fonts/Anton-Regular.ttf')` at the top of `film.js`, before any
`row`/`widthOf` call, because text is measured when the film is defined. To use another face, load it
the same way and pass `fonts: { key: s => `${s}px "Family"` }` to `new Film`. Keep the licence file
next to every font you add.

## Easing and helpers

`ease.{linear,inQuad,outQuad,inCubic,outCubic,inOutCubic,inQuint,outQuint,inOutQuint,inExpo,outExpo,outBack}`,
`prog(t, start, duration)` gives 0..1, `lerp`, `clamp`, `smooth(a, b, x)`, `drift(t, seed, speed)`
gives a slow -1..1 wobble, `rng(seed)`.

## 2D (`ui`)

- `ui.bg(g, W, H, inner, outer, cx, cy, radius)` radial gradient background.
- `ui.code(g, lines, tSinceTyping, { x, y, size, cps, highlight: lineIndex, highlightColor, w })` self-typing, syntax-coloured code.
- `ui.windowFrame(g, { x, y, w, h, title, s: env.s })` window chrome; returns the inner rect.
- `ui.card(g, { x, y, w, h, rot, radius, fill, scale, s: env.s }, (g, w, h) => { ... })` shadowed card.
- Blur and shadow sizes are not scaled by the canvas transform. Multiply them by `env.s` yourself:
  ``g.filter = `blur(${8 * env.s}px)` ``.
- For a whole-scene 2D "camera": `g.translate(W/2, H/2); g.scale(k, k); g.rotate(a); g.translate(-W/2, -H/2);` at the top of `draw`.

## Apps (`apps`)

- `const scr = apps.screen(1280, 720)` offscreen canvas with `.g`; draw an app into it each frame, then `device.show(scr)`.
- `apps.timeline(g, { x, y, w, h, t, accent, preview })` running video-editing app.
- `apps.ide(g, { x, y, w, h, T, typeT, cps, codeSize, lines, highlight, logs: [{ t, text, color }], progress, frameText, preview, strip: [{ img, t }], radius, s: env.s })` running code editor.
- `apps.cursor(g, [{ t, x, y, click }], t, { loop, size })` animated pointer with click ripples.
- `ui.dust(g, W, H, t, { n, seed, size, alpha, color: 'r,g,b', speed })` floating specks.

Flow family: `tr.light`, `tr.ink`, `tr.dust`, `tr.eclipse` (options `push`, `tint`, `amt`, `seed`, `dir`, `from`).
Every transition takes `curve` (default `ease.flow`), `density`, `maxSamples`. Curves: `ease.flow`, `ease.snap`,
`ease.glide`, `ease.settle`, `ease.bezier(x1, y1, x2, y2)`.
Transitions: `tr.dive`, `tr.emerge`, `tr.morph`, `tr.whip`, `tr.slideOff`, `tr.flash`, `tr.flow` (+ presets
`meshWarp`, `zoomWarp`, `spin`, `glide`), `tr.pip`. `stage.pointOf(vec3, env, size)` gives the
`{ x, y, r }` a morph needs. All take `dur`, `lead`, `samples`, `shutter`, `sfx`.

## Smooth 3D kit (`kit`)

`pmat(color, { roughness, metalness, clearcoat, transmission })`, `glow(color)` emissive,
`rbox(w, h, d, radius, color, matOpts)`, `slab(w, h, d, cornerRadius, color, matOpts)` (lies in XY),
`phone({ h })` and `router({ w })` (`.blink(t, burst)`), `cable(points, { r, color })` with `.curve`,
`pulses(curve, { n, size, color })` with `.run(u0, u1, phase)`, `swarm(n, { size, color })` with
`.each((i, obj) => {...})`, `serverAisle({ n, gap })` with `.leds.tick(t, surge)`,
`terrain({ w, d, color, amp })` with `.heightAt(x, z)`, `rock(size, color, seed)`, `cyclorama({ color })`,
`studioLight(scene, { key, pos, target, fill, rim, area })`.
`phone.screen` / any flat screen mesh works with `stage.rectOf` for dive and emerge portals.

Stage options: `env` (reflections + ambient), `ao` (contact shading), `bloom`, `bloomThreshold`,
`dof`, `exposure`, `fog`. Anti-aliasing is 4x whenever any of these is on.

More apps: `apps.chat(g, { w, h, T, name, history, draft, typeAt, cps, sendAt, deliveredAt, incoming: { text, at }, clock })`
(portrait, draw into `apps.screen(720, 1560)`), `apps.packetLog(g, { x, y, w, T, t0, hop, ms })`.
`film.overlay = (g, T, env) => {...}` draws a HUD above everything, through every transition.

## Real light, real surfaces, GSAP type

```js
const HDR = await loadHDR('./assets/hdr/brown_photostudio_02.hdr');
const stage = new Stage({ bg: 0xe9e1d0, hdr: HDR, env: 0.9, ao: true });          // reflections + ambient from the photo
const sea = new Stage({ bg: 0x06131b, hdr: SKY, sky: 0.04, env: 0.3, hdrRot: 2.95 }); // HDRI also as the visible sky
const WOOD = await loadPBR('./assets/tex/wood_table_001', [1.5, 1]);               // { map, normalMap, roughnessMap }
kit.rbox(1.5, 0.05, 0.9, 0.02, 0xc49a74, { roughness: 1, ...WOOD });
```
HDRI brightness is physical: a sky with the sun or moon in shot needs `sky` around 0.03 to 0.06.

Key captions default to `anim: 'slam'`: every letter is a GSAP tween on a paused timeline seeked to
the frame time. Options: `stagger`, `from: 'start' | 'center' | 'end' | 'edges'`, `slamEase` (any GSAP
ease string or CustomEase). `anim: 'letters'` is the old hand-written version. GSAP can drive any
value the same way: build a paused `gsap.timeline()` once, call `tl.seek(t)` inside `draw`.

## 3D

```js
const stage = new Stage({ fov: 32, bg: 0x0d0806, fog: [0x0d0806, 5, 11], exposure: 1.15, dof: { aperture: 0.009, maxblur: 0.012 } });
stage.add(mesh, ...);            // stage.scene and stage.camera are plain Three.js objects
const look = camPath(stage.camera, [{ t: 0, pos: [x, y, z], look: [x, y, z] }, { t: 4, pos, look, ease: 'inCubic' }], t);
// camPath eases out of each key and eases in to the next (ease.glide); equal keys creep instead of parking.
// Per-key ease is ignored except inCubic/outCubic. { curve: true }: continuous curve; { linear: true }: raw per-key eases.
stage.focus = stage.camera.position.distanceTo(look);
stage.render(g, env);            // draws into the frame
stage.rectOf(planeMesh, env);    // frame rectangle of a flat mesh, for dive portals
```
- `bg: null` gives a transparent 3D layer over whatever you drew first (no depth of field in that mode).
- Props: `box(w, h, d, color)`, `device({ kind: 'laptop' | 'monitor', w })` with `.screen` and
  `.show(canvas)`, `bookshelf({ w, h, rows, seed })`, `voxels(cells, { size, color, seed, spread })`
  with `.assemble(0..1)`, `lightRig(scene, { keyPos, target, intensity, fill })`.
- `THREE` is re-exported for anything else (loaders are under `three/addons/`).
- More depth of field: raise `aperture`. Background too busy behind text: raise it further and
  lower the shelf lighting.

## Tools

| Command | Result |
|---|---|
| `python tools/vo.py script.txt [--voice en-US-AndrewNeural --rate=-4%]` | `assets/vo.mp3` draft voice |
| `python tools/words.py` | `assets/words.json` word clock |
| `python tools/sfx.py` | regenerate the sound kit |
| `python tools/music.py 30` | placeholder pad of that many seconds at `assets/music.wav`; replace with a real track for a final |
| `node tools/render.mjs --sheet [--from --to --step 0.25 --cols 6 --scale 0.2]` | contact sheet in `out/` |
| `node tools/render.mjs --strip 5.4 [--span 0.8]` | every frame around a cut |
| `node tools/render.mjs --still 3.2 [--scale 0.5]` | one frame |
| `node tools/render.mjs --scale 0.5 --out out/preview.mp4` | preview with sound |
| `node tools/render.mjs --out out/final_v1.mp4` | final, 1080p, -14 LUFS |
| `node tools/render.mjs --serve` | scrub and play in a browser tab |

A film that fails to load prints the page error. Speed reference: about 12 frames per second at
1080p, so a 30 second film renders in roughly 75 seconds.
