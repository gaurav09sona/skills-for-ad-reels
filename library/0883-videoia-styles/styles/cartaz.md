# Vintage poster (`cartaz`)

Retro poster printed in 3 or 4 inks. **When to use:** history, period advertising, events, travel,
"the day when…".

## Palette
- Only 3 or 4 flat inks across the whole scene, for example: dark red `#8e2b25`, navy `#1f2b4a`,
  mustard `#d9a441` and the paper cream `#efe2c4`. Black becomes navy.

## Line and shapes
- Aged cream paper with stains and worn edges (`feTurbulence` in a brown tone at low opacity, darker
  corners).
- Simple, strong geometric shapes, flat perspective, figures as stylized silhouettes with few details.
- Print misregistration: one of the inks offset 3 to 4 px (copy the layer with a `transform` and opacity 0.7).

## Text
- A short title in heavy poster lettering (thick serif or condensed sans serif, all caps, 1 to 3
  words) in a band at the top, away from the caption band.

## Framing
- Poster composition: a strong central figure, rays or a sun behind it, title on top.

## How to animate
- Restrained: elements slide in whole, without deforming (`ease-out`).
- A spotlight glow that turns slowly; the title stamping in (scale 1.3 → 1 in 0.15 s).

## Finish
`grain: true`, `vignette: true`.

## Minimal example (9:16)

The title stamps in at the top; the sun's rays turn slowly behind the lighthouse.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#efe2c4",
  "svg": "<defs><filter id='worn' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='0.012' numOctaves='3'/><feColorMatrix type='matrix' values='0 0 0 0 0.35  0 0 0 0 0.22  0 0 0 0 0.1  0 0 0 0.9 -0.3'/></filter></defs><g id='rays'><g fill='#d9a441'><polygon points='540,1100 470,0 610,0'/><polygon points='540,1100 1080,140 1080,380'/><polygon points='540,1100 1080,900 1080,1160'/><polygon points='540,1100 0,140 0,380'/><polygon points='540,1100 0,900 0,1160'/></g></g><circle cx='540' cy='1100' r='240' fill='#8e2b25'/><path d='M0 1500 L1080 1500 L1080 1920 L0 1920 Z' fill='#1f2b4a'/><g transform='translate(3 4)' opacity='0.7'><path d='M470 1500 L490 1000 L590 1000 L610 1500 Z' fill='#8e2b25'/></g><path d='M470 1500 L490 1000 L590 1000 L610 1500 Z' fill='#1f2b4a'/><rect x='482' y='1150' width='116' height='60' fill='#efe2c4'/><rect x='480' y='930' width='120' height='70' fill='#d9a441'/><polygon points='470,930 540,870 610,930' fill='#1f2b4a'/><g id='title'><rect x='90' y='150' width='900' height='220' fill='#1f2b4a'/><text x='540' y='300' font-family='Georgia, serif' font-size='110' font-weight='900' fill='#efe2c4' text-anchor='middle' letter-spacing='6'>LIGHTHOUSE</text></g><rect width='1080' height='1920' filter='url(#worn)' opacity='0.45'/>",
  "tracks": [
    { "target": "title", "origin": [540, 260], "easing": "ease-out",
      "keyframes": [ { "t": 0.3, "scale": 1.3, "opacity": 0 }, { "t": 0.32, "opacity": 1 }, { "t": 0.45, "scale": 1 } ] },
    { "target": "rays", "origin": [540, 1100], "easing": "linear",
      "keyframes": [ { "t": 0, "rotate": 0 }, { "t": 4, "rotate": 12 } ] }
  ],
  "sons": [ { "t": 0.45, "som": "carimbo" } ]
}
```
