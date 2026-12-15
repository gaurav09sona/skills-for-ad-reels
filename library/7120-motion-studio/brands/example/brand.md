# Example Church: motion brand notes

A placeholder kit so the skill works out of the box. Copy this folder, rename it, and replace every value with your own brand (see brands/README.md).

Values live in tokens.json, which new_project.py turns into each build's assets/brand.json. This file says what each value is for in motion and which rules travel with it.

## Colour

| tokens.json | Hex | Job in motion | Contrast |
|---|---|---|---|
| `bg` | #1F2933 | dark canvas, the default background | white 14.76:1, accent 4.44:1 |
| `bg2` | #2E3A46 | raised panels on the dark canvas | white 11.6:1, accent 3.49:1 |
| `text`, `white` | #FFFFFF | type on dark canvases | |
| `text_muted` | #A3ADB8 | secondary text on `bg` or `bg2` | 6.48:1 on `bg`, 5.1:1 on `bg2` |
| `accent` (teal) | #2A9D8F | display words, buttons, fills, progress bars, the logo mark | white on it 3.32:1, ink on it 4.44:1 |
| `accent_deep` | #1E6F65 | accent-coloured text on light surfaces | 5.64:1 on warm white |
| `ink` | #1F2933 | headlines on light surfaces, labels on the accent | 13.93:1 on warm white |
| `body` | #3E4C59 | body text on light surfaces | 8.32:1 on warm white |
| `warm_white` | #FBF8F3 | light surfaces and cards | |

- White labels on the accent reach only 3.32:1, so keep them at 48 px or larger. Accent-coloured text on `bg` is 4.44:1, just under 4.5:1, so it stays at 48 px or larger too, and on `bg2` the same.
- Grain and compression pull contrast down, so re-measure rendered pixels for anything near a limit (4.5:1 under 48 px, 3:1 above).

## Type

| Role, used as `var(--f-<role>)` | Font | Job |
|---|---|---|
| `display` | Raleway 900 italic | headlines, pull quotes |
| `display_roman` | Raleway 900 upright | card titles and big numerals (the italic file has old-style figures only) |
| `body` | Hanken Grotesk 400, 600, 700 | support lines, UI, captions, small caps eyebrows |

- All three fonts are SIL Open Font License files (fonts/OFL.txt).
- Use the variables, never typed family names: Raleway's internal family name is "Raleway Thin" (references/troubleshooting.md).

## Logo

| tokens.json | What it is |
|---|---|
| `full_color_on_dark` | placeholder lockup for dark canvases |
| `full_color_on_light` | placeholder lockup for light canvases |
| `full_white`, `full_black` | one-colour placeholder lockups |

The placeholder SVGs have three parts (wordmark, mark, wordmark) with transparent gaps between them, so the logo recipe (references/recipes.md, recipe 09) can split them. Swap in your real files. PNG or SVG both work.

## Voice on screen

- Short sentences, contractions, plain words.
- No em dashes.
- Put your own brand's banned words and naming rules in tokens.json `rules` and here.
