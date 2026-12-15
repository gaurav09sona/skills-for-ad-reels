# Pixel art (`pixel`)

Retro pixel art from 8- and 16-bit games. **When to use:** games, nostalgia, technology, light stories.

## Palette
- Short: 12 to 16 flat colors. Navy sky `#1d2b53` / `#29366f`, ground `#222034`, yellow windows
  `#ffec27` / orange `#ffa300`, skin `#ffccaa`, white `#fff1e8`, gray `#c2c3c7`, one red `#ff004d`,
  blue `#29adff`. You can fill up to 16 with tones from the same family: brown `#ab5236`, pink `#ff77a8`,
  green `#008751`, dark gray `#5f574f`, lavender `#83769c`.

## Line and shapes
- Everything on an 8 px grid (in vertical, 135 × 240 game pixels): **only `<rect>`** with x, y, width and height
  as multiples of 8, and `shape-rendering='crispEdges'` on the outer group.
- No gradient, no blur, no curves: a gradient becomes bands, and the transition between bands is a checkerboard dither.
- Circle (moon, sun, ball): row by row, one `<rect>` 8 px tall per row, with each row's width following the
  circle (e.g. a 5-game-pixel radius → widths 4, 8, 10, 10, 10, 10, 10, 8, 4 pixels).

## Characters
- Sprites: head of 6 to 8 game pixels (48 to 64 px), body of 10 to 14. Eyes of 1 pixel.
- Animals and object characters: at least about 16 × 10 game pixels (128 × 80 px), or they vanish in wide shots.

## Light
- Light as lighter color bands and dithering (the flashlight beam as a yellow checkerboard).

## Framing
- A platformer game shot: flat ground, sky with 1-pixel stars, rectangular buildings with windows.

## How to animate
- Movement in whole 8 px steps: `linear` slides between keyframes, so hold each value with a pair of
  keyframes (`{t:0.40,x:0},{t:0.49,x:0},{t:0.5,x:8},{t:0.59,x:8},{t:0.6,x:16}`…). Smooth sliding only
  for long, fast moves (crossing the screen), where it isn't noticeable.
- Walking alternates two frames: two leg groups swapping `opacity` 0/1 every 0.15 s, with hard steps
  and `repeatUntil`.
- Crouch, jump, turn: also by frame swap (one group per pose, swapping `opacity`), and the jump as
  y steps. Avoid `rotate` and `scale` (they break the grid); the exception is `scaleX: -1` to face the other way.

## Finish
`grain: false`, `vignette: false`.

## Minimal example (9:16)

The hero walks down the street; the legs swap frames.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#1d2b53",
  "svg": "<g shape-rendering='crispEdges'><rect width='1080' height='560' fill='#1d2b53'/><rect y='560' width='1080' height='640' fill='#29366f'/><rect x='0' y='544' width='8' height='8' fill='#29366f'/><rect x='16' y='544' width='8' height='8' fill='#29366f'/><rect x='32' y='544' width='8' height='8' fill='#29366f'/><rect x='120' y='160' width='8' height='8' fill='#fff1e8'/><rect x='400' y='96' width='8' height='8' fill='#fff1e8'/><rect x='640' y='200' width='8' height='8' fill='#fff1e8'/><rect x='800' y='240' width='96' height='96' fill='#fff1e8'/><rect x='856' y='256' width='32' height='32' fill='#c2c3c7'/><rect x='0' y='760' width='240' height='440' fill='#11112b'/><rect x='40' y='800' width='16' height='16' fill='#ffec27'/><rect x='120' y='880' width='16' height='16' fill='#ffa300'/><rect x='760' y='680' width='320' height='520' fill='#181834'/><rect x='816' y='720' width='16' height='16' fill='#ffec27'/><rect x='960' y='800' width='16' height='16' fill='#ffec27'/><rect y='1200' width='1080' height='720' fill='#222034'/><rect y='1200' width='1080' height='8' fill='#3a3a5a'/><g id='hero'><rect x='160' y='1040' width='64' height='64' fill='#ffccaa'/><rect x='152' y='1024' width='80' height='24' fill='#7e2553'/><rect x='200' y='1064' width='8' height='8' fill='#000000'/><rect x='152' y='1104' width='80' height='64' fill='#ff004d'/><g id='legs_a'><rect x='160' y='1168' width='24' height='32' fill='#29adff'/><rect x='200' y='1168' width='24' height='32' fill='#29adff'/></g><g id='legs_b'><rect x='168' y='1168' width='24' height='32' fill='#29adff'/><rect x='192' y='1168' width='24' height='24' fill='#29adff'/></g></g></g>",
  "tracks": [
    { "target": "hero", "easing": "linear",
      "keyframes": [ { "t": 0.2, "x": 0 }, { "t": 3.4, "x": 640 } ] },
    { "target": "legs_a", "easing": "linear", "repeatUntil": 3.4,
      "keyframes": [ { "t": 0, "opacity": 1 }, { "t": 0.14, "opacity": 1 }, { "t": 0.15, "opacity": 0 }, { "t": 0.29, "opacity": 0 }, { "t": 0.3, "opacity": 1 } ] },
    { "target": "legs_b", "easing": "linear", "repeatUntil": 3.4,
      "keyframes": [ { "t": 0, "opacity": 0 }, { "t": 0.14, "opacity": 0 }, { "t": 0.15, "opacity": 1 }, { "t": 0.29, "opacity": 1 }, { "t": 0.3, "opacity": 0 } ] }
  ],
  "grain": false,
  "vignette": false
}
```
