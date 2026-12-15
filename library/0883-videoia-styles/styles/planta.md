# Blueprint (`planta`)

Engineering drawing in white lines on blue paper. **When to use:** how something works, engineering,
inventions, machines, architecture.

## Palette
- Blueprint blue background `#0f3b7a` to `#134a96`; white lines `#ffffff`; white grid at opacity 0.15.

## Line and shapes
- Fine grid: a 40 px `pattern`, 1 px lines.
- Everything in thin white lines (1.5 to 3 px, no fill): front and side views, cross-sections, the
  character as a clean line drawing.
- Drafting elements: dimension lines with arrows and numbers ("1200", "Ø 40"), dashed center lines,
  construction circles, diagonal hatching on cross-sections, a title block in the corner (outside the caption band).

## Text
- Technical lettering: `font-family='monospace'`, all caps, small.

## How to animate
- Lines appear as if being drawn: a group with scaleX or scaleY 0 → 1 from a point, `ease-out`.
- Dimension lines come in after the drawing.
- Exploded view: the parts separate (each one sliding out) and come back.

## Finish
`grain: false`, `vignette: false`.

## Minimal example (9:16)

The gear is drawn, the dimension line appears and the shaft slides out in an exploded view.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#134a96",
  "svg": "<defs><pattern id='grid' width='40' height='40' patternUnits='userSpaceOnUse'><path d='M40 0 L0 0 L0 40' fill='none' stroke='#ffffff' stroke-width='1' opacity='0.15'/></pattern><marker id='arrow' viewBox='0 0 10 10' refX='10' refY='5' markerWidth='8' markerHeight='8' orient='auto-start-reverse'><path d='M0 0 L10 5 L0 10' fill='none' stroke='#ffffff' stroke-width='1.5'/></marker></defs><rect width='1080' height='1920' fill='url(#grid)'/><line x1='540' y1='520' x2='540' y2='1300' stroke='#ffffff' stroke-width='1.5' stroke-dasharray='30 8 6 8' opacity='0.7'/><line x1='240' y1='900' x2='840' y2='900' stroke='#ffffff' stroke-width='1.5' stroke-dasharray='30 8 6 8' opacity='0.7'/><g id='gear'><g fill='none' stroke='#ffffff' stroke-width='3'><circle cx='540' cy='900' r='220'/><circle cx='540' cy='900' r='180'/><circle cx='540' cy='900' r='60'/><path d='M520 680 L520 640 L560 640 L560 680 M520 1120 L520 1160 L560 1160 L560 1120 M320 880 L280 880 L280 920 L320 920 M760 880 L800 880 L800 920 L760 920'/></g></g><g id='dimension'><line x1='320' y1='1220' x2='760' y2='1220' stroke='#ffffff' stroke-width='2' marker-start='url(#arrow)' marker-end='url(#arrow)'/><line x1='320' y1='1200' x2='320' y2='1240' stroke='#ffffff' stroke-width='1.5'/><line x1='760' y1='1200' x2='760' y2='1240' stroke='#ffffff' stroke-width='1.5'/><text x='540' y='1200' font-family='monospace' font-size='34' fill='#ffffff' text-anchor='middle'>Ø 440</text></g><g id='shaft'><rect x='510' y='840' width='60' height='120' fill='none' stroke='#ffffff' stroke-width='3'/><path d='M510 860 L530 840 M510 900 L570 840 M510 940 L570 880 M530 960 L570 920' stroke='#ffffff' stroke-width='1.5'/></g><g transform='translate(620 140)' fill='none' stroke='#ffffff' stroke-width='2'><rect width='380' height='140'/><line x1='0' y1='70' x2='380' y2='70'/><text x='20' y='50' font-family='monospace' font-size='30' fill='#ffffff' stroke='none'>GEAR A</text><text x='20' y='118' font-family='monospace' font-size='26' fill='#ffffff' stroke='none'>SCALE 1:5 · SH 01</text></g>",
  "tracks": [
    { "target": "gear", "origin": [540, 900], "easing": "ease-out",
      "keyframes": [ { "t": 0.2, "scaleX": 0, "opacity": 0 }, { "t": 0.25, "opacity": 1 }, { "t": 0.8, "scaleX": 1 } ] },
    { "target": "dimension", "easing": "ease-out",
      "keyframes": [ { "t": 1.0, "opacity": 0 }, { "t": 1.3, "opacity": 1 } ] },
    { "target": "shaft", "easing": "ease-in-out",
      "keyframes": [ { "t": 1.6, "x": 0 }, { "t": 2.2, "x": 380 }, { "t": 3.2, "x": 380 }, { "t": 3.8, "x": 0 } ] }
  ],
  "grain": false,
  "vignette": false
}
```
