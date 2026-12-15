# Visual system and safe zones

## Grid

Everything is drawn on a 380 x 676 grid scaled uniformly to the output (scale = height / 676, centred). At 1080 x 1920 one grid unit is 2.84 px.

## Safe zone (enforced by `npm run lint`)

| Edge | Grid units | At 1080 x 1920 |
| --- | --- | --- |
| Left | 24 | about 68 px |
| Right | 356 | about 68 px |
| Top | 90 | about 256 px |
| Bottom | 556 | about 341 px from the bottom |

These values follow commonly cited guidance for Reels, Shorts and TikTok overlays (profile and title on top, caption, buttons and progress bar at the bottom and right). Interfaces change; check the platform's current guide and adjust `SAFE` in `src/theme.mjs` if needed. The linter renders sample frames and fails if any non-background pixel falls outside the safe zone or if scene content enters the caption area.

## Layout (9:16)

- Small logo watermark inside the safe zone (top-right by default).
- Scene content area: y 132 to 468. One distinct visual per line; no unused cards.
- Caption pill: y 490 to 552, about 292 x 62 units, at most 2 rows, 11 to 15 units font size, accent words in the accent colour, word-by-word pop-in.
- Optional disclaimer line at y 481.
- Motion is a pure function of time `t`. Rendering the same `t` twice gives identical pixels. Do not use random numbers or the clock.

## Style rules

- Dark background, bright accent, high contrast. One accent colour; `good` and `bad` only for outcomes.
- Prefer outline shapes and plain cards. They render fast and look consistent.
- Keep captions to about 6 to 9 words. Keep scene text short; the linter cannot judge taste.
- Show a still or contact sheet (`npm run stills`) to the user before the full render.

## Adding a new scene type

1. Open `src/draw/scenes.mjs`.
2. Add an entry to `SCENES` with `check(props, P)` (returns a list of error strings) and `draw(ctx, t, sc, P, h)`. `h.rv(i)` gives the reveal time of item i, `h.img(name)` gives a loaded image.
3. Use only `t`, the spec and constants. Draw inside x 26 to 354 and y 132 to 468.
4. Run `npm run lint`, then `npm run stills`.
