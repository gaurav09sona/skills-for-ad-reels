# Sets, camera, effects

## Sets (`src/short/sets.tsx`)
- World units: 1 unit = 1 px at zoom 1. Characters stand on **y = 1000**. The horizon of outdoor sets is at y ~ 420.
- Each set is a stack of `Layer`s with a parallax factor `p`: sky 0 (screen), clouds 0.15, houses 0.5, props 0.85, ground 1.
  Far layers move less than near ones, which reads as depth when the camera pushes or pans.
- Pastel fills (`PALETTE`), the same dark outline everywhere, simple geometry (boxes, triangles, circles), one highlight dot.
- Reuse few places and make them recognisable. Variants are cheaper than new sets: `Square` has `night` (blue sky,
  lit windows, moon). Add `Room`, `Insert` style sets for close-ups of objects.

## Camera (`move()` in `Episode.tsx`)
- `cam = { x, y, z }`: the world point at the centre of the frame and the zoom. Full body ~ z 0.9-1.1, medium shot
  ~1.4, close-up 1.6-2.0, wide establishing 0.6.
- Every shot moves: a slow push of 5-12 % over the shot. On the key word: a fast punch-in (0.3 s) plus an effect.
- Cut between sentences, never in the middle of a word.

## Effects (`src/short/fx.tsx`)
| Effect | When |
|---|---|
| `Sparkles` | a surprise, an idea, something special (on the word) |
| `Glow` | magic, discovery, an object that matters |
| `Vignette` | tension, sadness, the low point, the hook |
| `MOOD.memory` | flashbacks (washed, warm) |
| `MOOD.night` / `MOOD.tense` | night scenes / suspense |

Tears, sweat drops, impact lines, a spotlight circle and thought bubbles are drawn as SVG in the shot that needs them.

## Captions (`src/short/captions.tsx`)
Up to 3 words, breaking on punctuation and between lines; the word being spoken in yellow; Fredoka bold 92 px; top 1470 px.
Check stills: if a caption covers a face, move the camera, not the caption.
