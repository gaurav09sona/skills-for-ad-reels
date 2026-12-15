# pixel-art starter

A self-contained starter for the optional pixel-art style
([../../references/styles/pixel-art.md](../../references/styles/pixel-art.md)): plain JavaScript drawing every
pixel into an indexed buffer at **native 320x180**, scaled **6x nearest-neighbour** to 1920x1080 by ffmpeg. No
images, no sprite sheets, no libraries, no canvas paths (so no anti-aliasing). Renders are fast: about 10 s on a
desktop CPU for 12 s of video.

| File | What it is |
|---|---|
| `pixel-core.js` | engine: indexed buffer (`px`, `rect`, `disc`, `get`, `clear`), `usePalette()`, Bayer `dith()`, `hash` / `mulberry32` / `pnoise`, `skyBands()`, `mistBand()`, `clamp` / `ph` / `lerp` / eases / `cyc()` / `stepT()`, sprite builder (`Spr`, `sp`, `srect`, `sell`, `smap`, `sline`, `shadeDir`, `finish`, `blit`, `rim`, `silhouette`), lighting (`setLit`, `rampMap`, `lightPass`, `mapAll`), impact kit (`flashFrame`, `SHAKE`, `shakeOffset`, `shakeBuf`, `burst`, `shockRing`, `popNumber`), bitmap fonts (`FONT_SMALL` 3x5 A-Z/0-9, `FONT_BIG` 5x7 digits, `text()`, `textWidth()`), output (`exposeScene`, `toImageData`, `frameRGBA`, `framePNG`, `sheetPNG`) |
| `scene.js` | a 5 s demo loop: a knight idles, winds up and strikes a training dummy (flash frame, shake, straw burst, damage number, HP bar with lag); swinging lanterns that light the yard, drifting clouds, falling leaves, plume flutter |
| `studio.html` | the page. Open it in Chrome to watch the loop live; `?t=1.85` holds one time; `?sheet=0,1.8,1.9&cols=3&scale=2` builds a contact sheet |
| `render.mjs` | sheet / still / video / QA (uses `playwright-core` from the skill's `scripts/node_modules` or `PW_CORE`, and the installed Chrome or `CHROME`) |
| `sheet-headless.sh` | contact sheet with headless Chrome only (no Node deps; Linux, macOS or WSL) |
| `examples/rpg-loop.js` (+ `.html`) | the full 12 s ruins action-RPG loop this starter was extracted from (standalone, its own copy of the engine): charge, release, impact, stagger, MP drain/refill, cooldown sweep, wyvern, aurora, mist, dithered light rings |

```sh
node render.mjs --sheet=0,1.3,1.8,1.85,1.88,1.95,2.3,4.95 --cols=4 --scale=2 --out=out/sheet.png   # look first
node render.mjs --still=1.85 --out=out/still.png             # one 1920x1080 PNG
node render.mjs --video --out=out/demo.mp4                   # whole loop, H.264 yuv420p, about 1 s per 5 s of video
node render.mjs --qa=out/demo.mp4                            # 6x6 block purity + loop seam
```

## Rules of the format

- **Native 320x180, 6x integer scale, nothing else.** Draw only with `px()` (it rounds to whole pixels). Positions
  are integers every frame: compute motion in floats, `Math.round` at the end. No sub-pixel drift, no rotation of
  sprites (fake it with row shear, see `blitSheared` in `scene.js`, or with extra pose drawings).
- **Scaling happens once, at the end, nearest-neighbour.** `render.mjs` pipes native RGBA frames to ffmpeg with
  `-sws_flags neighbor` and `scale=1920:1080:flags=neighbor,format=yuv420p`. 6 is even, so yuv420p chroma blocks
  stay aligned and pixels stay crisp. Never upscale in the page with `drawImage` smoothing.
- **Named palette, 24-32 colours.** `usePalette({...})` once; every pixel is a palette name. A colour not in the
  palette throws (that is the point).
- **Loops:** `render(t)` must be pure in `t` and wrap with `mod(t, LOOP)`. Every ambient cycle's period divides
  the loop (5 s loop: 5, 2.5, 1.25, 1, 0.5 s). Drifts move a whole number of noise periods per loop. Every event
  value (HP, MP, cooldown, stamina) must be back where it started at the seam. Check frame N-1 against frame 0.
- **Poses step at 12 fps** (`stepT(t, 12)`) on a 24 fps output; effects and particles can move at 24.
- **HUD after shake.** Draw the world, light it, add FX, `flashFrame`/`shakeBuf`, then the HUD so it stays still.

To start a film: copy this folder into the project, replace `scene.js` (keep `exposeScene({loop, fps, render})`),
look at a contact sheet before every full render.
