# Isometric (`isometrico`)

A diagonal world, like a game map. **When to use:** cities, processes, systems, factories, "inside…".

## Palette
- Clean flat colors, each in three tones (light top, mid-tone lit side, dark shaded side):
  green `#8fd16a` / `#6bb34a` / `#4e8a36`, sand `#f2d7a0` / `#d9b77a` / `#b8945a`, roof `#ef6b5a` / `#d24f40` / `#a83a2e`.
- Dark or single-color background around the scene island (`#1e2a3a`).

## Line and shapes
- Everything seen from above at a 30° angle: the ground is a diamond (or several tiles), buildings and objects are
  isometric boxes showing the top and two sides.
- No vanishing point: parallel lines stay parallel. Diamond proportion: width = 2 × height.

## Characters
- Small, standing on the tile, also at the isometric angle.

## Framing
- One scene island in the middle of the frame, with space around it.

## How to animate
- Straight-line movement along the tile diagonals: x and y changing together in a 2:1 ratio.
- Objects drop in from above and settle (y −200 → 0, `ease-out`, a small bounce).
- The scene can "turn" by switching sides (mirror with scaleX −1) instead of rotating.

## Finish
`grain: false`, `vignette: false`.

## Minimal example (9:16)

The box drops onto the tile and the little figure walks along the diagonal.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#1e2a3a",
  "svg": "<polygon points='540,700 1000,930 540,1160 80,930' fill='#8fd16a'/><polygon points='80,930 540,1160 540,1220 80,990' fill='#6bb34a'/><polygon points='540,1160 1000,930 1000,990 540,1220' fill='#4e8a36'/><polygon points='310,815 540,930 770,815 540,700' fill='none' stroke='#6bb34a' stroke-width='3'/><polygon points='310,1045 540,930 770,1045' fill='none' stroke='#6bb34a' stroke-width='3'/><g id='house'><polygon points='640,760 760,820 640,880 520,820' fill='#f2d7a0'/><polygon points='520,820 640,880 640,1000 520,940' fill='#d9b77a'/><polygon points='640,880 760,820 760,940 640,1000' fill='#b8945a'/><polygon points='520,820 640,700 640,760 520,820' fill='#d24f40'/><polygon points='640,700 760,820 640,760' fill='#a83a2e'/></g><g id='person'><ellipse cx='300' cy='960' rx='18' ry='9' fill='#000000' opacity='0.25'/><rect x='290' y='910' width='20' height='50' rx='8' fill='#3c6fd1'/><circle cx='300' cy='898' r='14' fill='#f1c7a0'/></g>",
  "tracks": [
    { "target": "house", "easing": "ease-out",
      "keyframes": [ { "t": 0.3, "y": -260, "opacity": 0 }, { "t": 0.35, "opacity": 1 }, { "t": 0.8, "y": 0 }, { "t": 0.9, "y": -14 }, { "t": 1.0, "y": 0 } ] },
    { "target": "person", "easing": "linear",
      "keyframes": [ { "t": 1.2, "x": 0, "y": 0 }, { "t": 3.4, "x": 200, "y": 100 } ] }
  ],
  "sons": [ { "t": 0.8, "som": "carimbo" } ],
  "grain": false,
  "vignette": false
}
```
