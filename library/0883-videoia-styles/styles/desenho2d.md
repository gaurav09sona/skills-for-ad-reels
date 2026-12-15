# 2D Drawing (`desenho2d`) — the default style

Flat, dark vector, like animated story channels: geometric shapes, static camera, one clear action per shot.
**When to use:** stories, mystery, light horror, first-person accounts, narrated curiosities.

## Palette
- Dark and desaturated. Background `#12151f` to `#1b2133`; blue-gray walls `#3a4258` / `#4a5470`;
  wood `#4a3428`; plum `#5b2a3c`; skin `#d9a98c`; warm light `#f3dfb0`; moonlight `#9fb4d8`; moss green `#2f4a3a`.
- At most one brighter color accent per scene.

## Line and shapes
- Flat vector, front-on, no strong perspective: rounded rectangles, circles, simple paths.
- No black outline; flat colors with at most one soft gradient.

## Characters
- Big round head (circle), two dot eyes (white with a dark pupil), thin eyebrows for emotion, small mouth,
  hair as one solid shape.
- Body as a rounded rectangle (hoodie), arms and legs as rounded rectangles.
- Proportions of a dark children's cartoon. Floor shadow: a transparent dark ellipse.

## Light
- The scene is at night. Soft glow with `radialGradient` (lamp, flashlight, phone screen, moon).

## Framing
- One focus per shot. Close-ups of objects (door, doorknob, phone, hand) centered; in wide shots, the
  character small in the middle of the scenery, with lots of empty space.
- No text in the drawing, except what is part of the scene (the clock on the phone).

## How to animate
- Static camera: no zoom, no pan.
- One action of 0.4 to 1.5 s with `ease-in-out`, starting between 0.2 and 0.8 s (the doorknob turns, the curtain closes).
- After that, only ambient motion: breathing, blinking, flickering light (opacity 0.85 ↔ 1), dust.

## Finish
`grain: true`, `vignette: true` (the default).

## Minimal example (9:16)

The doorknob turns by itself; the lamp flickers.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#1b2133",
  "svg": "<defs><radialGradient id='light' cx='0.5' cy='0.5' r='0.5'><stop offset='0' stop-color='#f3dfb0' stop-opacity='0.5'/><stop offset='1' stop-color='#f3dfb0' stop-opacity='0'/></radialGradient></defs><rect width='1080' height='1400' fill='#3a4258'/><rect y='1400' width='1080' height='520' fill='#4a3428'/><rect x='340' y='560' width='400' height='840' rx='14' fill='#5b2a3c'/><rect x='370' y='600' width='340' height='360' rx='10' fill='#4f2434'/><g id='glow'><circle cx='540' cy='330' r='240' fill='url(#light)'/></g><circle cx='540' cy='330' r='30' fill='#f3dfb0'/><ellipse cx='540' cy='1410' rx='260' ry='24' fill='#000000' opacity='0.3'/><g id='doorknob'><rect x='600' y='965' width='110' height='30' rx='15' fill='#f3dfb0'/><circle cx='610' cy='980' r='26' fill='#f3dfb0'/></g>",
  "tracks": [
    { "target": "doorknob", "origin": [610, 980], "easing": "ease-in-out",
      "keyframes": [ { "t": 0.5, "rotate": 0 }, { "t": 1.1, "rotate": 28 }, { "t": 1.8, "rotate": 0 } ] },
    { "target": "glow", "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "opacity": 1 }, { "t": 0.25, "opacity": 0.85 }, { "t": 0.5, "opacity": 1 } ] }
  ],
  "sons": [ { "t": 1.1, "som": "clique" } ]
}
```
