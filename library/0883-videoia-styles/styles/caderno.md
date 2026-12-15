# Notebook (`caderno`)

Explanatory doodles on grid-paper notebook. **When to use:** lessons, step-by-step explanations, reasoning,
math, science, "how it works".

## Palette
- Light paper `#f7f5ee`, light-blue grid `#bcd3e6`, red margin `#e58a8a`, dark-blue ink `#24324a`.
- Highlighter: yellow `#ffe45c`, pink `#ff9ec4`, green `#9be38f`, at opacity 0.6.

## Line and shapes
- Notebook grid: a 40 px `pattern` with 2 px `#bcd3e6` lines; vertical red margin 110 px from the left.
- Everything in pen: `#24324a` strokes of 5 to 6 px, round `stroke-linecap` and `stroke-linejoin`, slightly crooked
  lines as if hand-drawn (soft curves, no perfect ruler lines). Almost no fill.
- Highlighter patches spilling a bit outside the outline.
- Simple, expressive doodles: round-headed stick figures, curved arrows, speech bubbles, little stars.

## Text
- `font-family='Marcador, Permanent Marker, Comic Sans MS, cursive'` ("Marcador" is VídeoIA's marker font; elsewhere
  the player falls back to the next font it has). Up to 12 letters per line at font-size 72 in vertical, 80 px
  margin on each side. The highlighter behind the word with about 20% slack on each side.
- Important words circled or underlined with a pen stroke.

## Framing
- One idea per shot in the middle of the page. In vertical, the caption goes in a label from y 1300 to 1600: keep it clear.

## How to animate
- Each stroke appears growing from start to end: the group with `scaleX` 0 → 1 and `origin` at the start of the stroke,
  over 0.3 to 0.6 s, `ease-out`.
- Words and drawings enter with a small pop (scale 0.8 → 1.05 → 1) and then keep a light jitter
  (rotate ±0.6° every 0.15 s, `linear`, `repeatUntil` the end).
- Sounds: `papel` (paper) or `tique` (tick) when something is written, `pop` when a drawing appears, `ding` on a conclusion.

## Finish
`grain: false`, `vignette: false`.

## Minimal example (9:16)

The word "idea" appears with highlighter and the arrow is drawn to the bulb.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#f7f5ee",
  "svg": "<defs><pattern id='grid' width='40' height='40' patternUnits='userSpaceOnUse'><path d='M40 0 L0 0 L0 40' fill='none' stroke='#bcd3e6' stroke-width='2'/></pattern></defs><rect width='1080' height='1920' fill='url(#grid)'/><line x1='110' y1='0' x2='110' y2='1920' stroke='#e58a8a' stroke-width='3'/><g id='word'><path d='M250 560 Q420 545 610 556 Q630 600 606 640 Q420 652 248 640 Q232 600 250 560 Z' fill='#ffe45c' opacity='0.6'/><text x='300' y='625' font-family='Marcador, Permanent Marker, Comic Sans MS, cursive' font-size='96' fill='#24324a'>idea</text><path d='M250 660 Q430 676 600 662' fill='none' stroke='#24324a' stroke-width='6' stroke-linecap='round'/></g><g id='arrow'><path d='M440 700 Q470 860 640 930' fill='none' stroke='#24324a' stroke-width='6' stroke-linecap='round'/><path d='M600 900 L645 932 L596 950' fill='none' stroke='#24324a' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/></g><g id='bulb'><path d='M700 980 Q700 880 780 880 Q860 880 860 980 Q860 1030 825 1060 L825 1110 L735 1110 L735 1060 Q700 1030 700 980 Z' fill='none' stroke='#24324a' stroke-width='6' stroke-linejoin='round'/><path d='M745 1130 L815 1130 M752 1150 L808 1150' stroke='#24324a' stroke-width='6' stroke-linecap='round'/><path d='M780 830 L780 790 M890 880 L920 855 M670 880 L640 855' stroke='#24324a' stroke-width='6' stroke-linecap='round'/></g>",
  "tracks": [
    { "target": "word", "origin": [430, 600], "easing": "ease-out",
      "keyframes": [ { "t": 0.3, "scale": 0.8, "opacity": 0 }, { "t": 0.45, "scale": 1.05, "opacity": 1 }, { "t": 0.6, "scale": 1 } ] },
    { "target": "arrow", "origin": [440, 700], "easing": "ease-out",
      "keyframes": [ { "t": 0.9, "scale": 0, "opacity": 0 }, { "t": 0.92, "opacity": 1 }, { "t": 1.4, "scale": 1 } ] },
    { "target": "bulb", "origin": [780, 1000], "easing": "ease-out",
      "keyframes": [ { "t": 1.4, "scale": 0.8, "opacity": 0 }, { "t": 1.55, "scale": 1.05, "opacity": 1 }, { "t": 1.7, "scale": 1 } ] }
  ],
  "sons": [ { "t": 0.3, "som": "papel" }, { "t": 1.5, "som": "ding" } ],
  "grain": false,
  "vignette": false
}
```
