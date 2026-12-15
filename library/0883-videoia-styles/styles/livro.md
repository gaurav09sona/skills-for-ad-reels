# Children's book (`livro`)

Children's book illustration: round, soft shapes, brown outline and watercolor painting. **When to use:**
children's stories, fables, lessons, nursery songs, bedtime stories.

## Palette
- Warm pastel: soft blue-gray sky `#a9c3d6`, butter yellow `#f6e3a1`, pink `#f2b5b0`,
  sage green `#a8c49a`, terracotta `#d98b6a`, coral `#f08a7a`. No flat black and no hard shadows.
- Dark brown outline `#5b4636`.

## Line and shapes
- Round shapes, no points and no perspective: low houses with rounded roofs, lollipop trees, gentle
  hills, a friendly moon, four-pointed stars.
- Outline `#5b4636` of 3 to 5 px with `stroke-linejoin='round'`.
- Watercolor: slightly wobbly edges (`feTurbulence` + `feDisplacementMap` with scale 6 to 10 on the drawing
  group), soft washes in the sky and a paper texture on top (`feTurbulence` at low opacity).

## Characters
- Very big round head, dot eyes, rosy cheeks, small smile, brightly colored clothes.

## Light
- Bright and cheerful; it can be a moonlit night, but without heavy darkness.

## Framing
- A book page: character in the center, simple scenery around it, lots of sky.

## How to animate
- Calm and gentle (`ease-in-out`): a light bounce when walking or jumping, twinkling stars, a smiling moon.

## Finish
`grain: true`, `vignette: false` (bright scene).

## Minimal example (9:16)

The child hops on the hill; a star twinkles.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#a9c3d6",
  "svg": "<defs><filter id='watercolor' x='-5%' y='-5%' width='110%' height='110%'><feTurbulence type='fractalNoise' baseFrequency='0.03' numOctaves='2' result='r'/><feDisplacementMap in='SourceGraphic' in2='r' scale='8'/></filter><filter id='paper' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2'/><feColorMatrix type='saturate' values='0'/></filter></defs><g filter='url(#watercolor)' stroke='#5b4636' stroke-width='4' stroke-linejoin='round'><circle cx='820' cy='360' r='110' fill='#f6e3a1'/><path d='M-20 1250 Q300 1050 620 1220 Q860 1120 1100 1200 L1100 1920 L-20 1920 Z' fill='#a8c49a'/><path d='M180 1180 L180 1000 Q180 930 260 900 Q340 930 340 1000 L340 1180 Z' fill='#d98b6a'/><rect x='240' y='1080' width='42' height='70' rx='18' fill='#f6e3a1'/><path d='M860 1180 L860 1020' fill='none'/><circle cx='860' cy='960' r='80' fill='#8fb27f'/></g><g id='star'><path d='M300 300 Q310 340 350 350 Q310 360 300 400 Q290 360 250 350 Q290 340 300 300 Z' fill='#f6e3a1' stroke='#5b4636' stroke-width='3'/></g><g id='child'><g transform='translate(560 1210)' stroke='#5b4636' stroke-width='4' stroke-linejoin='round'><path d='M-60 0 L-50 -150 Q0 -180 50 -150 L60 0 Z' fill='#f08a7a'/><circle cx='0' cy='-250' r='100' fill='#fbe0c8'/><path d='M-100 -260 Q-90 -360 0 -360 Q90 -360 100 -260 Q60 -310 0 -300 Q-60 -310 -100 -260 Z' fill='#7a5038'/><circle cx='-34' cy='-240' r='7' fill='#5b4636' stroke='none'/><circle cx='34' cy='-240' r='7' fill='#5b4636' stroke='none'/><circle cx='-60' cy='-205' r='16' fill='#f2b5b0' stroke='none'/><circle cx='60' cy='-205' r='16' fill='#f2b5b0' stroke='none'/><path d='M-16 -200 Q0 -188 16 -200' fill='none' stroke-width='3'/></g></g><rect width='1080' height='1920' filter='url(#paper)' opacity='0.07'/>",
  "tracks": [
    { "target": "child", "origin": [560, 1210], "easing": "ease-in-out", "repeatUntil": 3.6,
      "keyframes": [ { "t": 0.4, "y": 0, "scaleY": 1 }, { "t": 0.55, "y": 0, "scaleY": 0.94 }, { "t": 0.8, "y": -70, "scaleY": 1.04 }, { "t": 1.05, "y": 0, "scaleY": 1 } ] },
    { "target": "star", "origin": [300, 350], "repeatUntil": 4,
      "keyframes": [ { "t": 0, "scale": 1 }, { "t": 0.6, "scale": 0.7 }, { "t": 1.2, "scale": 1 } ] }
  ],
  "vignette": false
}
```
