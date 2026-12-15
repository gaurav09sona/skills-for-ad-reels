---
name: remotion-product-ads
description: >-
  Build short vertical advertisement videos for physical products (dietary
  supplements, cosmetics, food, gadgets) with Remotion (React). Use this
  whenever the user wants to make a promo/ad/reel/Short/TikTok clip for a
  product from a product photo plus some marketing copy (a hook, benefits, a
  price) — even if they don't say "Remotion". Covers a reusable 4-scene
  ProductAd template (Hook → Product → Benefit → CTA), props-driven variants,
  readable on-screen text timing for phone viewing, tasteful motion, product
  background removal, and Cyrillic-safe typography. Reach for this on requests
  like "make an ad for this supplement", "turn this photo into a promo video",
  "vertical product reel", or "redo the ad with different colors/bigger text".
---

# Remotion Product Ads

Make polished, short (~15–25 s) **vertical 1080×1920** ad videos for a single
physical product, rendered deterministically with [Remotion](https://remotion.dev)
(React → MP4). The user typically supplies **one product photo** and a few lines
of **marketing copy**; you assemble a clip that reads well on a phone.

## The core idea: one template, many videos as props

There is a single reusable component, **`ProductAd`**, with four scenes played
through a spring `TransitionSeries`:

1. **Hook** — one attention line (a discount, a question, a promise).
2. **Product** — the product image + its name + a short tagline.
3. **Benefit** — what the product does (chips *or* a prose paragraph).
4. **CTA** — the price + optional call-to-action + the legal disclaimer.

Everything is driven by a Zod-validated props schema. **A new video is a new
`<Composition>` with new `defaultProps` — you almost never edit scene code.**
When a genuinely new capability is needed (a new font, a bigger product, custom
durations), add it as an **optional prop with a backward-compatible default** so
existing videos are untouched. This discipline is what keeps a growing library
of ads maintainable.

The full template code (schema + `ProductAd` + the four scenes + font loading)
is in `references/productad-template.md`. Drop it into `src/ProductAd/` of a
Remotion project and register compositions in `src/Root.tsx`. Read that file
before writing or modifying template code.

## Readability is the master constraint

These clips are watched **on phones**, muted, while scrolling. If a viewer
can't finish reading a line before it leaves, the ad failed. So **timing is
driven by reading speed, not by "snappy UI" instincts.**

- Budget **~2.5–3 words per second** of on-screen time for text the viewer must
  read, plus a beat to enter/exit. A 24-word benefit sentence needs ~8–10 s, not
  2 s.
- Scene durations are per-video (`hookDuration`, `productDuration`,
  `benefitDuration`, `ctaDuration` props, in frames at 30 fps). Size each scene
  to its text. Total `durationInFrames` on the `<Composition>` =
  **sum of scene durations − (number_of_transitions × transition_frames)**
  (e.g. 3 transitions × 20 = 60).
- **Prefer large type.** On a 1080-wide canvas viewed on a phone, err bigger:
  hook ~100px, product name ~72px, benefit body ~56px, price ~110px. The
  disclaimer is intentionally the smallest but must still be legible (~24px).
- Never silently change the user's copy to make it fit. If it won't fit
  readably, lengthen the scene or raise the font size — don't trim words. The
  legal disclaimer (e.g. the supplement "not a medicine" notice) is boilerplate
  you add, not the user's ad copy.

## Motion: quiet, purposeful, physical

Good motion here is nearly invisible — it removes jarring cuts and adds life
without begging for attention. Distilled principles (see
`references/animation-and-timing.md` for the full rationale):

- Animate **only `transform` and `opacity`** (GPU-friendly, no layout shift).
- Entrances use a **critically-damped spring** (`{ damping: 200 }`) = a strong
  ease-out with no bounce. Elements should feel like they arrive, then settle.
- **Never animate from `scale(0)`.** Nothing in the real world appears from
  nothing — start at `scale(0.95)` combined with opacity.
- Stagger multi-item reveals slightly (words in the hook, benefit chips) so they
  cascade instead of popping in all at once.
- A slow, subtle zoom (~1.0 → 1.06 over the scene) on the product photo keeps an
  otherwise-static shot alive.

## Look & feel: theming

The template ships light and dark treatments; pick what flatters the product.

- **Background**: `bgGradient` (any CSS gradient/solid) or `backgroundImage`
  (a photo, auto-darkened for legibility). Set `light: true` for dark text on a
  light background; omit it for white text on dark.
- **Accent color** (`accentColor`) threads through highlighted words, tagline,
  benefit accents, and CTA — pull it from the product's own packaging or an
  industry palette.
- **Product cutout**: for a clean "floating on white/solid" look, remove the
  photo's background first with `scripts/cutout.py` (rembg/u2net subject
  segmentation — works even on white products), then set `productCutout: true`
  so the shadow follows the product's silhouette instead of a photo rectangle.
- **`productScale`** enlarges the product image without touching layout code.

Choosing a palette + style: if the `ui-ux-pro-max` skill is available, its
`--design-system` search is a fast way to get a product-appropriate palette and
font pairing. Treat its *color/typography* advice as useful; ignore its
*animation-timing* advice here — its "150–300 ms" rule is for clickable UI, not
for text a viewer must read.

## Typography

- Default body font is **Montserrat** (loaded via `@remotion/google-fonts`,
  embedded into the render for deterministic output, includes Cyrillic).
- For a more crafted look, use the optional `fontHeading` / `fontBody` props
  (e.g. a serif like **Lora** for headings + a sans like **Raleway** for body).
- **Cyrillic caveat**: many Google fonts are Latin-only. Before choosing a font
  for Russian (or other Cyrillic) copy, verify it ships a `cyrillic` subset, or
  the text silently falls back and breaks. Lora, Raleway, Montserrat, PT Sans,
  and Nunito are safe choices.

## Icons

Use real vector icons, never emoji (emoji render inconsistently and can't be
themed). `@heroicons/react` is a clean MIT set; import a solid icon and style it
like any element: `<CheckCircleIcon style={{ width: 48, color: accentColor }} />`.
Good for prefixing benefit points with a check/leaf/bolt.

## Workflow: adding a new video

1. **Get inputs**: the product photo (identify the product) and the copy. Map
   the copy to the four scenes. Decide theme/accent from the packaging.
2. **(Optional) cutout**: `python scripts/cutout.py <photo> --outdir public/products`
   → `<name>-cut.png`. Copy the photo into the project's `public/products/`.
3. **Add a `<Composition>`** in `src/Root.tsx` with the product's `defaultProps`
   and per-scene durations sized to the copy. Compute `durationInFrames`.
4. **Verify before rendering** (cheap, catches layout/overflow problems):
   - `npm run lint`
   - render a still per scene: `npx remotion still <CompId> out/s.png --frame=<n>`
   - **look at the PNGs** — check nothing is clipped, text fits, contrast is fine.
5. **Render**: `npx remotion render <CompId> "<output>.mp4"`.

Iterating on an existing ad (new colors, bigger text, bigger product) is just a
new composition (or edited props) + re-render — never a rewrite.

## Reference files

- `references/productad-template.md` — the complete, ready-to-use component code
  (schema, `ProductAd`, `HookScene`, `ProductScene`, `BenefitScene`,
  `CtaScene`, font loading). Read before touching template code.
- `references/animation-and-timing.md` — the reasoning behind the timing and
  motion choices, for when you need to deviate thoughtfully.
- `scripts/cutout.py` — product background removal (needs `pip install rembg pillow`).
