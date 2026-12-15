# design.md — Meridian Residences (Real Estate)

## Brand feel
Architectural, cinematic, spacious. Light and airy; spaces breathe. Quiet luxury,
slow and intentional. Not a listings-portal template.

## Color tokens
```
--bg:           #F6F4F0   /* warm white */
--bg-elevated:  #FFFFFF
--text:         #1A1A1A   /* charcoal */
--text-muted:   #6E6A63
--accent:       #B9A88F   /* stone / taupe */
--accent-deep:  #8A7A63
--line:         rgba(26,26,26,0.12)
```
Light theme (intentional). One stone accent. High legibility, lots of air.

## Typography
- Display: "Canela" or "Fraunces" (refined serif, 400–500).
- Body: "Inter" 400.
- Labels: "Inter" 500 uppercase, letter-spacing .12em.
- Scale: h1 clamp(2.6rem,7vw,6.5rem) · h2 clamp(1.8rem,4vw,3.2rem) · body 1.0625rem/1.75.

## Spacing & layout
- Very generous: section padding clamp(7rem,14vh,12rem). Wide gutters, full-bleed
  imagery alternating with calm text columns. Asymmetric editorial grid.
- Radius: 2–6px (architectural). No heavy shadows; thin lines.

## Components
Minimal nav, scroll-driven walkthrough (image sequence), property cards (price
count-up), FLIP-expand to detail, clip-path gallery, parallax map with pins,
elegant contact form. Buttons: thin outline, stone fill on hover, magnetic.

## Motion signature
Slow cinematic (1.0–1.6s, expo.out). Establishing clip-path hero (H3) → zoom
(S5). Signature = scroll-driven walkthrough image sequence (S3). FLIP into detail
(R4). Gentle Ken-Burns parallax. Reduced-motion: fades only.

## Imagery
Full-bleed architectural photography (interiors, light, materials). Floor-plan SVGs.
No clutter, no agent-stock headshots in clipart style.
