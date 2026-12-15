# Papercut Cozy starter (tastyvideo references/styles/papercut-cozy.md)

Classic picture-book cut-paper collage in plain Canvas 2D: torn polygons with a white fibre fringe and a soft shadow,
textured fills, no outlines, a stroke-drawn hand-lettering font, stepped 10 fps motion with a 3-variant boil.
Read [../../references/styles/papercut-cozy.md](../../references/styles/papercut-cozy.md) first.

## Files

| File | What it is |
|---|---|
| `collage.js` | The kit: animation helpers (`P` pop, `WR` write-on, `blink`, `BOIL`, sound-event registry), core torn paper (`tornShape`, `tear`, `texFill`, `paperBG`), crayon/marker lines, the hand font (`hand`, `measureHand`), `scrapStar`, `tape`, `ribbon`, `grain`, palette `PAL` and props (`rainDrops`, `houseT`, `teaShop`, `bunting`, `teapot`, `cup`, `steam`, `moon`, `cloudPts`) |
| `chars.js` | Characters: `face()` plus `bear` (small bear in a mustard scarf), `duck`, `snail`, `cat`, `drop` |
| `scene.js` | Example film: `SHOTS=[{id,dur,draw(t)}]`, two shots and a hard cut (7.5 s) |
| `page.html` | Page contract: `frame(i)`, `still(id,t)`, `info()`, `collect()` |
| `pw.mjs` | Finds playwright-core (from `../../scripts/node_modules`) and Chrome (`PW_CORE`, `CHROME` override) |
| `render-still.mjs` | `node render-still.mjs cup final out/cup.png`, or `--frames 0,20,40 outdir` for stepped frames |
| `events.mjs` | `node events.mjs events.json` dumps the sound events and the duration |
| `sound.py` | Score + foley: kalimba + pad + paper foley from events + rain bed, mastered to -14 LUFS |
| `render-seg.mjs`, `render-par.mjs` | Parallel video render (each stepped frame written 3x for exact 30 fps; frame-exact concat; muxes `score.wav`) |
| `examples/example-papercut/` | full source of a 39.3 s six-scene example film (reading material) |

## Run (PowerShell shown; any shell works, from this folder or a copy of it)

```
node render-still.mjs cup final out\cup.png          # stills first; wait for approval
node events.mjs events.json
uv run --with numpy,scipy,soundfile sound.py events.json score.wav
Start-Process node -ArgumentList 'render-par.mjs','6','film.mp4','score.wav' -WindowStyle Hidden
Get-Content RENDER_DONE.txt                           # poll; seg\*.progress shows per-worker progress
```

Speed: a frame draws in about 0.2 s, so 40 s of film (400 stepped frames) takes about 20 s with 6 workers on a desktop CPU.

## Writing a shot

- `draw(t)` is a pure function of local time `t`. Stills call it with `t=99` (final state), so every animation must
  settle to the designed still.
- Wrap anything that appears in `P(t,t0,anchorX,anchorY,()=>{...},{snd,bounce,rot,d,v})`. Put the anchor at the
  object's feet or base. Call `P` and `WR` every time, even before they start, so `collect()` sees the event.
- Write text on with `hand(text,x,y,size,col,{prog:WR(t,t0,t1)})`, and doodles with `strokesProg(list,WR(...),col,w,seed)`.
- Moving things (rain, steam, bunting) take `t` as a parameter. The 10 fps stepping happens in `page.html`, never in a shot.
- The rain-bed level comes from `REG('rain',0,{v})` at the top of a shot.
- Canvas size: `W,H` in `collage.js` (1080 square by default). Change both, plus the viewport in `pw.mjs` and the canvas in `page.html`.
