# Style guide: FILL: piece title

> Written once the user picks a direction. It is the contract for scene.js: anything it leaves open falls back to references/house-rules.md and the brand kit. Replace every `FILL:` before building, and check from build/ with `Select-String -Path docs/style_guide.md -Pattern 'FILL:'`.

Direction: FILL: the named style from references/styles.md, and one line on the feel.
Approved: FILL: date. Log it in the Approvals log in docs/brief.md.
Signature move: FILL: one sentence. Check ledger.md: it must not repeat a recent piece's move.

## Palette [REQUIRED]

| Role | brand.json name, used as `var(--c-<name>)` | Hex | Where it appears | Contrast |
|---|---|---|---|---|
| Canvas | FILL | FILL | FILL | |
| Primary text | FILL | FILL | FILL | FILL: ratio on the canvas |
| Accent (one) | FILL | FILL | FILL | FILL |
| Secondary text | FILL | FILL | FILL | FILL |
| Texture or light | FILL | FILL | FILL | |

*One accent per piece. Value contrast carries hierarchy before colour does. Text needs 4.5:1 under 48 px and 3:1 above, measured on rendered pixels. Each brand.md lists measured ratios for its tokens.*

## Type [REQUIRED]

| Role | Font, used as `var(--f-<role>)` | Weight, style | 9x16 | 4x5 | 1x1 | 16x9 | Tracking | Case | Leading |
|---|---|---|---|---|---|---|---|---|---|
| Headline | FILL | FILL | FILL | FILL | | | FILL | sentence | FILL |
| Support | FILL | FILL | | | | | | | |
| Eyebrow or label | FILL | FILL | | | | | | small caps label | |
| CTA | FILL | FILL | | | | | | | |
| Annotation, where the kit allows one | | | | | | | | | |

*Fill the columns for the formats this piece renders and leave the rest blank. Minimums are in references/house-rules.md: nothing under 28 px on a 1080 short side, headlines 88-128 px for feed audiences, church references at least 26 px.*

## Grid and layout [REQUIRED]

| Format | Safe rect (formats.json) | Margins and columns | Headline zone | CTA and logo zone |
|---|---|---|---|---|
| FILL | FILL | FILL | FILL | FILL |

FILL: the compositional rule in a sentence or two: where the focal point sits, how 9x16 fills its band, where the logo signs. Asymmetric by default. Every layout difference goes through `pick()`.

## Motion signature [REQUIRED]

| Role | Spring preset | Notes |
|---|---|---|
| Big type, logo lockups, large objects | `heavy` | No overshoot on type. |
| Cards, containers, camera | `default` | |
| Buttons, toggles, leading edges | `snappy` | |
| Church titles, scripture | `gentle` | |
| Celebration pops only | `playful` | Mascots and stickers. Never type. |
| Indicators | `edges(t, stops, lead, trail)` | FILL: lead and trail presets |

FILL: entrances and exits (mask reveal, rise, morph, wipe), the stagger step and jitter, and any change to the presets above. Text swapped inside a morphing container uses `swapAlpha`: in 0.08 s after the morph starts, over 0.12 s, and out 0.1 s before the next morph, over 0.1 s. Springs for anything with mass; eases by role for the rest: fades, wipes and colour, exits that accelerate away, travel between rests and curves measured from a reference (motion-craft.md, Easing roles).

## Transitions [REQUIRED]

FILL: one or two transition families, when each one is used, and which moments are hard cuts (those go in `timeline.cuts`).

## Texture [REQUIRED]

FILL: grain (amount, seed, and whether it changes each frame through `hash1`), bloom, paper, blur. Or "none", with the reason.

## Sound style [REQUIRED]

FILL: mode and style, bpm, key, chord plan, the SFX names this piece uses and the events they belong to, and the loudness target (references/sound.md).

## References [REQUIRED]

| Reference | Take | Don't take |
|---|---|---|
| FILL | FILL | FILL |

*Write "none" when the direction came from a named style alone.*
