# 2000s video game (`retro3d`)

Old-console 3D, made in 2D: few polygons, blurry textures, fog. **When to use:** games,
nostalgia, the old internet, stories of "levels" and challenges.

## Palette
- Slightly washed out, greenish or bluish: sky in visible bands `#5f7f9a` → `#a9c2b8`, grass `#5d7a3a`,
  stone `#8a8a7a`, the hero's clothes in blue `#2f5aa8` and red `#b03a2e`.

## Line and shapes
- Low-polygon shapes with hard corners, like an old 3D model.
- Blurry low-resolution texture: simple gradients and coarse noise (`feTurbulence` with low baseFrequency,
  at low opacity).
- Vertex lighting: a linear gradient from a light to a dark tone on each face.
- Distance fog: everything far away fades into a sky-colored gradient.

## Characters
- Simple face painted on the head, hands like fingerless mitts, blocky body.

## Framing
- Third-person game camera: the character from behind or the side in the lower third, the world in the background.
- Can have a UI element in a corner, like a health bar (outside the caption band).

## How to animate
- Stiff, like game animation: short walk cycles, abrupt turns.
- The camera can orbit slowly around the character (layer parallax with scaleX on the sides).

## Finish
Horizontal TV lines over everything (a 4 px `pattern` with 1 px dark, opacity 0.15).
`grain: true`, `vignette: true`.

## Minimal example (9:16)

The blocky hero sways in place; the mountains slide in the fog; health bar in the corner.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#5f7f9a",
  "svg": "<defs><linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#5f7f9a'/><stop offset='0.33' stop-color='#5f7f9a'/><stop offset='0.34' stop-color='#7898a8'/><stop offset='0.5' stop-color='#7898a8'/><stop offset='0.51' stop-color='#a9c2b8'/></linearGradient><linearGradient id='fog' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#a9c2b8' stop-opacity='0'/><stop offset='1' stop-color='#a9c2b8' stop-opacity='0.85'/></linearGradient><linearGradient id='face_shade' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#9aa48a'/><stop offset='1' stop-color='#5a6450'/></linearGradient><pattern id='tv' width='4' height='4' patternUnits='userSpaceOnUse'><rect width='4' height='1' fill='#000000'/></pattern><filter id='texture' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='0.02' numOctaves='1'/><feColorMatrix type='saturate' values='0'/></filter></defs><rect width='1080' height='1920' fill='url(#sky)'/><g id='mountains'><polygon points='-200,1100 150,620 420,1100' fill='url(#face_shade)'/><polygon points='300,1100 700,560 1100,1100' fill='url(#face_shade)'/><polygon points='800,1100 1100,700 1300,1100' fill='url(#face_shade)'/><rect x='-200' y='700' width='1500' height='400' fill='url(#fog)'/></g><polygon points='0,1100 1080,1100 1080,1920 0,1920' fill='#5d7a3a'/><polygon points='300,1920 460,1100 620,1100 780,1920' fill='#8a8a7a'/><rect y='1100' width='1080' height='820' filter='url(#texture)' opacity='0.12'/><g id='hero'><g transform='translate(540 1500)'><polygon points='-60,0 -50,-140 -10,-140 -20,0' fill='#2f5aa8'/><polygon points='20,0 10,-140 50,-140 60,0' fill='#24478a'/><polygon points='-80,-140 80,-140 70,-320 -70,-320' fill='#b03a2e'/><polygon points='-110,-310 -70,-320 -80,-200 -115,-210' fill='#8a2c22'/><polygon points='70,-320 110,-310 115,-210 80,-200' fill='#8a2c22'/><circle cx='-112' cy='-196' r='22' fill='#e8e8e0'/><circle cx='112' cy='-196' r='22' fill='#e8e8e0'/><polygon points='-55,-320 55,-320 60,-430 0,-450 -60,-430' fill='#d9a77a'/><polygon points='-60,-430 0,-450 60,-430 50,-470 -50,-470' fill='#4a3020'/></g></g><g transform='translate(70 120)'><rect width='360' height='40' fill='#000000' opacity='0.5'/><rect x='6' y='6' width='250' height='28' fill='#3fd04a'/><text x='0' y='-14' font-family='monospace' font-size='30' fill='#ffffff'>HEALTH</text></g><rect width='1080' height='1920' fill='url(#tv)' opacity='0.15'/>",
  "tracks": [
    { "target": "mountains", "easing": "linear",
      "keyframes": [ { "t": 0, "x": 0 }, { "t": 4, "x": -60 } ] },
    { "target": "hero", "origin": [540, 1500], "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "y": 0, "rotate": 0 }, { "t": 0.25, "y": -8, "rotate": 2 }, { "t": 0.5, "y": 0, "rotate": 0 }, { "t": 0.75, "y": -8, "rotate": -2 }, { "t": 1, "y": 0, "rotate": 0 } ] }
  ]
}
```
