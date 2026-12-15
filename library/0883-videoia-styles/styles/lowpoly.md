# Low-poly 3D (`lowpoly`)

Simple low-polygon 3D, made in 2D, with the camera moving around. **When to use:** places, travel,
cities, explanations that call for camera movement.

## Palette
- Each color in 2 or 3 tones (light on the lit side, medium, dark). Sky `#2a3550`, mountains `#56688f` / `#44557a`,
  grass `#38694f` / `#2f5a46` / `#28503e`, brick `#f0b07a` / `#d98a4e` / `#a9653a`.

## Line and shapes
- Everything is a polygon with flat faces: each surface split into triangles, as if the light came from one side.
- Buildings and objects as blocks showing front, side and top (slight perspective toward the center); ground of triangles.

## Characters
- Faceted head (hexagon split into triangles), body in trapezoids, limbs as prisms.

## Light
- Directional light from one side: faces turned toward it are the light tone, those on the other side the dark one. No blur.

## Framing
- Wide scenery shots, with the subject in the middle third.

## How to animate
- This style may move the camera: parallax layers (the back moves less than the front) and a slow push-in with
  `scale` on the scene group (1 → 1.15 over the whole shot, `ease-in-out`).
- To make the camera seem to orbit something, slide the layers in opposite directions and narrow the sides
  of the blocks (`scaleX`).

## Finish
`grain: true`, `vignette: true`.

## Minimal example (9:16)

The camera slowly pushes in on the house; mountains and ground in parallax.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#2a3550",
  "svg": "<g id='scene'><g id='back'><polygon points='-100,1100 260,600 520,1100' fill='#56688f'/><polygon points='260,600 520,1100 400,1100' fill='#44557a'/><polygon points='420,1100 760,520 1180,1100' fill='#5d7099'/><polygon points='760,520 1180,1100 920,1100' fill='#4a5c82'/><polygon points='760,520 820,640 700,640' fill='#e8edf5'/></g><g id='front'><polygon points='-100,1100 1180,1100 1180,1920 -100,1920' fill='#2f5a46'/><polygon points='-100,1100 540,1300 -100,1520' fill='#38694f'/><polygon points='540,1300 1180,1100 1180,1620' fill='#28503e'/><polygon points='-100,1520 540,1300 400,1920' fill='#33604a'/><polygon points='380,900 640,900 640,1300 380,1300' fill='#d98a4e'/><polygon points='640,900 760,830 760,1230 640,1300' fill='#a9653a'/><polygon points='360,900 500,780 780,780 660,900' fill='#c0503a'/><polygon points='500,780 780,780 760,830' fill='#8e3a2a'/><polygon points='450,1120 530,1120 530,1300 450,1300' fill='#5a3524'/><polygon points='560,980 620,980 620,1040 560,1040' fill='#f6d27a'/></g></g>",
  "tracks": [
    { "target": "scene", "origin": [540, 1100], "easing": "ease-in-out",
      "keyframes": [ { "t": 0, "scale": 1 }, { "t": 4, "scale": 1.12 } ] },
    { "target": "back", "easing": "ease-in-out",
      "keyframes": [ { "t": 0, "x": 0 }, { "t": 4, "x": -30 } ] },
    { "target": "front", "easing": "ease-in-out",
      "keyframes": [ { "t": 0, "x": 0 }, { "t": 4, "x": -70 } ] }
  ]
}
```
