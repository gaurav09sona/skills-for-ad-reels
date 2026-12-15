# Neon cyberpunk (`neon`)

A city at night in the rain, neon signs and wet streets. **When to use:** the future, cities, crime, night,
technology with an air of mystery.

## Palette
- Tall, dark buildings in navy and purple `#0b0b1f`, `#1a1036`.
- Hot pink neon `#ff2bd6`, cyan `#22e6ff`, violet `#9b5cff`.

## Line and shapes
- Each neon is a bright stroke with a blurred copy underneath (`feGaussianBlur` at stdDeviation 6 to 12) so it glows.
- Wet ground reflecting the neons: a mirrored copy (`<use href='#plate'>` inside a `<g>` with
  `scale(1 -1)`), blurred and at opacity 0.3 to 0.4.
- Fine rain: light diagonal strokes at low opacity.
- Signs with short generic words ("OPEN", "HOTEL", symbols), **never brands**.

## Characters
- Dark, cut out against the light, with a neon rim on the outline (pink rim light on one side and cyan on the other).

## How to animate
- Rain falling in a loop (the rain group with y on `linear`, `repeatUntil` to the end).
- Neons flickering now and then (opacity 1 → 0.3 → 1, fast).
- Flying cars or lights crossing in the background; the camera rising or sliding slowly.

## Finish
`grain: true`, `vignette: true`.

## Minimal example (9:16)

Rain falls on the street; the "HOTEL" sign glitches and reflects on the wet ground.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#0b0b1f",
  "svg": "<defs><filter id='neon_glow' x='-30%' y='-30%' width='160%' height='160%'><feGaussianBlur stdDeviation='10'/></filter><filter id='reflection' x='-10%' y='-10%' width='120%' height='120%'><feGaussianBlur stdDeviation='6'/></filter><g id='plate'><rect x='300' y='640' width='480' height='170' rx='20' fill='none' stroke='#ff2bd6' stroke-width='10'/><text x='540' y='765' font-family='sans-serif' font-size='110' font-weight='700' fill='none' stroke='#22e6ff' stroke-width='6' text-anchor='middle' letter-spacing='12'>HOTEL</text></g></defs><rect x='0' y='200' width='280' height='1180' fill='#1a1036'/><rect x='800' y='120' width='280' height='1260' fill='#140c2c'/><rect x='280' y='400' width='520' height='980' fill='#100a26'/><rect x='840' y='300' width='40' height='60' fill='#9b5cff' opacity='0.6'/><rect x='940' y='420' width='40' height='60' fill='#22e6ff' opacity='0.5'/><rect x='60' y='380' width='40' height='60' fill='#ff2bd6' opacity='0.5'/><rect y='1380' width='1080' height='540' fill='#0e0b22'/><g id='sign'><g filter='url(#neon_glow)'><use href='#plate'/></g><use href='#plate'/></g><g transform='translate(0 2200) scale(1 -1)' opacity='0.35' filter='url(#reflection)'><use href='#plate'/></g><g transform='translate(540 1380)'><path d='M-50 0 L-40 -220 Q0 -250 40 -220 L50 0 Z' fill='#05040c'/><circle cx='0' cy='-270' r='40' fill='#05040c'/><path d='M-42 -210 L-50 0' stroke='#ff2bd6' stroke-width='4'/><path d='M42 -210 L50 0' stroke='#22e6ff' stroke-width='4'/></g><g id='rain'><g stroke='#9fdcff' stroke-width='3' opacity='0.35'><line x1='100' y1='-200' x2='80' y2='-120'/><line x1='300' y1='100' x2='280' y2='180'/><line x1='520' y1='-100' x2='500' y2='-20'/><line x1='760' y1='200' x2='740' y2='280'/><line x1='960' y1='0' x2='940' y2='80'/><line x1='180' y1='600' x2='160' y2='680'/><line x1='640' y1='900' x2='620' y2='980'/><line x1='880' y1='1100' x2='860' y2='1180'/><line x1='420' y1='1300' x2='400' y2='1380'/><line x1='60' y1='1100' x2='40' y2='1180'/><line x1='1000' y1='700' x2='980' y2='780'/></g></g>",
  "tracks": [
    { "target": "rain", "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "x": 0, "y": 0 }, { "t": 0.5, "x": -60, "y": 240 } ] },
    { "target": "sign", "easing": "linear",
      "keyframes": [ { "t": 1.4, "opacity": 1 }, { "t": 1.45, "opacity": 0.3 }, { "t": 1.55, "opacity": 1 }, { "t": 1.6, "opacity": 0.4 }, { "t": 1.65, "opacity": 1 } ] }
  ],
  "sons": [ { "t": 1.45, "som": "glitch" } ]
}
```
