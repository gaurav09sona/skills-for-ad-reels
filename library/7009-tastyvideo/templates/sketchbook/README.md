# sketchbook starter

A self-contained starter for the optional sketchbook style
([../../references/styles/sketchbook.md](../../references/styles/sketchbook.md)): coloured pencil on warm paper,
plain Canvas 2D (no libraries), rendered by headless Chrome.

| File | What it is |
|---|---|
| `sketch-core.js` | the kit: seeded RNG + value noise, `paper()`, `nightSky()`, `wash()`, `grainStreaks()`, `vignette()`, construction marks (`circle`, `rule`, `ticks`, `crosshair`), pencil strokes (`stroke`, `curvePath`, `pencilFill`, `outline`, `groundShadow`), the boil (`boil(id, variant, fn)`, `still()`, `shape()`), geometry (`oval`, `capsule`, `limb`, `polar`), faces (`pillEye`, `happyEye`, `mouthLine`, `mouthOpen`, `blush`, `blinking`), props (`sun`, `tuft`, `daisy`, `groundLine`, `snowfall`), timing (`seg`, `ease`, `pop`, `keys`, `walkPhase`), `camera()`, `bake()`, `pageTurn()`, `pencilIris()`, `caption()` |
| `chars.js` | demo cast: `sprout(x, g, o)` (round seedling creature with walk cycle, wave, blink, mouths) and `mushroomHouse(x, g, s, snowy)` |
| `scene.js` | a 3 s demo: summer page with a walk-in and wave, page turn, snowy night with a lit door, pencil-circle open and close, two taped captions |
| `page.html` | the page; open it in Chrome to scrub with the slider (fonts load from `fonts/`) |
| `render.mjs` | stills, contact sheets, resumable JPEG frames, MP4 encode |
| `fonts/` | Kalam Bold (latin subset, WOFF2) and its SIL Open Font License (`OFL.txt`) |

```sh
# needs playwright-core: run `sh scripts/setup.sh core` in the skill once (or npm i playwright-core here, or set PW_CORE)
node render.mjs --still=1.45 --out=out/still.png                      # one PNG
node render.mjs --sheet=0.3,1.0,1.45,1.6,2.3,2.8 --cols=3 --out=out/sheet.jpg   # contact sheet
node render.mjs --video --workers=4 --out=out/demo.mp4                # frames to out/frames (resumable) + silent MP4
```

Pass `--chrome=<path>` (or set `CHROME`) if Chrome is not in the default place. Rendering defaults to the CPU
rasteriser, which was faster than the GPU for this style; `--gpu` switches it on so you can compare.

Write a new film by replacing `scene.js` (each entry of `SCENES` is a pure function of `t`; bake static pages in
`initCaches()`) and `chars.js` (keep every character inside `boil(id, BV, ...)` so it re-hatches at 8 fps).
Mux sound with the tastyvideo mixer (`scripts/render/mux.sh`).

Font: Kalam by Indian Type Foundry, SIL Open Font License 1.1 (`fonts/OFL.txt`).
