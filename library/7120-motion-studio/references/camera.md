# Camera

Move only `#camera` (LAYERS.camera). Art and type ride it; vignette and captions stay fixed to the frame. All camera math lives in lib/camera.js and is a pure function of t.

```js
import { glide, applyCamera } from './lib/camera.js';
import { boot, W, H, LAYERS } from './lib/stage.js';
let SHOTS;   // module scope, so draw(t) can read it; filled in setup(), because W and H are unset until boot() runs
boot({
  // one world, framings in world px (identity framing is { x: W/2, y: H/2, zoom: 1 })
  setup() { SHOTS = [{ at: -1, x: W / 2, y: H / 2 }, { at: 'phone', x: 760, y: 980, zoom: 1.6 }]; },
  draw(t) { applyCamera(LAYERS.camera, glide(t, SHOTS, { spring: 'heavy' }), W, H); },
});
```

Never build the shots at module scope: W is undefined there, every framing is NaN and the camera silently never moves. A `const` inside setup() fails the other way: draw(t) can't see it and throws. Recipe 13 declares at module scope and fills in setup, the same way.

## Vocabulary

| Move | What changes | Parallax | Use |
|---|---|---|---|
| Truck (x) / pedestal (y) | camera position | yes: near layers slide more | travel across one world |
| Dolly (z) | distance to the subject | yes: near layers grow faster | approach; feels physical |
| Zoom | lens scale only | none | emphasis without travel; reads as optical |
| Pan / tilt | rotation in place | none | small reveals; keep pan at 6 degrees or less, tilt at 5 or less |
| Roll | rotation about the lens | none | a dutch-roll that levels as the subject lands; rare |
| Crane | pedestal and dolly together | yes | lift off a scene to the world above |
| Whip | very fast truck or pan | blur hides it | a jump between two places; cut at peak velocity, off the grid, so list the cut in `timeline.cuts` and `qa.sync.off_grid_ok` (transitions.md) |
| Rack focus | which plane is sharp | n/a | move attention between depths without moving the camera (`rackFocus`) |

Zoom and dolly are different moves: zoom scales everything equally, while a dolly makes near layers grow faster than far ones. `parallax()` is translation only, so it covers truck and pedestal. A fake dolly also needs a per-layer extra scale, written in scene.js: after the parallax translation, scale the layer by `cam.zoom ** (depth - 1)` about the world point (cam.x, cam.y). With `{ dx, dy } = parallax(cam, depth, W, H)` and `s = cam.zoom ** (depth - 1)`, that is `translate(${cam.x}px, ${cam.y}px) scale(${s}) translate(${dx - cam.x}px, ${dy - cam.y}px)` on the layer, with `transform-origin: 0 0`. A vertigo push uses `dollyZoom(P, c)`.

## Rules

1. **Energy dial, set per piece in the shot list.**
   | Level | What it allows | Where |
   |---|---|---|
   | 1 | drift only | church rooms and scripture |
   | 2 | drift and slow push-ins | church rooms max out here |
   | 3 | hold and glide between framings | |
   | 4 | glides, fixed-point zooms and whips | Meta ads max out here |
   | 5 | constant movement | no one, ever: it reads as shake |

   Never shake in church rooms.
2. **Motivation.** The cause appears 10-14 frames before the camera answers it: a tap, a word landing, a beat. A camera that moves on its own reads as a template.
3. **Hold and glide.** Hold a framing, then make one glide per musical seam, landing ON the downbeat. `glide()` releases each move at `cue - (settleTime(p, 0.01) + 0.001)`: the spring's 1% settle time plus 1 ms, subtracted together. It lands within 1% on the cue (a 5.5 s cue on heavy releases at 4.836 s). Cues closer together than that lead merge into one gesture (gentle needs about 0.86 s between cues, heavy about 0.66 s). Reactive drift keyed to sections reads as shake, so key drift to global t (`noise1(t * 0.2)`), never to the scene index.
4. **One world, three altitudes:** the world (everything), a region (one group), a detail (one element). Duration scales with the distance travelled, and a glide's duration is its lead (release to cue). A region hop takes a named preset: default leads 0.51 s, heavy 0.66 s. World to detail takes a designed spring: `glide(t, shots, { spring: springBy({ duration: 0.8 }) })` to `springBy({ duration: 1.1 })` leads 1.0 to 1.4 s. The named presets stop at gentle's 0.86 s.
5. **Sequence, never overlap.** Camera moves and full-frame wipes take turns. Two back-to-back moves become one gesture: one glide to the second framing.
6. **One boss.** The camera counts as a mover in the one-thing-moves-at-a-time budget. While it glides, the type holds.
7. **Spotlight.** When the camera settles on a detail, that element's luminance is 200-235, context 120-150, already-seen content 85-105, and labels never drop under 90.
8. **Zoom on the thing.** Use `zoomAbout(px, py, z, cam)` on the clicked control or the word being read, so the subject stays put while the frame tightens.
9. **Keep-out.** Before rendering a zoom, run each key rect through `keepOut(rect, origin, z)` and check it against the safe rect. `qa.py safezone` will catch it anyway; this catches it while planning.
   - A glide between two framings moves the centre linearly while zoom moves in log space, so the point you zoom about drifts mid-move. For a true fixed-point zoom, animate z and call `zoomAbout` every frame.
   - The grain canvas rides #camera: on a glide it pans off-frame and on a zoom it magnifies. Pin it to the frame every draw with `css(LAYERS.grain, { transformOrigin: '0 0', transform: screenLock(cam, W, H) })`: `screenLock` is the exact inverse of the camera transform (recipe 13). Or keep camera moves to push-ins.
   - Art must cover the whole world the camera visits: a full-frame plate only covers the identity framing.
10. **No `will-change`** on the camera or anything it scales: it rasterizes text.

## Push-ins and life

- Slow push-ins run 1.00 to 1.03 over 3-5 s. A church bumper pushed 1.000 to 1.035 over its last 3.6 s; a phone mock-up went 1.00 to 1.07 over 2.6 s.
- Run a push linearly across the whole shot so its start is never seen, or settle it with a slow spring (k = (5.83 / T)^2).
- Life is `noise1` drift of a few pixels: a pure function, so any frame renders alone.
- For parallax, give each layer a depth, then translate it by `parallax(cam, depth, W, H)`. Brand shapes drifted at depth 0.4 to 0.9 in one ad.
- Zoom glides in log space (`glide` does this), so 1→2 and 2→4 feel the same.
