# Watercolor (`aquarela`)

Loose watercolor painting, done with a brush. **When to use:** poetry, nature, memories, travel, calm reflections.

## Palette
- Ultramarine `#3a5fb0`, ochre `#d9a441`, sienna `#b0603a`, olive green `#7a8a3a`, carmine pink `#d0506a`;
  sky in a wet gradient; the paper white `#fbf7ee` showing between the washes.

## Line and shapes
- Transparent washes of paint that bleed a little past the shape: `fill-opacity` 0.6 to 0.8 and a wobbly edge with
  `feTurbulence` + `feDisplacementMap` at scale 8 to 14.
- Pigment pooled at the edge: a slightly darker outline in the same color, low `stroke-opacity`, no black line.
- Washes spreading across the sky (large blurred circles, colors blending).
- Thick paper texture over everything; some outlines may have a light gray pencil line.
- Unlike Children's book: there is no brown outline and no soft rounded shapes here; it is brush painting.

- A character with overlapping parts (a paw under the body): paint the parts in opaque color and give the
  transparency to the whole group (`opacity` on an inner `<g>`), otherwise the overlap turns into a dark stripe.
- Paper texture: `feTurbulence` on a full-screen `<rect>` at opacity 0.1 to 0.15 (below that it barely shows).

## Night
- Sky in ultramarine and indigo washes (`#1e2a5a`, `#2f3f7a`) covering the whole screen (no white paper
  left over at the edges or between buildings); moon as a light wash with a blurred halo; windows in ochre.

## Framing
- Simple landscapes and objects with plenty of blank paper around them (by day).

## How to animate
- Calm: whatever **enters** the scene appears with a fade (opacity 0 → 1 in 0.6 s, like paint soaking into the paper);
  the scenery and the main character can be there from the start.
- The camera drifts slowly and the sky washes move very little.

## Finish
`grain: false`, `vignette: false`.

## Minimal example (9:16)

The boat appears like paint soaking into the paper; the sky washes drift.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#fbf7ee",
  "svg": "<defs><filter id='brush' x='-10%' y='-10%' width='120%' height='120%'><feTurbulence type='fractalNoise' baseFrequency='0.025' numOctaves='3' result='r'/><feDisplacementMap in='SourceGraphic' in2='r' scale='12'/></filter><filter id='wash' x='-50%' y='-50%' width='200%' height='200%'><feGaussianBlur stdDeviation='40'/></filter><filter id='paper' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='0.6' numOctaves='3'/><feColorMatrix type='saturate' values='0'/></filter></defs><g id='sky'><circle cx='300' cy='400' r='260' fill='#3a5fb0' opacity='0.35' filter='url(#wash)'/><circle cx='760' cy='560' r='300' fill='#d0506a' opacity='0.25' filter='url(#wash)'/><circle cx='560' cy='820' r='260' fill='#d9a441' opacity='0.3' filter='url(#wash)'/></g><g filter='url(#brush)'><path d='M-20 1100 Q540 1060 1100 1110 L1100 1500 L-20 1500 Z' fill='#3a5fb0' fill-opacity='0.55' stroke='#2a4a90' stroke-opacity='0.3' stroke-width='6'/><path d='M-20 1200 Q300 1180 600 1210 Q850 1190 1100 1220' fill='none' stroke='#2a4a90' stroke-opacity='0.35' stroke-width='10'/></g><g id='boat'><g filter='url(#brush)'><path d='M380 1080 L700 1080 L650 1150 L430 1150 Z' fill='#b0603a' fill-opacity='0.75' stroke='#8a4020' stroke-opacity='0.4' stroke-width='5'/><path d='M540 1070 L540 760 L700 1040 Z' fill='#fbf7ee' fill-opacity='0.9' stroke='#9a9a9a' stroke-opacity='0.6' stroke-width='3'/><path d='M530 1070 L530 800 L400 1040 Z' fill='#d0506a' fill-opacity='0.6'/></g></g><rect width='1080' height='1920' filter='url(#paper)' opacity='0.07'/>",
  "tracks": [
    { "target": "boat", "easing": "ease-in-out",
      "keyframes": [ { "t": 0.3, "opacity": 0 }, { "t": 0.9, "opacity": 1 } ] },
    { "target": "sky", "easing": "ease-in-out",
      "keyframes": [ { "t": 0, "x": 0, "y": 0 }, { "t": 4, "x": 30, "y": -10 } ] }
  ],
  "grain": false,
  "vignette": false
}
```
