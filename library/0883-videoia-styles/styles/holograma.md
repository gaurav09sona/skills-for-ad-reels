# Hologram (`holograma`)

Sci-fi holographic projection: translucent cyan-blue light and scanlines. **When to use:** science
fiction, technology, data, planets, "what the future might look like".

## Palette
- Near-black background `#03070d`. Everything is cyan light `#4fd8ff` and `#9ff0ff`. No skin tones: only cyan.

## Line and shapes
- Thin, bright outlines with a very faint fill (`fill-opacity` 0.1 to 0.25), details as grid lines
  (wireframe).
- Glow around it: a copy of the drawing underneath with `feGaussianBlur` at stdDeviation 6 to 10.
- Horizontal scanlines over everything (a 6 px `pattern` with 1 px light, opacity 0.2).
- When it fits, a glowing projector base under the figure with the cone of light rising.
- Small interface text and targeting circles around it (`font-family='monospace'`).

## Framing
- The projected figure in the center, base below, interface around it.

## How to animate
- The figure spins slowly on its axis: scaleX 1 → 0.2 → 1.
- Light flicker (opacity 0.85 ↔ 1 every 0.1 to 0.2 s at some moments).
- Slipping bands: a slice offset horizontally for 0.1 s.
- Sounds: `glitch` on the glitches, `brilho` (sparkle) when something appears.

## Finish
`grain: false`, `vignette: true`.

## Minimal example (9:16)

The holographic planet spins on its axis above the projector base and flickers.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#03070d",
  "svg": "<defs><filter id='glow' x='-30%' y='-30%' width='160%' height='160%'><feGaussianBlur stdDeviation='8'/></filter><pattern id='scanlines' width='6' height='6' patternUnits='userSpaceOnUse'><rect width='6' height='1' fill='#9ff0ff'/></pattern><linearGradient id='cone' x1='0' y1='1' x2='0' y2='0'><stop offset='0' stop-color='#4fd8ff' stop-opacity='0.35'/><stop offset='1' stop-color='#4fd8ff' stop-opacity='0'/></linearGradient></defs><polygon points='440,1300 640,1300 860,620 220,620' fill='url(#cone)'/><ellipse cx='540' cy='1310' rx='170' ry='40' fill='#4fd8ff' opacity='0.5' filter='url(#glow)'/><ellipse cx='540' cy='1310' rx='170' ry='40' fill='none' stroke='#9ff0ff' stroke-width='4'/><g id='planet'><g fill='none' stroke='#4fd8ff' stroke-width='4'><g filter='url(#glow)' opacity='0.8'><circle cx='540' cy='880' r='230'/></g><circle cx='540' cy='880' r='230' fill='#4fd8ff' fill-opacity='0.12'/><ellipse cx='540' cy='880' rx='120' ry='230'/><line x1='540' y1='650' x2='540' y2='1110'/><ellipse cx='540' cy='880' rx='230' ry='70'/><ellipse cx='540' cy='780' rx='205' ry='40'/><ellipse cx='540' cy='980' rx='205' ry='40'/></g></g><g fill='none' stroke='#9ff0ff' stroke-width='3' opacity='0.8'><circle cx='540' cy='880' r='300' stroke-dasharray='20 14'/><path d='M200 520 L200 480 L240 480 M880 480 L920 480 L920 520'/></g><text x='130' y='440' font-family='monospace' font-size='34' fill='#9ff0ff'>TARGET 07 · 12.4 AU</text><rect width='1080' height='1920' fill='url(#scanlines)' opacity='0.2'/>",
  "tracks": [
    { "target": "planet", "origin": [540, 880], "easing": "ease-in-out", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "scaleX": 1, "opacity": 1 }, { "t": 0.9, "scaleX": 0.2, "opacity": 0.85 }, { "t": 1.0, "opacity": 1 }, { "t": 1.1, "opacity": 0.85 }, { "t": 1.8, "scaleX": 1, "opacity": 1 } ] }
  ],
  "sons": [ { "t": 0.2, "som": "brilho" } ],
  "grain": false
}
```
