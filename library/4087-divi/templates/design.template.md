# design.md — [PROJECT NAME]
<!-- The VISUAL system. The agent implements this verbatim as CSS variables / Tailwind theme. -->

## Brand feel
[ 2–3 sentences: personality, energy, references ]

## Aesthetic preset (pick ONE, or "Custom")
<!-- A) Editorial dark cinematic  B) Quiet luxury minimal  C) Bold single-color  D) Custom -->
[ ___ ]

## Color tokens
```
--bg:            #______   /* primary surface */
--bg-elevated:   #______   /* raised panels/cards */
--text:          #______   /* primary text */
--text-muted:    #______   /* secondary text */
--accent:        #______   /* CTAs / highlights (ONE accent, no purple→blue gradients) */
--accent-soft:   #______   /* subtle fills (optional) */
--line:          rgba(__,__,__,0.12)
--success:       #______   /* optional */
--danger:        #______   /* optional */
```
Mode: [ dark | light ]   <!-- default dark unless preset B/light; near-zero pure black for dark -->

## Typography
- Display: "[ ___ ]"   <!-- Clash Display / Space Grotesk / Fraunces / Canela -->
- Body: "[ ___ ]"      <!-- Inter -->
- Mono / labels: "[ ___ ]"   <!-- optional -->
- Scale (fluid clamp): h1 clamp(__,__,__) · h2 clamp(__,__,__) · body __rem/1.6
- Headings tracking: [ -0.02em ] · weights: display [ 600–700 ] body [ 400–500 ]

## Spacing & layout
- Section padding: clamp(6rem, 12vh, 10rem)
- Container max: [ 1280 ]px · gutter: [ 24 ]px
- Grid: 12-col ASYMMETRIC editorial (never centered-everything)
- Radius: [ __ ]px panels · [ 999 ]px pills
- Texture: [ subtle film grain? yes/no ]

## Components
[ nav, buttons, cards, forms — note specific treatments ]

## Motion signature
- Pace: [ subtle | balanced | maximal ] · default easing: [ power3.out / expo.out ]
- Signature interaction: [ e.g. S1 horizontal rail / S3 image-sequence / D2 scroll camera ]
- prefers-reduced-motion: fades only, no scrub/parallax/WebGL motion

## Imagery / art direction
[ photography/illustration/3D style; what to AVOID ]

## Hard no's (anti-slop)
- No purple→blue gradients · no default Inter-only type · no emoji · no generic shadowed
  card grids · no centered-everything · no Lorem Ipsum.
- Project-specific avoid: [ ___ ]
