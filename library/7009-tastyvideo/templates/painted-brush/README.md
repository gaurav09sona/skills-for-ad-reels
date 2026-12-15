# painted-brush starter

A self-contained starter for the optional painted brush style
([../../references/styles/painted-brush.md](../../references/styles/painted-brush.md)): p5.js v2 (WEBGL) +
p5.brush v2, rendered by headless Chrome on the GPU.

| File | What it is |
|---|---|
| `painted-core.js` | engine: palette `PAL`, numbers (`span`, `ease`, `easeOut`, `overshoot`, `keyed`, `blendHex`), musical time (`beatTime(n)`, `beatPos`, `beatPulse`, `eighthPulse`, `snap`, `decay`, `shake`), camera (`cameraOn` / `cameraOff` / `viewToScreen`), point lists (`boxPts`, `ovalPts`, `roundBoxPts`, `starPts`), painting (`daub()`, `penLine()`), `flash`, `iris`, captions (`caption`, `popWord`, `stampText`), seeded paper + grain + vignette, and the page API `window.snapshot` / `window.contactSheet` / `window.gpuName` |
| `rig.js` | the chunky `guy(x, y, s, o)` rig: tube limbs as one outline, mitten hands with `holdR/holdL` prop hooks, face from parts, emotes |
| `anim.js` | a starter preset `HERO`, `faceTrack(t, keys)` (squint, take, new face), `groove(style, t)` (beat-locked), `guyAt(...)` |
| `scene.js` | a 4 s demo: snapped pose on a beat, a hero hit with a camera push, take, shake, partial flash and pop-word |
| `studio.html` | the page; open it in Chrome to scrub (not headless: `?t=2.5`) |
| `render.mjs` | stills, contact sheets, resumable JPEG frames, MP4 encode |

```sh
npm install                       # p5, p5.brush, puppeteer-core (uses the installed Chrome)
node render.mjs --t=2.6 --out=out/still.png                         # one PNG (prints the GPU and ms/frame)
node render.mjs --sheet=2.4,2.5,2.6,2.7,2.8,2.9 --cols=3 --out=out/hit.jpg   # contact sheet every 0.1 s
node render.mjs --frames=0:4 --fps=24 --workers=1 --dir=out/anim     # frames (resumable)
node render.mjs --encode --fps=24 --dir=out/anim --out=out/demo.mp4  # silent MP4 (mux sound with the tastyvideo mixer)
```

On Windows `render.mjs` adds `--use-angle=d3d11`; pass `--chrome=<path>` (or set `CHROME`) if Chrome lives elsewhere.
Measured on an RTX 3080: this demo is about 0.7-2 s/frame; a full scene with two characters and props was 2.5-4.5
s/frame. More workers did not help on one GPU (6 workers = no speedup); use 1-2.

Write a new film by replacing `scene.js` (keep `drawWorld(t)` pure in `t`) and adding presets to `anim.js`.
A scene can override `BPM`, `FIRST_BEAT`, `BOIL_FPS` and `DUR` at the top of its file.
Don't name a top-level `function` after a p5 global (`smooth`, `pop`, `push`, `fill`, `line`, `worldToScreen`...):
p5 global mode throws "Cannot redefine property" and `window.ready` never comes. `const` arrow functions are safe.

Libraries: p5.js (LGPL-2.1) and p5.brush (MIT) are installed from npm, not bundled. Fonts (Permanent Marker, Nunito,
SIL OFL 1.1) load from Google Fonts.
