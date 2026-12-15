# Anime (`anime`)

Japanese animation in flat vector, more saturated colors and dramatic light. **When to use:** emotion, drama,
action, romance, stories with a twist.

## Palette
- More saturated than the default: orange sunset `#ff7a59` → purple `#6a2c70`, bright blue sky, light skin
  `#ffd9c2`, hair in strong colors (navy `#2b2d6e`, brown, pink), colored irises `#3c7be0`.

## Line and shapes
- Flat vector, thin outline only where it matters (eyelash, eyebrow, chin).
- Hair in spiky locks with bangs (pointed polygons), one highlight band.

## Characters
- Big eyes with colored iris, pupil and one or two white highlights; upper eyelash as a thick stroke.
- Eyebrows show the emotion; minimal nose; small mouth.

## Light
- Dramatic: sunset, backlight, strong light on one side of the face (a gradient or light band on one side).

## Framing
- Face and eye close-ups in emotional moments; wide shots with a big sky.
- Speed lines (thin white straight lines) behind fast actions.

## How to animate
- Blinking, hair swaying in the wind (rotate ±3 on the lock, origin at the root), a tear rolling down (y).
- Fast actions with a short `ease-out` and speed lines appearing (opacity 0 → 1 → 0).

## Finish
`grain: true`, `vignette: true`.

## Minimal example (9:16)

Face close-up at sunset; she blinks and her bangs sway.

```json
{
  "version": 1,
  "duration": 4,
  "background": "#6a2c70",
  "svg": "<defs><linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ff9a6b'/><stop offset='0.6' stop-color='#c8487a'/><stop offset='1' stop-color='#6a2c70'/></linearGradient></defs><rect width='1080' height='1920' fill='url(#sky)'/><circle cx='540' cy='900' r='300' fill='#ffd9c2'/><path d='M540 600 A300 300 0 0 1 840 900 L840 1000 Q700 1150 540 1200 Z' fill='#f2b9a0'/><g id='eyes'><ellipse cx='430' cy='920' rx='62' ry='84' fill='#ffffff'/><ellipse cx='650' cy='920' rx='62' ry='84' fill='#ffffff'/><ellipse cx='435' cy='935' rx='44' ry='62' fill='#3c7be0'/><ellipse cx='655' cy='935' rx='44' ry='62' fill='#3c7be0'/><circle cx='437' cy='945' r='22' fill='#10142e'/><circle cx='657' cy='945' r='22' fill='#10142e'/><circle cx='416' cy='905' r='14' fill='#ffffff'/><circle cx='636' cy='905' r='14' fill='#ffffff'/><path d='M362 850 Q430 820 500 850' stroke='#10142e' stroke-width='14' fill='none' stroke-linecap='round'/><path d='M580 850 Q650 820 718 850' stroke='#10142e' stroke-width='14' fill='none' stroke-linecap='round'/></g><path d='M500 1080 Q540 1100 580 1080' stroke='#a0485a' stroke-width='8' fill='none' stroke-linecap='round'/><g id='bangs'><polygon points='230,860 280,560 400,660 540,500 680,660 800,560 850,860 760,720 650,800 560,690 470,800 330,720' fill='#2b2d6e'/><path d='M420 620 L520 560' stroke='#6c74c9' stroke-width='14' stroke-linecap='round'/></g>",
  "tracks": [
    { "target": "eyes", "origin": [540, 920],
      "keyframes": [ { "t": 1.2, "scaleY": 1 }, { "t": 1.28, "scaleY": 0.1 }, { "t": 1.38, "scaleY": 1 } ] },
    { "target": "bangs", "origin": [540, 520], "easing": "ease-in-out", "repeatUntil": 4,
      "keyframes": [ { "t": 0, "rotate": 0 }, { "t": 0.8, "rotate": 2 }, { "t": 1.6, "rotate": 0 } ] }
  ]
}
```
