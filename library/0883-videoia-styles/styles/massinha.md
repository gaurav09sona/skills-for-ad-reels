# Claymation (`massinha`)

Modeling-clay stop-motion. **When to use:** humor, short stories, kids, everyday situations.

## Palette
- Matte, saturated colors, no plastic shine: orange `#e8743b`, blue `#3f78c2`, green `#5aa14b`,
  yellow `#f2c14e`, pink `#e88aa0`; cardstock sky `#7fb6d9`; ground `#8a6a4a`.

## Line and shapes
- Chubby, rounded shapes with slightly irregular edges: `feTurbulence` + `feDisplacementMap`
  at scale 4 to 6 on each piece's group.
- Fingerprint texture and tool marks: fine noise and a few short, curved grooves in a slightly darker tone.
- At most one small, diffuse highlight; soft contact shadow.

## Characters
- Eyes as little white balls with black pupils, mouth made of a rolled clay snake (thick rounded stroke).

## Scenery
- Handmade set: clay houses, moon as a squashed disc, cardstock sky.

## How to animate
- In stop-motion jerks: keyframes every 0.1 to 0.12 s with linear `easing` and small steps.
- A light jitter on everything (x and y ±1 px switching every 0.12 s, `repeatUntil` the end), as if each frame
  were photographed.
- When talking or moving, the shape changes a little (scaleX/scaleY ±3%).

## Finish
`grain: true`, `vignette: true`.

## Minimal example (9:16)

The clay figure talks (its shape pulses) and everything jitters slightly.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#7fb6d9",
  "svg": "<defs><filter id='clay' x='-10%' y='-10%' width='120%' height='120%'><feTurbulence type='fractalNoise' baseFrequency='0.04' numOctaves='2' result='r'/><feDisplacementMap in='SourceGraphic' in2='r' scale='5'/></filter><filter id='fingerprint' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='1.2' numOctaves='1'/><feColorMatrix type='saturate' values='0'/></filter><radialGradient id='shadow' cx='0.5' cy='0.5' r='0.5'><stop offset='0' stop-color='#000000' stop-opacity='0.35'/><stop offset='1' stop-color='#000000' stop-opacity='0'/></radialGradient></defs><g id='jitter'><g filter='url(#clay)'><circle cx='820' cy='340' r='90' fill='#f2e6c0'/><path d='M0 1250 Q540 1210 1080 1250 L1080 1920 L0 1920 Z' fill='#8a6a4a'/><path d='M120 1250 L120 980 L260 880 L400 980 L400 1250 Z' fill='#e88aa0'/><rect x='220' y='1100' width='70' height='150' rx='30' fill='#5a3a2a'/></g><ellipse cx='620' cy='1260' rx='190' ry='34' fill='url(#shadow)'/><g id='figure'><g filter='url(#clay)'><path d='M480 1260 Q470 1000 620 980 Q770 1000 760 1260 Z' fill='#e8743b'/><circle cx='620' cy='870' r='130' fill='#f2c14e'/><path d='M560 760 Q600 740 640 762' fill='none' stroke='#d9a63a' stroke-width='6' stroke-linecap='round'/><circle cx='575' cy='860' r='30' fill='#ffffff'/><circle cx='665' cy='860' r='30' fill='#ffffff'/><circle cx='580' cy='866' r='13' fill='#111111'/><circle cx='660' cy='866' r='13' fill='#111111'/><path d='M585 930 Q620 955 655 930' fill='none' stroke='#a8462a' stroke-width='16' stroke-linecap='round'/><ellipse cx='585' cy='815' rx='18' ry='9' fill='#ffffff' opacity='0.25'/></g></g></g><rect width='1080' height='1920' filter='url(#fingerprint)' opacity='0.06'/>",
  "tracks": [
    { "target": "jitter", "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "x": 0, "y": 0 }, { "t": 0.12, "x": 1, "y": -1 }, { "t": 0.24, "x": -1, "y": 1 }, { "t": 0.36, "x": 0, "y": 0 } ] },
    { "target": "figure", "origin": [620, 1260], "easing": "linear", "repeatUntil": 3.2,
      "keyframes": [ { "t": 0.4, "scaleX": 1, "scaleY": 1 }, { "t": 0.5, "scaleX": 1.03, "scaleY": 0.97 }, { "t": 0.6, "scaleX": 0.98, "scaleY": 1.03 }, { "t": 0.7, "scaleX": 1, "scaleY": 1 } ] }
  ]
}
```
