# 90s anime (`anime90`)

90s cel animation: painted background, characters on cels, washed-out colors and film grain.
**When to use:** nostalgia, drama, science fiction, farewells, contemplative scenes.

## Palette
- Washed out and slightly warm: dusty purples and blues `#5a4f7a` / `#3e4a6e`, aqua green `#7fb8a8`,
  peach skin `#f3c6a5` with shadow `#d99a84`, pinkish late-afternoon sky `#e9a3a0` → `#f6d2a8`.
- Thin dark outline `#2a1f33` (not pure black).

## Line and shapes
- Painted background with soft gradients and a bit of texture.
- Characters on cels: flat colors with **one** hard-edged shadow tone (no gradient on skin).
- Big old-school anime eyes (tall iris with two highlights, pointed lashes), hair in spiky locks with
  a band highlight, defined shoulders and chin.

## Light
- Sunset or late afternoon; a slight color bleed on the bright edges.

## Framing
- Shots with a dramatic pause: the face still, with only the hair and clothes swaying in the wind.

## How to animate
- Limited animation: few keyframes (every 0.15 to 0.2 s, linear `easing`) for gestures.
- Eye sparkle, slow zoom (scale 1 → 1.05 on the scene), camera sliding over the background.

## Finish
Film grain on top (fine `feTurbulence` at low opacity). `grain: true`, `vignette: true`.

## Minimal example (9:16)

She looks at the horizon; only her hair sways, in few frames, and the camera slowly pushes in.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#e9a3a0",
  "svg": "<defs><linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#5a4f7a'/><stop offset='0.5' stop-color='#e9a3a0'/><stop offset='0.8' stop-color='#f6d2a8'/></linearGradient><filter id='film' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='1'/><feColorMatrix type='saturate' values='0'/></filter></defs><g id='scene'><rect width='1080' height='1920' fill='url(#sky)'/><path d='M0 1300 Q540 1240 1080 1300 L1080 1920 L0 1920 Z' fill='#3e4a6e'/><g stroke='#2a1f33' stroke-width='4' stroke-linejoin='round'><path d='M380 1920 L400 1500 Q540 1430 680 1500 L700 1920 Z' fill='#7fb8a8'/><path d='M540 1500 L680 1500 L700 1920 L560 1920 Z' fill='#5f988a' stroke='none'/><path d='M490 1500 L490 1400 L590 1400 L590 1500 Z' fill='#f3c6a5'/><path d='M410 1150 Q410 1000 540 990 Q670 1000 670 1150 L650 1300 Q600 1400 540 1410 Q480 1400 430 1300 Z' fill='#f3c6a5'/><path d='M540 990 Q670 1000 670 1150 L650 1300 Q600 1400 540 1410 Z' fill='#d99a84' stroke='none'/><path d='M470 1180 L520 1176 L516 1250 L472 1246 Z' fill='#ffffff'/><path d='M560 1176 L610 1180 L608 1246 L564 1250 Z' fill='#ffffff'/><path d='M482 1196 L512 1194 L510 1246 L484 1244 Z' fill='#4a3f8a' stroke='none'/><path d='M568 1194 L598 1196 L596 1244 L570 1246 Z' fill='#4a3f8a' stroke='none'/><circle cx='494' cy='1206' r='6' fill='#ffffff' stroke='none'/><circle cx='580' cy='1206' r='6' fill='#ffffff' stroke='none'/></g><g id='hair'><path d='M390 1180 L380 980 Q540 860 700 980 L690 1180 L650 1060 L600 1120 L560 1040 L500 1120 L460 1050 Z' fill='#5a3a4a' stroke='#2a1f33' stroke-width='4' stroke-linejoin='round'/><path d='M450 970 L560 930' stroke='#9a6a7a' stroke-width='14' stroke-linecap='round'/><path d='M690 1100 L760 1300 L700 1260 Z' fill='#5a3a4a' stroke='#2a1f33' stroke-width='4'/></g></g><rect width='1080' height='1920' filter='url(#film)' opacity='0.09'/>",
  "tracks": [
    { "target": "scene", "origin": [540, 1200], "easing": "ease-in-out",
      "keyframes": [ { "t": 0, "scale": 1 }, { "t": 4, "scale": 1.05 } ] },
    { "target": "hair", "origin": [540, 960], "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "rotate": 0 }, { "t": 0.18, "rotate": 1.5 }, { "t": 0.36, "rotate": 2.5 }, { "t": 0.54, "rotate": 1 }, { "t": 0.72, "rotate": 0 } ] }
  ]
}
```
