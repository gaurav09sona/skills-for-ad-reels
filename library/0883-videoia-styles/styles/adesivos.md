# Stickers (`adesivos`)

Collage explainer: die-cut stickers with a white border and colorful sticky notes on cream paper.
**When to use:** explainers, lists, tips, "3 reasons to…", idea summaries.

## Palette
- Cream paper background `#f1e9d8` with light grain; sky blue `#b2d6e4` for outdoor scenes; near black
  `#1a1714` for the last scene.
- Outline ink `#2a221c`. Notes: lime `#cfe57a`, aqua `#a7e3d8`, yellow `#f6d55c`, pink `#f4b8cb`,
  orange `#f6a65a`, lavender `#c9b8f2`. Red stamp `#d23a2f`.

## Line and shapes
- Everything is a die-cut sticker: the silhouette drawn **twice**, first with `stroke='#ffffff'`
  `stroke-width='22'` `stroke-linejoin='round'` (the white border), then on top with the fill and a 5 px
  `#2a221c` ink outline. Flat colors with a single shadow tone.
- Short shadow below: `feDropShadow` dy 6, stdDeviation 4, opacity 0.25.
- Sticky notes for the ideas: rectangles slightly rotated (−4° to 4°) with a torn top edge
  (zigzag), a small label on top ("01 · THE PROBLEM") and the title in marker lettering.
- Paper tags with a hand-drawn arrow; punchlines in ransom-note letters (each letter in its own
  rectangle, with a different color and tilt); rubber stamp (double red frame, all caps, rotated).

## Text
- Titles and tags in marker lettering: `font-family='Marcador, Permanent Marker, Comic Sans MS, cursive'`
  ("Marcador" is VídeoIA's marker font; elsewhere the player falls back to the next font it has).
- The lettering is wide: up to 12 letters per line at font-size 72 in vertical; break into more lines and keep an 80 px margin.

## Characters
- Cute and stocky (about four heads tall): big head, big eyes, big hands and boots.

## Framing
- Idea board: one main note in the middle, stickers around it. In vertical, the caption goes on a tag
  from y 1300 to 1600: keep text and tags out of that caption band.

## How to animate
- Each piece pops in: scale 0 → 1.12 → 1 in 0.25 s (`ease-out`), with a ±6° turn that settles.
- Then a light paper jitter: x and y ±1 px and rotate ±0.8° changing every 0.13 s, `linear`, `repeatUntil` to the end.
- Stamps slam down: scale 1.6 → 1 in 0.12 s.
- Sounds: `pop` on each entrance, `papel` (paper) on notes, `carimbo` (stamp) on the stamp, `whoosh` on what crosses the screen.

## Finish
`grain: true`, `vignette: false`.

## Minimal example (9:16)

The "01 · THE PROBLEM" note pops in and keeps jittering; a light bulb sticker beside it.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#f1e9d8",
  "svg": "<defs><filter id='shadow' x='-10%' y='-10%' width='120%' height='130%'><feDropShadow dx='0' dy='6' stdDeviation='4' flood-color='#000000' flood-opacity='0.25'/></filter></defs><g id='note'><g transform='rotate(-3 540 700)' filter='url(#shadow)'><path d='M240 470 L270 450 L300 470 L330 450 L360 470 L390 450 L420 470 L450 450 L480 470 L510 450 L540 470 L570 450 L600 470 L630 450 L660 470 L690 450 L720 470 L750 450 L780 470 L810 450 L840 470 L840 930 L240 930 Z' fill='#cfe57a'/><text x='290' y='560' font-family='Marcador, Permanent Marker, Comic Sans MS, cursive' font-size='34' fill='#2a221c'>01 · THE PROBLEM</text><text x='290' y='690' font-family='Marcador, Permanent Marker, Comic Sans MS, cursive' font-size='72' fill='#2a221c'>Nobody</text><text x='290' y='790' font-family='Marcador, Permanent Marker, Comic Sans MS, cursive' font-size='72' fill='#2a221c'>sleeps well</text></g></g><g id='bulb'><g filter='url(#shadow)'><path d='M800 1000 Q800 900 880 900 Q960 900 960 1000 Q960 1050 920 1090 L920 1140 L840 1140 L840 1090 Q800 1050 800 1000 Z' fill='#f6d55c' stroke='#ffffff' stroke-width='22' stroke-linejoin='round'/><path d='M800 1000 Q800 900 880 900 Q960 900 960 1000 Q960 1050 920 1090 L920 1140 L840 1140 L840 1090 Q800 1050 800 1000 Z' fill='#f6d55c' stroke='#2a221c' stroke-width='5' stroke-linejoin='round'/><rect x='846' y='1140' width='68' height='36' rx='8' fill='#8a8178' stroke='#2a221c' stroke-width='5'/></g></g>",
  "tracks": [
    { "target": "note", "origin": [540, 700], "easing": "ease-out",
      "keyframes": [ { "t": 0.3, "scale": 0, "rotate": -6 }, { "t": 0.47, "scale": 1.12, "rotate": 2 }, { "t": 0.55, "scale": 1, "rotate": 0 } ] },
    { "target": "bulb", "origin": [880, 1040], "easing": "linear", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "x": 0, "y": 0, "rotate": 0 }, { "t": 0.13, "x": 1, "y": -1, "rotate": 0.8 }, { "t": 0.26, "x": -1, "y": 1, "rotate": -0.8 }, { "t": 0.39, "x": 0, "y": 0, "rotate": 0 } ] }
  ],
  "sons": [ { "t": 0.3, "som": "pop" } ],
  "vignette": false
}
```
