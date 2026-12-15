# Timeline starter

A minimal deterministic composition that satisfies the film contract and ships with a seekable
player.

## Preview

Serve the folder over HTTP (browser security blocks fonts and modules on `file://`):

```bash
python -m http.server 8080
```

- `http://localhost:8080/` renders frame 0 with the player.
- `?t=4.2` freezes that timestamp.
- `?play` starts playback immediately.

Player: play/pause, chapter ticks, prev/next, click-to-seek, space, arrows, home/end.

## Render

```bash
npm install playwright
npx playwright install chromium
node render.mjs
```

Options are environment variables:

| Variable | Default | Meaning |
| --- | --- | --- |
| `FPS` | 60 | frame rate |
| `START` | 0 | first second |
| `END` | `window.END` | last second |
| `WORKERS` | 1 | parallel pages |
| `FORCE` | 0 | re-render frames that already exist |
| `ENCODE` | 1 | 0 writes frames only |
| `CRF` | 17 | H.264 quality |
| `AUDIO` | none | path to the mixed track |

```bash
$env:START=0; $env:END=6; $env:FPS=30; $env:WORKERS=2; node render.mjs
```

Outputs `out/film.mp4` (or `out/clip-<start>.mp4`) and `out/frames.json` with frame count and logical
times. Existing frames are reused, so a failed run resumes.

## Audit

The starter exposes `window.auditBoxes(t)`. Load `scripts/overlap_audit.js` into the page, then:

```js
__overlapAudit(0.5)
```

It returns collisions with timestamps, ids, and penetration depth. Zero non-whitelisted violations
before rendering.

## Replace with production assets

1. Keep `cameraAt`, `applyCamera`, easing, and the `seek`/`READY`/`END`/`EV`/`auditBoxes` globals.
2. Replace `drawBackdrop`, `drawHills`, `drawMachines`, `drawStage`, `drawOrb`, and `drawGuide`
   with layered image draws.
3. Keep draw order: background, midground, foreground, particles, text, vignette.
4. Keep all randomness seeded; never use `Math.random` or wall-clock time inside `seek`.
5. Update `auditBoxes` whenever text or character positions change.
6. Re-run `?t=` checks at scene boundaries, transition midpoints, and the biggest beat.
