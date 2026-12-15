# design.md — Héraclès (Insurance)

## Brand feel
Trustworthy, human, grounded. Calm confidence — "solid ground." Warmth over
corporate sterility. Generous space, slow assured motion. Never stock-photo slop.

## Color tokens
```
--bg:            #0E3B34   /* deep protective teal (primary surface) */
--bg-elevated:   #134A41   /* raised panels */
--text:          #F4F1EA   /* warm cream */
--text-muted:    #A9B8B2   /* soft sage-grey */
--accent:        #E9A23B   /* warm amber (CTAs, highlights) */
--accent-soft:   #F2C98A   /* pastel amber for subtle fills */
--line:          rgba(244,241,234,0.14)
--success:       #5FB58A
--danger:        #D9694B
```
Dark teal base; almost no pure black. Amber used sparingly for action only.

## Typography
- Display: "Fraunces" (humanist serif, 500–600) — trust + character.
- Body: "Inter" (400–500).
- Mono (figures): "IBM Plex Mono".
- Scale (fluid clamp): h1 clamp(2.8rem,7vw,6rem) · h2 clamp(2rem,4vw,3.4rem) ·
  body 1.0625rem/1.7. Headings tracking -0.02em.

## Spacing & layout
- Section padding: clamp(6rem,12vh,10rem). Container max 1280px, gutter 24px.
- 12-col asymmetric editorial grid; never centered-everything.
- Radius: 16px panels, 999px pills. Soft 1px lines instead of heavy shadows.

## Components
Frosted pill nav (shrinks past hero), stacking coverage cards, FAQ accordion,
testimonial crossfade carousel, stat count-ups with underline draw, multi-column
footer. Buttons: pill, amber fill or ghost with amber underline draw on hover.

## Motion signature
Calm, slow (0.9–1.4s, expo.out). Layered parallax planes ("shelter"). One idea at
a time. Signature = stacking coverage cards (S4). Custom cursor + magnetic CTAs.
prefers-reduced-motion: fades only.

## Imagery
Abstract overlapping planes / soft photography of real people and homes. Subtle
grain. No clipart, no generic handshake stock.
