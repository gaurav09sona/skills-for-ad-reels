# Codex Pet output contract

## Package layout

```text
${CODEX_HOME:-$HOME/.codex}/pets/<pet-id>/
├── pet.json
└── spritesheet.webp
```

`pet.json`:

```json
{
  "id": "pet-id",
  "displayName": "Pet Name",
  "description": "One short sentence.",
  "spritesheetPath": "spritesheet.webp"
}
```

The package directory name and `id` should match.

## Sprite atlas

- Format: WebP preferred; PNG is valid during intermediate processing.
- Total dimensions: `1536x1872`.
- Grid: 8 columns × 9 rows.
- Cell size: `192x208`.
- Final background: transparent.
- No gutters, labels, grid lines, borders, or extra frames.
- Every unused trailing cell must be fully transparent.

## Row contract

| Row | State | Used columns | Frames | Timing |
|---:|---|---|---:|---|
| 0 | `idle` | 0–5 | 6 | 280, 110, 110, 140, 140, 320 ms |
| 1 | `running-right` | 0–7 | 8 | 120 ms each, final 220 ms |
| 2 | `running-left` | 0–7 | 8 | 120 ms each, final 220 ms |
| 3 | `waving` | 0–3 | 4 | 140 ms each, final 280 ms |
| 4 | `jumping` | 0–4 | 5 | 140 ms each, final 280 ms |
| 5 | `failed` | 0–7 | 8 | 140 ms each, final 240 ms |
| 6 | `waiting` | 0–5 | 6 | 150 ms each, final 260 ms |
| 7 | `running` | 0–5 | 6 | 120 ms each, final 220 ms |
| 8 | `review` | 0–5 | 6 | 150 ms each, final 280 ms |

## State meanings

- `idle`: calm breathing, blinking, or tiny body movement.
- `running-right`: directional locomotion to the right.
- `running-left`: directional locomotion to the left; mirror only when the character design remains semantically correct.
- `waving`: a clear greeting gesture without detached wave marks.
- `jumping`: anticipation, lift, peak, descent, and settle without floor effects.
- `failed`: readable sad, error, or deflated reaction without floating symbols.
- `waiting`: expectant pose indicating approval, help, or user input is needed.
- `running`: active work, thinking, scanning, typing, or focused processing; not literal jogging.
- `review`: focused inspection or consideration.
