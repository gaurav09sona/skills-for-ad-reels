# design.md — VANTA Atelier (E-commerce / product drop)

## Brand feel
Editorial, tactile, premium streetwear. The product is the hero. Gallery, not a
generic Shopify theme. Confident, art-directed, a little raw.

## Color tokens
```
--bg:           #0B0B0C   /* off-black */
--bg-elevated:  #141416
--text:         #FAF7F2   /* bone */
--text-muted:   #8A8A85
--accent:       #E8FF59   /* electric lime (NOT purple) */
--accent-ink:   #0B0B0C   /* text on accent */
--line:         rgba(250,247,242,0.12)
```

## Typography
- Display: "Clash Display" 600–700 (tight tracking -0.03em, huge).
- Body: "Inter" 400–500.
- Labels/specs: "Space Mono".
- Scale: h1 clamp(3rem,9vw,9rem) · h2 clamp(2rem,4.5vw,4rem) · body 1.0625rem.

## Spacing & layout
- Section padding clamp(5rem,10vh,9rem). Asymmetric 12-col grid, big bleeds.
- Radius: 4–8px (sharp, editorial). Minimal shadow; rely on contrast + scale.

## Components
Sticky slim nav, horizontal product rail, WebGL hover image-swap on cards,
full-bleed lookbook slideshow, masonry review/UGC grid, sticky add-to-cart bar,
newsletter field. Buttons: square-ish, lime fill or ghost; magnetic.

## Motion signature
Tactile, medium-fast (.3–.7s, power3.out) with cinematic hero. Hero product zoom-
in (S5); signature = horizontal rail (S1) with displacement hover (V1); inner-image
parallax in every frame. Custom cursor relabels View/Drag.

## Imagery
High-contrast product + on-body editorial shots; consistent set/lighting; grain
optional. No flat-lay clipart, no stock collages.
