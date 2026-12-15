# design.md — ECLIPSE (Gaming / AAA reveal)

## Brand feel
Immersive, kinetic, cinematic — a AAA game-reveal trailer. High energy but
art-directed (controlled chaos), premium, world-building. Not gamer-cliché slop.

## Color tokens
```
--bg:           #060608   /* deep void */
--bg-elevated:  #0E0F13
--text:         #F2F4F8   /* UI white */
--accent:       #FF3B30   /* searing signal red */
--accent-2:     #36E0C8   /* cold teal secondary */
--text-muted:   #7A8089
--line:         rgba(242,244,248,0.12)
```
Void base; one searing accent + a cold secondary for contrast. HUD-like accents.

## Typography
- Display: "Monument Extended" / "Clash Display" 700 (huge, kinetic).
- Body: "Inter" 400–500.
- HUD/labels: "Chakra Petch" or mono, uppercase, tracked.
- Scale: h1 clamp(3rem,10vw,10rem) · h2 clamp(2rem,5vw,4.5rem) · body 1.0625rem.

## Spacing & layout
- Cinematic full-bleed scenes; section padding clamp(5rem,11vh,10rem). Strong
  diagonal/asymmetric compositions; depth layers.
- Radius: 2–6px, angular HUD shapes; glow accents over shadows.

## Components
WebGL hero (key-art/video + displacement), character rail with RGB-split/scramble
hover, pinned feature storyscroll, edition pricing tiers, community marquee, sound
toggle. Buttons: angular, accent fill + glow, magnetic.

## Motion signature
Fast, punchy (.3–.7s) with cinematic beats (1.2s) + spring slams. Hero displacement
(H5) + two-halves reveal (H6) + char slam (T2/T8). Signature = world flythrough
(S3 / D2 scroll camera). Heavy parallax depth. Lazy-load/destroy WebGL per scene.
Reduced-motion: static key-art, fades only. Sound muted by default with toggle.

## Imagery
Cinematic key art, character renders, environment stills/video. Grain + chromatic
touches. No generic gamer stock, no clutter.
