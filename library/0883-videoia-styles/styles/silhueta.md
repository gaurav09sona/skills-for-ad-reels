# Silhouette (`silhueta`)

Black figures against a strong sky. **When to use:** horror, drama, epic moments, farewells.

## Palette
- Everything in front is flat black `#07060c`, with no detail inside.
- Sky in a strong gradient: orange sunset `#ff8a3d` and magenta `#c2185b`, huge moon `#f5e6c8`, red
  `#8b0d0d` for horror.

## Line and shapes
- The outline and the pose tell the story: clear profiles, arms away from the body, objects easy to
  recognize by shape alone (dead tree, house with a chimney, fence).

## Characters
- In profile or in an open pose; hands and head clearly separated from the body.

## Light
- A big disc of sun or moon behind the action. The only light in front can be a beam or a lit window.

## Framing
- Low horizon, sky filling two thirds; the figure cut out against the disc.

## How to animate
- Readable pose moves: arm pointing, head turning, slow step.
- The sun or moon sinks slowly (y, linear); birds fly across; the beam sweeps.

## Finish
`grain: true`, `vignette: true`.

## Minimal example (9:16)

The figure raises its arm and points at the setting sun.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#2a0c2e",
  "svg": "<defs><linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#2a0c2e'/><stop offset='0.45' stop-color='#c2185b'/><stop offset='0.75' stop-color='#ff8a3d'/></linearGradient></defs><rect width='1080' height='1920' fill='url(#sky)'/><g id='sun'><circle cx='540' cy='1050' r='320' fill='#ffd27a'/></g><path d='M0 1300 Q300 1220 540 1260 Q800 1300 1080 1230 L1080 1920 L0 1920 Z' fill='#07060c'/><path d='M120 1270 L130 1000 L90 940 M130 1040 L190 960 M130 1100 L70 1060' stroke='#07060c' stroke-width='22' stroke-linecap='round' fill='none'/><g transform='translate(640 1262)'><path d='M-34 0 L-26 -170 L-40 -330 Q0 -360 40 -330 L26 -170 L34 0 Z' fill='#07060c'/><circle cx='0' cy='-380' r='42' fill='#07060c'/><g id='arm'><path d='M0 -320 L-10 -170' stroke='#07060c' stroke-width='26' stroke-linecap='round'/></g></g>",
  "tracks": [
    { "target": "arm", "origin": [0, -320], "easing": "ease-in-out",
      "keyframes": [ { "t": 0.6, "rotate": 0 }, { "t": 1.6, "rotate": 130 } ] },
    { "target": "sun", "easing": "linear",
      "keyframes": [ { "t": 0, "y": 0 }, { "t": 4, "y": 60 } ] }
  ]
}
```
