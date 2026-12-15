# Building blocks (`blocos`)

A toy of snap-together plastic bricks, **with no brand name or logo**. **When to use:** kids,
construction, processes, "how it's put together", toy stories.

## Palette
- Toy colors: red `#d0312d`, yellow `#f5c518`, blue `#1f6fd1`, green `#2e9e4f`, white `#f4f4f4`,
  black `#222222`, gray `#9aa1a8`. Figure skin `#f1c7a0` (never yellow).

## Line and shapes
- Everything built from rectangular bricks: walls, ground, trees, cars and even the moon as stacked blocks.
- Each brick with round studs on top (short rectangle + light highlight ellipse) and a thin dark line between bricks.
- Shiny plastic: flat color on the face, a darker tone on the side and a narrow white highlight on the edge.

## Characters
- Little building figures: cylindrical skin-tone head with dot eyes and a simple smile, trapezoid
  torso, C-shaped hands, straight legs that only rotate at the hip.

## Framing
- Toy tabletop: a green or gray baseplate, the build in the middle.

## How to animate
- Stiff toy motion: figures walk by hopping (y −12 → 0 every 0.25 s) and rotate only at the joints.
- Bricks enter by snapping in from above (y −60 → 0 with a small bounce).
- Sounds: `clique` (click) on snaps, `pop` when something appears.

## Finish
`grain: false`, `vignette: false`.

## Minimal example (9:16)

A red brick drops and snaps onto the tower; the figure hops beside it.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#cfe3f2",
  "svg": "<defs><g id='stud'><rect x='-26' y='-18' width='52' height='20' fill='currentColor'/><ellipse cx='0' cy='-18' rx='26' ry='8' fill='#ffffff' opacity='0.45'/></g></defs><rect y='1240' width='1080' height='680' fill='#2e9e4f'/><rect y='1240' width='1080' height='10' fill='#1f7a3b'/><g transform='translate(300 1040)'><rect width='240' height='100' fill='#1f6fd1' stroke='#123f7a' stroke-width='3'/><rect x='240' width='26' height='100' fill='#16508f'/><rect x='6' y='6' width='6' height='88' fill='#ffffff' opacity='0.5'/><g color='#1f6fd1'><use href='#stud' x='60' y='0'/><use href='#stud' x='180' y='0'/></g></g><g transform='translate(300 1140)'><rect width='240' height='100' fill='#f5c518' stroke='#8a6d00' stroke-width='3'/><rect x='240' width='26' height='100' fill='#c79f10'/><rect x='6' y='6' width='6' height='88' fill='#ffffff' opacity='0.5'/></g><g id='brick'><g transform='translate(300 940)'><rect width='240' height='100' fill='#d0312d' stroke='#7a1512' stroke-width='3'/><rect x='240' width='26' height='100' fill='#a12420'/><rect x='6' y='6' width='6' height='88' fill='#ffffff' opacity='0.5'/><g color='#d0312d'><use href='#stud' x='60' y='0'/><use href='#stud' x='180' y='0'/></g></g></g><g id='figure'><g transform='translate(760 1240)'><rect x='-40' y='-120' width='34' height='120' fill='#1f6fd1'/><rect x='6' y='-120' width='34' height='120' fill='#1f6fd1'/><path d='M-50 -270 L50 -270 L60 -120 L-60 -120 Z' fill='#d0312d'/><rect x='-36' y='-380' width='72' height='100' rx='16' fill='#f1c7a0'/><rect x='-18' y='-398' width='36' height='20' fill='#f1c7a0'/><circle cx='-14' cy='-340' r='6' fill='#222222'/><circle cx='14' cy='-340' r='6' fill='#222222'/><path d='M-16 -312 Q0 -300 16 -312' fill='none' stroke='#222222' stroke-width='4'/></g></g>",
  "tracks": [
    { "target": "brick", "easing": "ease-out",
      "keyframes": [ { "t": 0.3, "y": -420, "opacity": 0 }, { "t": 0.35, "opacity": 1 }, { "t": 0.9, "y": 0 }, { "t": 1.0, "y": -12 }, { "t": 1.1, "y": 0 } ] },
    { "target": "figure", "easing": "linear", "repeatUntil": 3.5,
      "keyframes": [ { "t": 1.2, "y": 0 }, { "t": 1.32, "y": -12 }, { "t": 1.45, "y": 0 } ] }
  ],
  "sons": [ { "t": 0.9, "som": "clique" } ],
  "grain": false,
  "vignette": false
}
```
