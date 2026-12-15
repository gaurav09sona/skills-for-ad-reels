# Product research and the authentic brand kit

Use when: step 1 and 2 of `/create`, for any piece about a real product, company or person, before direction. Neither a guess nor a "brand-adjacent" look is acceptable: it is generic at best and impersonation at worst.

A brand kit is **authentic only if every value has a source**. The agent's job here is to find the sources, not to invent a look.

## 1. Research the product
Write the facts the piece may use: what it is, who it is for, the verbs it does, the exact words the product uses for itself (taglines, headings), and what you may not claim. Sources: the owner's words, the repo and README, the docs, the official site. Facts go in the product facts; **nothing is invented**.

## 2. Find the brand sources, in this order
1. **Files the owner supplied:** a `brand/` folder, press kit, Figma export, logo and mascot files. Ask for them first when the owner is present.
2. **The product itself, installed on this machine.** Apps, editor extensions and packages ship their own logos, mascots and style sheets. Search for the product's name (`find` under home, editor extension folders, `/opt`, app data, `node_modules`). Read **SVG fill values** and **CSS custom properties** (`--brand-*`, `--*-orange`), and note the file path for each. Read only; copy assets into `brand/assets/` for local use.
3. **The owner's official brand or press page and public docs.** Fetched pages usually come back as text without CSS, so say plainly when colours, fonts or logo rules were not visible. Taglines and headings from the page are voice, not brand rules.
4. **Nothing authentic found:** ask the owner **once** for the brand kit (logo, mascot, typeface, palette). Until then use **type only** with a neutral palette, label the piece unofficial and mark the kit `unverified`. Do not approximate a real brand's colours, logo or mascot from memory.

## 3. Write `brand.json` and the assets
```
{ "name": "...", "source": { "kind": "installed-product", "path": "...", "retrieved": "YYYY-MM-DD" },
  "logos":  [{ "id": "mark", "path": "brand/assets/logo.svg", "minSizePx": 48, "clearSpace": "...", "onBackgrounds": ["#..."] }],
  "mascot": { "path": "brand/assets/mascot.svg", "usage": "as supplied; move or scale whole, never redraw" },
  "palette": { "accent": { "hex": "#...", "source": "logo.svg fill" }, "ground": { "hex": "#...", "source": "css --x" } },
  "fonts": [{ "family": "...", "licence": "...", "fallback": "...", "source": "css font-family" }],
  "voice": { "say": ["exact product words"], "avoid": [] },
  "motion": { "personality": "from the product's own UI motion (cursor, typing, transitions)" },
  "logoPolicy": "only when no logo files exist: type-only, do not imitate",
  "locked": ["logos", "palette", "fonts"] }
```
Run `node tools/brand.mjs validate brand.json`. Third-party trademarks stay in the local project; do not commit or publish them without the owner's permission.

## 4. Rules
- **Locked means locked.** Logo, mascot, palette and typeface are constraints; the creative direction works inside them. The [palette library](color.md) fills gaps (support tones) and never replaces a brand colour.
- **Logo and mascot: use the supplied file, unmodified.** Never redraw, recolour, stretch, outline or "improve" them. Animate a mascot only as a whole (move, scale, rotate) unless it came as separate layers. Keep clear space and minimum size.
- **Typography is part of the brand.** Use the product's own type world: if it is a terminal tool, its monospace and prompt glyphs; if the product inherits the user's font, say so and pick a licensed look-alike, **flagged**, not silently substituted. Load and verify fonts ([bans](bans.md) 0.4).
- **Voice.** Reuse the product's exact words. Do not write taglines the product does not use, or invent numbers and customers.
- **Motion personality** comes from the product's own movement (a blinking caret, typed commands, a diff), not a generic preset.
- **Unofficial label.** A piece made without the owner's sign-off says so in the piece or its notes.

## 5. Check
`brand.json` validates; `tools/brand.mjs check <video> brand.json` reports the share of sampled pixels on the palette (a measure, not authenticity); open the contact sheet and confirm the logo or mascot is present, undistorted and clear of other elements. What you could not confirm (typeface identity, official guidelines) stays `unverified`.
