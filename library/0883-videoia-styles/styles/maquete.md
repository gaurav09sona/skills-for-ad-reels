# Miniature (`maquete`)

A miniature seen from above with a tilt-shift effect. **When to use:** cities, routines, traffic, logistics,
"a day in the life", processes with many tiny people.

## Palette
- Saturated toy colors and strong daylight: asphalt `#5a5f66`, road markings `#f4f1e6`, grass `#6cc24a`,
  roofs `#e2563c` / `#3c8de2`, walls `#f6e7c8`, little cars in red, yellow, blue. At night: warm tiny
  lights `#ffcf6b`.

## Line and shapes
- Streets, houses, sponge trees (textured circles), lampposts and tiny people.
- Seen from above and far away, slightly tilted: roofs and the tops of things show.

## What sells the miniature: focus
- Only a horizontal band in the middle is sharp; the top and bottom thirds are blurred.
- Do this by putting the top and bottom elements in groups with `feGaussianBlur` at stdDeviation 6 to 10
  (or increasing blur in bands).
- Can show the edge of the model's base at the bottom, like a wooden board.

## Characters
- Small in frame: tiny people 30 to 60 px tall.

## How to animate
- Fast and a bit jerky: little cars driving straight, tiny people walking back and forth.
- The camera can slide slowly horizontally (x on the scene group).

## Finish
`grain: false`, `vignette: true`.

## Minimal example (9:16)

A little car crosses the sharp street; houses above and trees below are blurred.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#6cc24a",
  "svg": "<defs><filter id='blur1' x='-10%' y='-10%' width='120%' height='120%'><feGaussianBlur stdDeviation='9'/></filter><filter id='blur2' x='-10%' y='-10%' width='120%' height='120%'><feGaussianBlur stdDeviation='4'/></filter></defs><g filter='url(#blur1)'><rect width='1080' height='560' fill='#5fae43'/><rect x='80' y='120' width='220' height='180' fill='#f6e7c8'/><polygon points='60,130 190,40 320,130' fill='#e2563c'/><rect x='420' y='160' width='260' height='200' fill='#f6e7c8'/><polygon points='400,170 550,70 700,170' fill='#3c8de2'/><rect x='800' y='100' width='200' height='240' fill='#f6e7c8'/><polygon points='780,110 900,30 1020,110' fill='#e2563c'/></g><g filter='url(#blur2)'><rect y='560' width='1080' height='160' fill='#6cc24a'/><circle cx='180' cy='640' r='40' fill='#3f8f2c'/><circle cx='880' cy='630' r='46' fill='#3f8f2c'/></g><rect y='720' width='1080' height='360' fill='#5a5f66'/><rect x='0' y='892' width='120' height='14' fill='#f4f1e6'/><rect x='240' y='892' width='120' height='14' fill='#f4f1e6'/><rect x='480' y='892' width='120' height='14' fill='#f4f1e6'/><rect x='720' y='892' width='120' height='14' fill='#f4f1e6'/><rect x='960' y='892' width='120' height='14' fill='#f4f1e6'/><rect y='1080' width='1080' height='60' fill='#d8d2c0'/><g id='person'><rect x='620' y='1088' width='14' height='36' rx='6' fill='#2b4a9a'/><circle cx='627' cy='1080' r='9' fill='#f1c7a0'/></g><g id='car'><rect x='-200' y='780' width='170' height='86' rx='18' fill='#e2563c'/><rect x='-170' y='792' width='100' height='60' rx='10' fill='#ffd2c6'/><rect x='-200' y='770' width='24' height='12' fill='#222222'/><rect x='-54' y='770' width='24' height='12' fill='#222222'/><rect x='-200' y='864' width='24' height='12' fill='#222222'/><rect x='-54' y='864' width='24' height='12' fill='#222222'/></g><g filter='url(#blur1)'><rect y='1180' width='1080' height='740' fill='#6cc24a'/><circle cx='160' cy='1340' r='110' fill='#3f8f2c'/><circle cx='520' cy='1420' r='130' fill='#4ea336'/><circle cx='900' cy='1330' r='120' fill='#3f8f2c'/><rect y='1760' width='1080' height='160' fill='#8a5a34'/></g>",
  "tracks": [
    { "target": "car", "easing": "linear",
      "keyframes": [ { "t": 0.2, "x": 0 }, { "t": 2.6, "x": 1500 } ] },
    { "target": "person", "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "x": 0 }, { "t": 1, "x": 60 }, { "t": 2, "x": 0 } ] }
  ],
  "grain": false
}
```
