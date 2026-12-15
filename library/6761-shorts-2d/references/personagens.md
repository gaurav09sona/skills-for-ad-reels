# Characters

All characters come from one component, `Character` in `src/short/chars.tsx`, so the whole cast shares one style.

```tsx
export const MAYA: Palette = { skin: "#c98a62", shirt: "#3aa37a", shirtShade: "#2a7d5c", pants: "#3b3f52", shoes: "#f4f1ea", iris: "#3e2615", hair: "#2a1a14" };
export const Maya: React.FC<CharProps> = (p) => <Character {...p} palette={MAYA} hair="curly" build="kid" earrings="#f2c94c" />;
```

- **build**: `kid` (head centre at -700, about 1.6 m on screen at scale 1) or `adult` (-800). Scale with `s`.
- **hair**: `spiky`, `fringe`, `long`, `curly`, `bald`. New styles go in `hairBack` (behind the head) and `hairFront`
  (over the head), drawn for a head of radius 150 around (0, 0).
- **Silhouette first**: two characters on screen must be told apart by shape alone (hair, height, accessory).
- Women and girls get `long` or `curly` hair unless the user asks otherwise.

## Acting (props of every character)
| Prop | Values | Notes |
|---|---|---|
| `expr` | happy, grin, surprised, serious, worried, sad | change it every sentence; listeners react too |
| `pose` | stand, wave, hold, run, point | `hold` + `holding={<Thing/>}` puts an object in both hands |
| `look` | [x, y] in -1..1 | where the pupils point: at the speaker, at the object, at the camera |
| `blink` | 0..1 | `blinkAt(t, seed)` gives natural blinks every 2-4 s, a different seed per character |
| `mouth`, `talking` | 0..1, bool | lip sync: `mouth={lips(f, t, at(L, W), end(L))} talking={...}` only on the character's own quoted words |
| `bob` | units | `3 * Math.sin(t * 3)` breathing; `8 * Math.abs(Math.sin(t * 12))` running |
| `phase` | 0..1 | walk / run cycle, e.g. `(t * 1.6) % 1` |
| `flip` | bool | face the other way |

## Lip sync
`scripts/voice.py` writes `mouth.json`, the loudness of the voice for every frame (0..1). Opening the mouth by that value
gives syllable-accurate lip sync for free. Use it only while the character's own line is spoken: the narrator's words
should not move anybody's mouth.

## New body parts or poses
Add a case to `arm()` in `Body` (elbow and hand points relative to the shoulder) instead of a new drawing system. Keep
the outline (`LINE`, `OW`) on every shape.
