# Comics (`quadrinhos`)

Comic book: thick black lines, halftone and sound-effect words. **When to use:** action, humor, heroes,
plot twists, "and then…".

## Palette
- Flat, strong colors: yellow `#ffd23f`, red `#e63946`, blue `#2a6fdb`, cyan `#4cc9f0`,
  skin `#f4c095`, white `#ffffff`, outline `#111111`.
- Night: strong blue sky `#1f4fbf` or navy `#14286b` with darker blue halftone, flat yellow moon,
  yellow windows. Still flat and strong, not dark and desaturated.

## Line and shapes
- Thick black outline on everything (`stroke='#111'`, 6 to 8 px, thinner on details).
- Halftone shadows: a `pattern` of black dots (3 to 4 px circles on a 10 px grid) over the
  shadow areas, clipped to the shape (`clipPath`).
- Action lines in the background (thin rays from a point) in impact scenes.
- Can have a panel border (thick black frame).

## Text
- When it fits, a speech or thought bubble with a tail, and a sound-effect word in a jagged burst
  ("BAM!", "CLIC!") in thick slanted letters, 1 to 3 words, away from the caption band.

## Framing
- Dramatic angles: close-ups of eyes and hands, low-angle shots.

## How to animate
- Strong poses that switch fast (hard cut between poses, short `ease-out`). Squash and stretch too, but
  short: 0.08 to 0.12 s per transition, no long settle.
- Speed lines behind whatever moves.
- The sound-effect word enters with a pop (scale 0 → 1.2 → 1), in a free corner: away from the caption and out of
  the action's path (not over the character or its trajectory).

## Finish
`grain: false`, `vignette: false`.

## Minimal example (9:16)

The fist thrusts forward and "BAM!" bursts in front of the action lines.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#ffd23f",
  "svg": "<defs><pattern id='halftone' width='10' height='10' patternUnits='userSpaceOnUse'><circle cx='5' cy='5' r='3' fill='#111111'/></pattern><clipPath id='fist_shade'><path d='M560 900 L700 900 L700 1040 L560 1040 Z'/></clipPath></defs><g stroke='#111111' stroke-width='4'><line x1='540' y1='960' x2='0' y2='300'/><line x1='540' y1='960' x2='300' y2='0'/><line x1='540' y1='960' x2='760' y2='0'/><line x1='540' y1='960' x2='1080' y2='280'/><line x1='540' y1='960' x2='1080' y2='900'/><line x1='540' y1='960' x2='1080' y2='1500'/><line x1='540' y1='960' x2='0' y2='1000'/><line x1='540' y1='960' x2='0' y2='1500'/></g><g id='fist'><path d='M-20 1040 L380 980 L380 940 L560 900 Q700 890 700 970 Q700 1050 560 1040 L380 1040 Z' fill='#f4c095' stroke='#111111' stroke-width='8' stroke-linejoin='round'/><rect x='560' y='900' width='140' height='140' fill='url(#halftone)' clip-path='url(#fist_shade)' opacity='0.5'/><path d='M590 930 L590 1010 M630 925 L630 1012' stroke='#111111' stroke-width='5'/><path d='M-20 1000 L380 950 L380 1060 L-20 1110 Z' fill='#2a6fdb' stroke='#111111' stroke-width='8' stroke-linejoin='round'/></g><g id='bam'><polygon points='760,560 810,650 900,590 890,690 990,700 910,760 980,840 880,830 870,930 800,860 740,940 720,840 620,860 680,780 600,720 700,700 680,600 750,650' fill='#e63946' stroke='#111111' stroke-width='8' stroke-linejoin='round'/><text x='800' y='790' font-family='Impact, Arial Black, sans-serif' font-size='96' font-weight='900' fill='#ffffff' stroke='#111111' stroke-width='5' text-anchor='middle' transform='rotate(-8 800 760)'>BAM!</text></g><rect x='20' y='20' width='1040' height='1880' fill='none' stroke='#111111' stroke-width='16'/>",
  "tracks": [
    { "target": "fist", "easing": "ease-out",
      "keyframes": [ { "t": 0.3, "x": -400 }, { "t": 0.55, "x": 0 } ] },
    { "target": "bam", "origin": [800, 750], "easing": "ease-out",
      "keyframes": [ { "t": 0.55, "scale": 0 }, { "t": 0.7, "scale": 1.2 }, { "t": 0.8, "scale": 1 } ] }
  ],
  "sons": [ { "t": 0.55, "som": "carimbo" } ],
  "grain": false,
  "vignette": false
}
```
