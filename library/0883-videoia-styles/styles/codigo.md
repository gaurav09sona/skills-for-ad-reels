# Green code (`codigo`)

Digital rain of green characters on black. **When to use:** hackers, programming, simulation, AI,
"what if everything were code?".

## Palette
- Black background `#000000`. The first character of each column near-white `#d8ffd8`; green trail `#22ff66` → `#0a5a24`
  fading upward.

## Line and shapes
- Regular columns of characters in `font-family='monospace'`: 0, 1, A to Z, + and =.
  **No bare `<` or `>` in the text** (they break the SVG) and no Japanese letters or other alphabets
  (the player's font may not have them).
- A column is one `<text>` with several `<tspan x='…' dy='…'>`, one per character, each darker toward the top.
- The scene (buildings, objects, characters) appears drawn in a lighter, brighter green inside the rain:
  outlines and line fills, with a glow (a copy with `feGaussianBlur` underneath).
- No movie names or references to them.

## How to animate
- The columns fall in a loop: each column with y from −200 to 200 over 1 to 2.5 s, `linear`, `repeatUntil` to the end,
  at different speeds.
- The figure forms out of the characters (opacity 0 → 1 in bands, top to bottom) and sometimes glitches
  (a quick horizontal shift of one band).
- Sounds: `glitch` on the glitches, `tique` (tick) on text that appears.

## Finish
`grain: false`, `vignette: true`.

## Minimal example (9:16)

Three columns fall at different speeds and the green face emerges and glitches.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#000000",
  "svg": "<defs><filter id='glow' x='-30%' y='-30%' width='160%' height='160%'><feGaussianBlur stdDeviation='8'/></filter></defs><g font-family='monospace' font-size='56'><g id='column1'><text x='160' y='300'><tspan x='160' dy='0' fill='#0a5a24'>A</tspan><tspan x='160' dy='64' fill='#0f7a32'>7</tspan><tspan x='160' dy='64' fill='#15a043'>=</tspan><tspan x='160' dy='64' fill='#22ff66'>K</tspan><tspan x='160' dy='64' fill='#d8ffd8'>1</tspan></text></g><g id='column2'><text x='540' y='100'><tspan x='540' dy='0' fill='#0a5a24'>0</tspan><tspan x='540' dy='64' fill='#0f7a32'>Q</tspan><tspan x='540' dy='64' fill='#15a043'>+</tspan><tspan x='540' dy='64' fill='#1bd055'>4</tspan><tspan x='540' dy='64' fill='#22ff66'>Z</tspan><tspan x='540' dy='64' fill='#d8ffd8'>0</tspan></text></g><g id='column3'><text x='900' y='500'><tspan x='900' dy='0' fill='#0a5a24'>1</tspan><tspan x='900' dy='64' fill='#15a043'>M</tspan><tspan x='900' dy='64' fill='#22ff66'>9</tspan><tspan x='900' dy='64' fill='#d8ffd8'>X</tspan></text></g></g><g id='face'><g fill='none' stroke='#22ff66' stroke-width='6'><g filter='url(#glow)' opacity='0.8'><ellipse cx='540' cy='980' rx='200' ry='260'/></g><ellipse cx='540' cy='980' rx='200' ry='260'/><path d='M440 930 L500 930 M580 930 L640 930 M540 960 L520 1060 L560 1060 M470 1130 Q540 1160 610 1130'/></g></g>",
  "tracks": [
    { "target": "column1", "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "y": -200 }, { "t": 1.4, "y": 1400 } ] },
    { "target": "column2", "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "y": -200 }, { "t": 2.2, "y": 1500 } ] },
    { "target": "column3", "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "y": -200 }, { "t": 1.0, "y": 1200 } ] },
    { "target": "face", "easing": "linear",
      "keyframes": [ { "t": 0.4, "opacity": 0, "x": 0 }, { "t": 1.2, "opacity": 1 }, { "t": 2.0, "x": 0 }, { "t": 2.05, "x": 24 }, { "t": 2.12, "x": -12 }, { "t": 2.18, "x": 0 } ] }
  ],
  "sons": [ { "t": 2.05, "som": "glitch" } ],
  "grain": false
}
```
