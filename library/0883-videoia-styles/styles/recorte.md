# Paper cutout (`recorte`)

Cut-paper collage and shadow theater, in stop-motion. **When to use:** legends, fables, history,
myths, folk tales.

## Palette
- Colored paper: dark blue `#1f2c4a`, kraft `#b98b5a`, beige `#e9d8b4`, wine `#7a2632`, golden yellow `#e2b23c`.

## Line and shapes
- Every shape with a ragged edge, like hand-cut paper (paths with small steps and crooked corners).
- A soft shadow under each layer: `filter` with `feGaussianBlur` + `feOffset` (or `feDropShadow`).
- Paper texture over everything: `feTurbulence` on a full-screen `<rect>` at low opacity.

## Characters
- Separate pieces (head, torso, upper arm, forearm, leg), joined by gold brads at the joints
  (circle `#d4a63a`), rotating only at those joints.

## Light
- No realistic light: volume comes from the layers and the short shadows between them.

## Framing
- A theater-stage scene: layers from front to back (hills, houses, paper moon), character in profile.

## How to animate
- In jerks, like stop-motion: keyframes every 0.12 s with linear `easing` and small offsets.
- Joints rotating in steps (rotate 0, −12, −25, −38 every 0.12 s).

## Finish
`grain: true`, `vignette: true`.

## Minimal example (9:16)

The paper character raises its arm toward the moon, in jerks.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#1f2c4a",
  "svg": "<defs><filter id='shadow' x='-20%' y='-20%' width='140%' height='140%'><feDropShadow dx='4' dy='8' stdDeviation='6' flood-color='#000000' flood-opacity='0.4'/></filter><filter id='paper' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/><feColorMatrix type='saturate' values='0'/></filter></defs><path d='M760 260 L840 248 L902 290 L930 360 L918 438 L866 494 L790 512 L720 486 L676 424 L672 350 L708 290 Z' fill='#e2b23c' filter='url(#shadow)'/><path d='M-20 1180 L180 1040 L330 1090 L520 960 L700 1060 L880 990 L1100 1120 L1100 1920 L-20 1920 Z' fill='#b98b5a' filter='url(#shadow)'/><path d='M-20 1380 L240 1300 L560 1350 L820 1290 L1100 1360 L1100 1920 L-20 1920 Z' fill='#7a2632' filter='url(#shadow)'/><g transform='translate(420 1300)' filter='url(#shadow)'><path d='M-50 0 L-46 -150 L-60 -300 L-40 -310 L40 -308 L58 -296 L48 -150 L52 0 Z' fill='#e9d8b4'/><path d='M-36 -312 L-44 -380 L-20 -420 L22 -424 L48 -392 L42 -330 L18 -310 Z' fill='#e9d8b4'/><circle cx='26' cy='-376' r='6' fill='#1f2c4a'/><g id='arm'><path d='M-10 -290 L120 -282 L124 -256 L-8 -262 Z' fill='#e9d8b4'/><circle cx='0' cy='-276' r='9' fill='#d4a63a'/></g></g><rect width='1080' height='1920' filter='url(#paper)' opacity='0.08'/>",
  "tracks": [
    { "target": "arm", "origin": [0, -276], "easing": "linear",
      "keyframes": [ { "t": 0.6, "rotate": 0 }, { "t": 0.72, "rotate": -12 }, { "t": 0.84, "rotate": -25 }, { "t": 0.96, "rotate": -38 }, { "t": 1.08, "rotate": -48 } ] }
  ],
  "sons": [ { "t": 0.6, "som": "papel" } ]
}
```
