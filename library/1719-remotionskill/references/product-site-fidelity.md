# Product site fidelity — mandatory for gallery and product films

Load **`on-brand.md`** first — then this file for layout and site structure.

Pair with `layout-uniqueness.md` and `fast-paced-output.md`.

## The rule

**If a real marketing site exists, the film must look like that brand** — colors, typefaces, copy, pacing, media style, and UI — not a generic dark dashboard with one accent swapped in.

The viewer should recognize the product from the **homepage layout**: nav, hero copy, CTA style,
typography, section structure, and app surface — before they read the company name.

## Ship blockers (product films)

- Generic browser mock with fake metrics chart as the only UI
- Hero copy invented instead of taken from the live site
- Same nav/CTA/button style across all gallery films
- Accent color correct but layout unrelated to the product site
- No scroll or pan through actual site sections
- Film could be any SaaS with the logo changed

## Workflow

### 1. Brand read (mandatory)

Create `projects/[name]/brand-read.json` — see `on-brand.md` and `projects/_template/brand-read.json`.

Then site audit:

```md
Site audit:
- URL:
- Personality: playful | luxury | instrument | devtools | institution | consumer | editorial
- Light or dark mode:
- Hero headline (verbatim):
- Hero subline (verbatim):
- Primary CTA label + style (pill, outline, color):
- Fonts (display / body / mono):
- Color roles (canvas, surface, accent(s)):
- Nav items:
- Iconic UI/media from product:
- Pacing fit: fast / slow / medium for this brand?
- Deviations (and why):
```

Use the actual homepage. Do not invent taglines.

### 2. Site spec → tokens

Map discovered values into `siteSpecs` or project tokens:

- `mode`: light | dark
- `nav[]`, `hero[]`, `heroSub`, `cta`, `ctaSecondary`
- Product-specific body: code blocks, chat prompts, library panels, waveforms

### 3. Film structure

**Invent per brand** — no default beat map. Structure follows `brand-read.json` personality + `design-variation.json` topology.

Examples:
- **instrument** (Oura): score rings → hypnogram → Today tab
- **devtools** (Linear): issue list → keyboard shortcut → ship animation
- **luxury** (watch): product macro holds → slow type resolve
- **playful**: fast UI state comedy → dense cuts

See `on-brand.md` personality table for pacing targets.

### 4. remotionskill launch trailer

The **remotionskill** gallery entry must mirror **videoskill.ideatr.dev**:

- Sticky nav with logo + links
- Linear blur-slide hero (kicker, h1, sub, white 3D btn-pop)
- Gallery section: "Real products. Directed to brand."
- Install command terminal beat
- Flat black tokens from `brand/BRAND.md`

## Implementation

- Build `MarketingSitePage` per product — one component faithful to that homepage
- Per-product body modules: `showcase/src/components/site/SiteBodies.tsx`
- Shared motion primitives: `showcase/src/components/site/primitives.tsx` (cursor, typewriter, syntax, eased scroll)
- Wrap in `BrowserChrome` with correct `https://domain` in URL bar
- Animate `scrollY` through the page with easing — tab switches mid-scroll where the site has tabs
- Cursor click on primary CTA in hero scene
- Cold open: company name + domain slam before browser appears
- Zoom to focused `/app` surface in beat 03 — still on-brand
- See `showcase/src/data/siteSpecs.ts` for verbatim hero copy from live sites

## Cross-reference

| Need | Reference |
|------|-----------|
| Brand tokens + personality pacing | `on-brand.md` |
| Layout variety between beats | `layout-uniqueness.md` |
| Pacing + music | `fast-paced-output.md` |
| Brand tokens | `brand/BRAND.md` |
| Product UI cause/effect | `SKILL.md` → Product and UI videos |

## Critique pass

Scrub the film muted. Ask:

1. Would a user of this product recognize their marketing site in frame 1?
2. Is the CTA the same shape and label as the live site?
3. Does beat 02 show sections that exist on the homepage — not a invented dashboard?
4. Could this film belong to a different company with a palette swap?

If yes to #4, redo the site audit.
