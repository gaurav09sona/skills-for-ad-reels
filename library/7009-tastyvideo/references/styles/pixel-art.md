# Pixel-art style (optional)

An optional render style: 16-bit-era pixel art (game screenshots, retro game footage, pixel shorts), drawn per pixel
in plain JavaScript at **native 320x180** and scaled **6x nearest-neighbour** to 1920x1080. No images, sprite
sheets, libraries or canvas paths: an indexed buffer of palette names, written by `px()`. Everything else in
tastyvideo still applies (treatment, stills gate, sound, beat grid, QA). Pick it when the film wants a game feel,
crisp chunky pixels and punchy hit effects.

Starter (our own work, Oct 2026):
- Self-contained starter: [../../templates/pixel-art/](../../templates/pixel-art/) (`pixel-core.js` + demo `scene.js` +
  `studio.html` + `render.mjs`; the full 12 s ruins action-RPG loop it was extracted from is in `examples/rpg-loop.js`).

## Examples

Stills from a short film made in this style, using the approach in this guide and `templates/pixel-art/`.

![Summer field at native 320x180 (shown 2x)](examples/pixel-art-01.png)
*Summer field at native 320x180 (shown 2x): dithered sky, layered grass, crisp 1px outlines.*

![Snowy night](examples/pixel-art-02.png)
*Snowy night: limited cool palette with a warm lit window and door.*

![Warm interior](examples/pixel-art-03.png)
*Warm interior: dithered lamp glow on a curved wall, shelves and rug.*

![Contact sheet](examples/pixel-art-contact.png)
*Contact sheet: eight stills at native resolution, from summer to winter and back.*

## 1. Canvas, scale and cost

- **Native 320x180, 6x integer scale.** Never draw at 1080p. Every position is an integer on every frame: compute
  in floats, round at the end. No sub-pixel drift, no smooth rotation (shear rows or draw another pose).
- Scale **once, in ffmpeg**: raw RGBA at 320x180 piped in, `-sws_flags neighbor`,
  `scale=1920:1080:flags=neighbor,format=yuv420p`, libx264 `-tune animation -crf 16`. 6 is even, so yuv420p chroma
  stays aligned with the art pixels.
- **Renders are fast:** about 10 s on a desktop CPU for 12 s of video (288 frames), about 2 MB. No GPU needed.
  Contact sheets also work without Node (`sheet-headless.sh`, about 1 s).

## 2. Palette

- One **named** palette, **24-32 colours**, in `usePalette({...})`. Every pixel is a name; anything else throws.
- Build it in **ramps** (dark to light per material: stone0-3, teal0-3, wood0-2...). Ramps are what the lighting
  and shading step along.
- Pick a mood: deep teals and purples with warm gold/orange accents gave the fantasy scene its value contrast; the
  demo is a sunset plum-to-peach. A clear **focal colour** (the brightest, warmest thing) goes on the action.

## 3. Dithering for gradients and light

- Skies: flat colour bands with a short **ordered (Bayer 4x4) dither** at each boundary (`skyBands`), not a
  smooth gradient.
- **Light = palette-ramp shifts.** `lightPass(lights)` raises lit pixels 1-3 steps along `rampMap` chains, in flat
  rings with a short dithered edge. Warm and cool maps for torches vs. crystals. Draw characters with
  `setLit(0)` and give them a hand-placed rim light instead (dither noise on a sprite reads as dirt).
- **Mist and clouds are blobs, not dots.** Large areas of 25-50% checkerboard read as a dot pattern.
  Use `mistBand` (periodic noise, solid shapes, a sparse 1-in-4 feather only at the edge).

## 4. Sprites: 1px outlines and rim light

- Build sprites from parts with group ids (`Spr`, `srect`, `sell`, `smap`, `sline`), shade each part with
  `shadeDir` (light side / dark side), then `finish()`: a 1px outline around the silhouette plus internal lines
  where a lower part meets a higher one (arm over body, hood over cloak).
- Add a **rim light** on the side facing the main light source (`rim()`): gold toward a spell, rose toward a
  torch. It separates a dark character from a dark background.
- Give enemies and heroes **value range**: a highlight on the top edge, deep shadows in folds, one emissive
  detail (eyes, a heart, a gem). Our first wraith read dark and flat until it got folds, a lit hood edge, a
  ribcage around an ember heart, a bone grin and a red sash.
- Zoom contact sheets to 3-4x and check every pose: faces, hands and props must read.

## 5. Animation

- **Stepped poses at 12 fps on a 24 fps output** (`stepT(t, 12)`): idle breathing as 2 poses, a windup, the
  strike, a follow-through. Particles, light and FX move at 24.
- **Every cycle divides the loop length.** For a 12 s loop use periods of 12, 6, 4, 3, 2, 1.5, 1 s; for 5 s use 5,
  2.5, 1.25, 1. Noise drifts move a whole number of periods per loop. Orbiting things (the wyvern) close their path.
- **Event state returns to start by the seam:** MP drains on the cast and refills linearly through the rest of the
  loop; enemy HP drops and regenerates; cooldowns end before the loop does.
- Ambient life on everything: twinkles, flame frames (4 at 8 fps), pulsing runes and crystals, banner waves
  (per-row x offset), sway, fireflies, mist parallax.

## 6. The impact stack

One hit stacks all of these on the same frame:
1. **One flash frame**: `flashFrame` maps colours by brightness to pale tones (keeps silhouettes); the next
   frame is one step brighter (`mapAll(WARM, 1)`).
2. **2-3 px screen shake** for about 10 frames (`SHAKE` table, `shakeBuf`), world only. **Draw the HUD after the
   shake so it stays still.**
3. **Particles**: a radial `burst` with gravity, a `shockRing`, slow embers afterwards.
4. **A damage number** that pops with overshoot, rises and blinks out (`popNumber`, `FONT_BIG`).
5. The target **reacts**: a white silhouette flicker (`silhouette`), knockback or wobble, an HP bar with a
   white lag segment that catches up.

A charge before a release sells the hit: a ring forms and spins, particles get sucked inward, light grows, 1 px
rumble in the last 0.4 s.

## 7. Avoid genre clichés

The first still was rejected as **"just looks like a famous platformer"**. Grass-topped dirt platforms, ? blocks,
bricks, coins, a cute slime and a bright cartoon-blue sky together read as a copy of a well-known game, however
polished. Go original: pick a genre and mood (dusk ruins, a training yard at sunset), give it your own palette, set
and characters, and use modern pixel-art games only as a bar for quality and lighting, never for designs.

## 8. HUD and type

- Bitmap fonts defined in code: `FONT_SMALL` (3x5, A-Z, 0-9, punctuation) for labels, `FONT_BIG` (5x7 digits) for
  damage numbers; `text()` adds a 1px outline and an optional top/shade row for an ornate metal look.
- HUD pieces that react sell "real gameplay": bars that drain with a lag segment, a cooldown sweep with a countdown,
  a ready flash, a selected-slot glow, portrait eyes that flare while channeling.

## 9. QA for this style

- **Contact sheet before the full render**, every time (`render.mjs --sheet=...`): idle, mid-charge, release,
  the hit frame and the 3 frames after it, recovery, and the last frame. Zoom the action area to 3-4x.
- **6x6 block purity** on the MP4 (`render.mjs --qa=...`): more than 98% of blocks should be single-colour;
  the rest are compression on hard edges. Lower means something scaled with smoothing.
- **Loop seam:** the last frame to the first frame should differ about as much as any two neighbouring frames
  (`--qa` prints both). A big jump means a cycle that does not divide the loop or state that did not return.
- Determinism: same `t`, same pixels (no `Date.now()`, seeded randomness only).

## 10. Pitfalls we hit

| Symptom | Cause | Fix |
|---|---|---|
| "Looks like a famous platformer" | stock platformer props and palette | original genre, set, palette and characters |
| Dot pattern in mist | large-area 25-50% checker dither | noise blobs (`mistBand`), dither only at edges |
| Character looks grey and dirty | dithered light rings on the sprite | `setLit(0)` for characters, hand-placed rim light |
| Silhouette blob in the sky (wyvern) | membrane shapes from triangles | hand-placed `smap` silhouette with clear head, wing, tail |
| A letter misreads (M looked like K) | a 5-wide M drawn like a K | check every glyph at 4x; keep M/W 5 wide |
| HUD shakes with the world | HUD drawn before `shakeBuf` | world, light, FX, flash, shake, then HUD |
| A pop at the loop seam | a period that does not divide the loop, or HP/MP not refilled | periods = loop / n; refill before the end |
