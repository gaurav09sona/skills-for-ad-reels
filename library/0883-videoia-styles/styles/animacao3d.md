# 3D animation (`animacao3d`)

Feature-film 3D animation with cute, rounded characters, made in 2D. **When to use:** stories with
charismatic characters, adventure, family, light emotion.

## Palette
- Rich and saturated, sky in a deep gradient (night blue `#1b2a5c` → purple `#4a2c6e`), warm lights `#ffd37a`,
  skin `#f2b48c`, clothes in strong colors.

## Line and shapes
- Nothing flat: every shape with a light-and-shadow gradient (`radialGradient` with the bright spot on the light side).
- Round, soft shapes, no black outline.
- Thin rim light on the opposite edge (the moon, a window).
- Soft contact shadow under everything that touches the ground (dark ellipse with `feGaussianBlur`).

## Characters
- Big head, big shiny eyes (gradient iris, two white highlights), small nose, big hands and feet.

## Light
- Warm lights with a diffuse glow: a light circle with blur behind the lamp, the lantern, the window.

## Framing
- Medium shots and character close-ups; the camera can push in slowly (scale on the scene group from 1 to 1.1).

## How to animate
- Weight and exaggeration: anticipation (a pull-back before the action), squash and stretch (scaleY 0.9 → 1.08 → 1
  when jumping or stopping), `ease-in-out` and a settle at the end.

## Finish
`grain: false`, `vignette: true`.

## Minimal example (9:16)

The little critter crouches, jumps and settles, with squash and stretch.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#1b2a5c",
  "svg": "<defs><linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#1b2a5c'/><stop offset='1' stop-color='#4a2c6e'/></linearGradient><radialGradient id='body' cx='0.35' cy='0.3' r='0.75'><stop offset='0' stop-color='#9fe6a0'/><stop offset='0.6' stop-color='#3fae6a'/><stop offset='1' stop-color='#1d5a3a'/></radialGradient><radialGradient id='iris' cx='0.4' cy='0.35' r='0.7'><stop offset='0' stop-color='#7fd0ff'/><stop offset='1' stop-color='#1a4a8a'/></radialGradient><radialGradient id='floor' cx='0.5' cy='0.3' r='0.8'><stop offset='0' stop-color='#5a4a8a'/><stop offset='1' stop-color='#241a40'/></radialGradient><filter id='blur' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='14'/></filter></defs><rect width='1080' height='1920' fill='url(#sky)'/><circle cx='840' cy='380' r='160' fill='#ffd37a' opacity='0.35' filter='url(#blur)'/><circle cx='840' cy='380' r='70' fill='#fff1c8'/><rect y='1280' width='1080' height='640' fill='url(#floor)'/><g id='shadow'><ellipse cx='540' cy='1290' rx='190' ry='34' fill='#000000' opacity='0.45' filter='url(#blur)'/></g><g id='critter'><path d='M360 1290 Q340 980 540 960 Q740 980 720 1290 Z' fill='url(#body)'/><path d='M700 1060 Q728 1160 716 1270' fill='none' stroke='#fff1c8' stroke-width='8' stroke-linecap='round' opacity='0.6'/><circle cx='470' cy='1090' r='58' fill='#ffffff'/><circle cx='610' cy='1090' r='58' fill='#ffffff'/><circle cx='478' cy='1098' r='38' fill='url(#iris)'/><circle cx='602' cy='1098' r='38' fill='url(#iris)'/><circle cx='480' cy='1100' r='18' fill='#0a1020'/><circle cx='600' cy='1100' r='18' fill='#0a1020'/><circle cx='466' cy='1080' r='11' fill='#ffffff'/><circle cx='588' cy='1080' r='11' fill='#ffffff'/><circle cx='492' cy='1112' r='5' fill='#ffffff'/><circle cx='614' cy='1112' r='5' fill='#ffffff'/><path d='M510 1180 Q540 1200 570 1180' fill='none' stroke='#0f3a24' stroke-width='8' stroke-linecap='round'/></g>",
  "tracks": [
    { "target": "critter", "origin": [540, 1290], "easing": "ease-in-out",
      "keyframes": [ { "t": 0.5, "y": 0, "scaleY": 1, "scaleX": 1 }, { "t": 0.8, "y": 0, "scaleY": 0.9, "scaleX": 1.06 }, { "t": 1.15, "y": -260, "scaleY": 1.08, "scaleX": 0.95 }, { "t": 1.5, "y": 0, "scaleY": 0.92, "scaleX": 1.05 }, { "t": 1.7, "scaleY": 1, "scaleX": 1 } ] },
    { "target": "shadow", "origin": [540, 1290], "easing": "ease-in-out",
      "keyframes": [ { "t": 0.8, "scale": 1, "opacity": 1 }, { "t": 1.15, "scale": 0.6, "opacity": 0.5 }, { "t": 1.5, "scale": 1, "opacity": 1 } ] }
  ],
  "grain": false
}
```
