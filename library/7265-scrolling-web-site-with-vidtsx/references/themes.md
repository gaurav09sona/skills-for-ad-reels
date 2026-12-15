# Themes: 50 ready materials, offered when the user wants one

`references/themes/` holds the 50 themes of [Hallmark](https://github.com/nutlope/hallmark)
(MIT, Together AI): one file and one picture each, plus `texture.md`, the texture recipes
some of them name. `scripts/themes.mjs` deals, shows and extracts them.
`references/themes/gallery.html` shows all 50 on one page.

## 1. What a theme is, and is not

A theme is a **material**: paper, ink, faces, rules, radius, depth, texture, controls, motion
speed and voice, with real token values. It never sets what the page contains, in what
order or in what shape. Two businesses in one theme make two different pages.

So a theme replaces part of STEP 1 (palette, type and surfaces) and nothing else:
- STEP 0's concept pitch still happens: the journey, the one signature, the swap test. A
  theme with no concept is exactly the template page the owner calls AI slop.
- The theme's picture is someone else's page. Read it for palette balance, type voice and
  surfaces, never for layout. A page that copies the picture's composition fails the swap
  test.
- `ai-tells.md`, the sweep and the fresh-eyes critic apply as on any build.

## 2. When to offer it (STEP 0)

Ask once, in the interview batch, after the brand-assets question:

> Start from a ready theme, or design the look from scratch?
> - **Show me 3 themes that fit** (I deal three and show you their pictures)
> - **Design from scratch** (a world made only for this brand)
> - **I'll pick from all 50** (opens the gallery)

Mark one "(Recommended)" by the situation:
- **From scratch** when the client brings a brand (logo, colours, photos), or the concept is
  itself the look (a thermal scene, a code look from `code-looks.md`).
- **Three themes** when the brand is new or thin and the user wants speed, or cannot
  describe a look ("make it nice").

## 3. Dealing three

Write the brief in English, 8 to 20 words: the business and its category words, the
audience, two or three tone words. A local trade's category is translated for you
(a plumber reads as repair, contractor, tools, workshop).

```bash
node scripts/themes.mjs deal "leak detection plumber for homes, honest, technical, fast" \
  --sheet review/themes.jpg [--genre editorial] [--exclude formwork]
```

- It prints three themes that fit and differ (no two share both a paper band and a display
  class), each with its material line, picture and file. A pick marked `[wildcard]` barely
  matched: say so.
- `--sheet` writes the three pictures side by side. Open it for the user (`open
  review/themes.jpg` on macOS) and look at it yourself with the Read tool.
- Then ask with AskUserQuestion: one option per theme (its name, and the material line as
  the description), plus "none of these, design from scratch". Re-deal with `--exclude`
  when the user wants three more.
- `--exclude` also keeps one theme off two of the owner's sites: STEP 1's rule, one
  distinct world per brand, still holds.

"I'll pick from all 50": `open references/themes/gallery.html`, then `themes.mjs show <slug>`.

## 4. Applying the chosen theme (STEP 1)

1. **Read the theme file whole**, and look at its picture once.
2. **Tokens:** `node scripts/themes.mjs tokens <slug> --out src/theme.css`, imported first.
   The values are OKLCH; keep them. A colourway table under the tokens offers alternates.
   Name the one taken in the spec.
3. **Type, for a Hebrew site:** `node scripts/themes.mjs fonts <slug>` prints the theme's
   faces and the Hebrew faces matched to its display class (all checked on Google Fonts
   for a Hebrew subset):

   | Display class | Hebrew display | Hebrew body |
   |---|---|---|
   | roman-serif | Frank Ruhl Libre (or David Libre, Bona Nova) | Heebo or Assistant |
   | high-contrast-serif | Bellefair | Assistant |
   | slab-serif | Suez One | Heebo |
   | grotesk-sans | IBM Plex Sans Hebrew (or Heebo) | Heebo or Assistant |
   | grotesk-heavy | Rubik 800 | Heebo |
   | display-condensed | Karantina | Rubik |
   | display-heavy | Secular One | Assistant |
   | geometric-sans | Rubik | Assistant |
   | rounded-sans | Varela Round (or Fredoka) | Assistant |
   | mono | Cousine (a Hebrew mono) | IBM Plex Sans Hebrew |
   | pixel | Karantina (no Hebrew pixel face exists) | Rubik |
   | blackletter | Noto Rashi Hebrew, heads only | Heebo |

   - Keep the theme's Latin face first in the stack and the Hebrew face after it
     (`"General Sans", "Heebo", sans-serif`). Latin words and figures stay in the theme's
     voice, and Hebrew falls through to the Hebrew face. Check one screenshot for the two
     faces' sizes; adjust with `size-adjust` on the Hebrew `@font-face` if they clash.
   - The Hebrew laws win over the theme (`rtl-hebrew.md`): no italics, no letter-spacing on
     Hebrew, mirrored motion. A theme whose voice is tracked capitals keeps them for Latin
     only.
   - Self-host the fonts (`landing-craft.md` section 2). A font that needs a paid licence is
     replaced by its free match (the theme files name Fontshare faces, which are free).
4. **Surfaces, Range, Controls, Motion, Voice, Do-nots:** follow them as written. Their Range
   bullets are how the material makes sections without a photograph: use them to keep the
   page from reading as a gallery.
5. **Translate Hallmark's references.** The files mention files this skill does not ship:
   - `layout.md` and the composition names: this skill's spec and concept decide layout;
   - `texture.md`: it is included, as `references/themes/texture.md`;
   - gate numbers in parentheses, such as (63) or (67): the tells in `ai-tells.md`;
   - `theme.mjs scaffold`, `validate` and `index`: use `themes.mjs tokens` instead.
6. **Record it in the spec:** `Theme: <name> (Hallmark, MIT), colourway, Hebrew faces`, plus
   a comment above the tokens in the CSS crediting it.

## 5. The gates do not change

- The swap test, `ai-tells.md` and the critic judge a themed page exactly like a custom
  one. A theme does not excuse a tell: the theme authors avoided them on purpose.
- The critic is not told the page uses a theme. It judges the screen.
- Report it honestly: "built in the Formwork theme" in the handoff, never presented as a
  look designed from nothing.
