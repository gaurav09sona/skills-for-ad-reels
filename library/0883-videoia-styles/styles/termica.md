# Thermal camera (`termica`)

An image in heat colors, with the camera's interface. **When to use:** mystery, survival, science,
animals, "what you can't see in the dark".

## Palette
- Nothing has its real color: cold is dark blue or purple `#120a3a` / `#2b1a7a`; warm is magenta and orange `#c2187a` / `#ff6a1a`;
  hot is yellow and near-white `#ffd23f` / `#fff6c8`.
- People and animals are the hottest things (face and hands in yellow-white, clothes in orange); bulbs and
  engines too. Walls, sky and ground stay cold; windows and doors are warmer.

## Line and shapes
- Soft edges: heat shapes are blobs with a radial gradient and `feGaussianBlur` (stdDeviation 4 to 10), no outline.
- Camera interface in thin white: crosshair in the center, framing corners, a temperature scale bar
  on one side (gradient from purple to white, with numbers) and a reading like "36.8 °C" near the target (outside the caption band).

## How to animate
- The camera searches: the scene slides slowly and stops on the target.
- The temperature reading changes; the heat pulses lightly (opacity 0.85 ↔ 1).

## Finish
`grain: true`, `vignette: true`.

## Minimal example (9:16)

The camera slides until it finds the person hiding behind the tree; the heat pulses.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#120a3a",
  "svg": "<defs><radialGradient id='heat' cx='0.5' cy='0.4' r='0.6'><stop offset='0' stop-color='#fff6c8'/><stop offset='0.3' stop-color='#ffd23f'/><stop offset='0.65' stop-color='#ff6a1a'/><stop offset='1' stop-color='#c2187a' stop-opacity='0'/></radialGradient><linearGradient id='scale_bar' x1='0' y1='1' x2='0' y2='0'><stop offset='0' stop-color='#120a3a'/><stop offset='0.3' stop-color='#2b1a7a'/><stop offset='0.55' stop-color='#c2187a'/><stop offset='0.75' stop-color='#ff6a1a'/><stop offset='0.9' stop-color='#ffd23f'/><stop offset='1' stop-color='#fff6c8'/></linearGradient><filter id='soft' x='-30%' y='-30%' width='160%' height='160%'><feGaussianBlur stdDeviation='8'/></filter></defs><g id='scene'><g filter='url(#soft)'><rect x='-300' y='1250' width='1700' height='700' fill='#2b1a7a'/><rect x='-200' y='500' width='260' height='800' fill='#1e1260'/><g id='person'><ellipse cx='700' cy='950' rx='90' ry='110' fill='url(#heat)'/><ellipse cx='700' cy='1180' rx='130' ry='200' fill='#ff6a1a' opacity='0.85'/><ellipse cx='700' cy='1150' rx='80' ry='120' fill='#ffd23f' opacity='0.6'/></g><rect x='760' y='600' width='130' height='700' fill='#24166e'/><ellipse cx='825' cy='560' rx='220' ry='180' fill='#2b1a7a'/></g></g><g fill='none' stroke='#ffffff' stroke-width='3'><path d='M120 400 L120 340 L180 340 M900 340 L960 340 L960 400 M120 1340 L120 1400 L180 1400 M900 1400 L960 1400 L960 1340'/><circle cx='540' cy='900' r='40'/><line x1='540' y1='830' x2='540' y2='870'/><line x1='540' y1='930' x2='540' y2='970'/><line x1='470' y1='900' x2='510' y2='900'/><line x1='570' y1='900' x2='610' y2='900'/></g><rect x='990' y='500' width='30' height='700' fill='url(#scale_bar)'/><text x='980' y='490' font-family='monospace' font-size='26' fill='#ffffff' text-anchor='end'>40</text><text x='980' y='1225' font-family='monospace' font-size='26' fill='#ffffff' text-anchor='end'>-5</text><g id='reading'><text x='560' y='800' font-family='monospace' font-size='44' fill='#ffffff'>36.8 °C</text></g>",
  "tracks": [
    { "target": "scene", "easing": "ease-in-out",
      "keyframes": [ { "t": 0.2, "x": 360 }, { "t": 2.0, "x": -160 } ] },
    { "target": "person", "easing": "ease-in-out", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "opacity": 1 }, { "t": 0.5, "opacity": 0.85 }, { "t": 1, "opacity": 1 } ] },
    { "target": "reading", "easing": "linear",
      "keyframes": [ { "t": 0, "opacity": 0 }, { "t": 2.0, "opacity": 0 }, { "t": 2.1, "opacity": 1 } ] }
  ]
}
```
