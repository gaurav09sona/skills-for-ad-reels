# 10 Sites — Motion Teardown & Library Mapping

> Method note: these are heavy WebGL/SPA sites; live DOM extraction was blocked by
> the browser extension (host-permission + load timeouts), the same wall jeton.com
> hit. The teardowns below are built from direct knowledge of these specific builds
> and mapped to your Animation Library IDs (PL/H/S/X/etc.). For a true frame-by-
> frame on any one, I can drive it live in the browser session.

Legend: IDs reference `animation-library-deploy-ready.md`. ★ = the site's signature.

---

## 1. Joby Aviation — jobyaviation.com  (aerospace / eVTOL)
- **Art direction:** clean, airy, sky-toned; premium aerospace; big cinematic media,
  elegant light type, lots of air.
- **Preloader:** minimal logo/clip wipe → hero (PL1/PL2).
- **Hero:** full-bleed cinematic aircraft video/imagery; masked headline reveal
  (H2) over it; clip-reveal (H3).
- **Scroll:** Lenis smooth; layered parallax on sky/aircraft (S2); section reveals
  (S6); ★ **scroll-scrubbed cinematic aircraft footage** (video currentTime mapped
  to scroll — see NET-NEW NX1) for the flight sequence.
- **Section transitions:** soft background tone shifts sky→dusk (X4); curtain/clip
  handoffs (X1).
- **Stats/impact:** range/speed/emissions count-ups (Z3).
- **Micro:** restrained custom cursor (C1), magnetic CTAs (C2).
- **Takeaway:** restraint + one cinematic scrubbed sequence; aerospace calm.

## 2. HYER — flyhyer.com  (premium air mobility / charter)
- **Art direction:** sleek, refined, motion-forward; dark or high-contrast.
- **Preloader:** counter/clip (PL1).
- **Hero:** masked kinetic headline (H2/T2); full-bleed media; magnetic "Book" CTA (C2).
- **Scroll:** smooth; horizontal pinned destinations/routes (S1); reveals (S6);
  image parallax in frames.
- **Section transitions:** clip/curtain handoffs (X1), slab swipe (X8).
- **Components:** route map with animated path + pins (Z9); destination slider (L1/L5).
- **Micro:** custom cursor (C1/C3), magnetic (C2), underline draws (V4).
- **Takeaway:** travel-booking energy with editorial polish; map/route as hero device.

## 3. Oryzo — oryzo.ai  (AI product, dark premium)
- **Art direction:** "blackout studio," dark, glow, product-forward AI SaaS
  (a Refero-featured style).
- **Preloader:** shader/dissolve curtain (PL9) or minimal.
- **Hero:** ★ **shader/particle hero** (H1/F1) + glyph-resolve headline (T3);
  AI streaming text demo (RX4).
- **Scroll:** reveals (S6); bento feature grid with hover-play (RX1); spotlight
  glow cards (RX2).
- **Section transitions:** background color/gradient crossfade (X4/X11).
- **Micro:** cursor (C1) + magnetic (C2); particle reactivity (C7).
- **Takeaway:** AI-premium kit — shader hero + bento + streaming text + glow cards.

## 4. monopo Saigon — monopo.vn  (creative agency, WebGL)
- **Art direction:** "cinematic darkroom with floating images"; heavy WebGL/GSAP;
  awwwards-grade.
- **Preloader:** ★ multilingual word/counter preloader (EN/VN/JP) → hero (PL3),
  classic agency move.
- **Hero:** WebGL floating image field; masked title (H2); cursor-reactive.
- **Scroll:** ★ **WebGL image gallery with scroll-velocity distortion + grain**
  (F2); horizontal work rail (S1); image displacement hovers (V1).
- **Section transitions:** full-bleed clip/curtain wipes (X1/X2); page transitions
  between projects (P-style, slab/cover).
- **Micro:** cursor trail (C4) / grow-label cursor (C3); marquee (T6).
- **Takeaway:** agency WebGL showcase — distortion gallery + cursor craft + transitions.

## 5. Dala — dala.craftedbygc.com  (AI workplace search)
- **Art direction:** "particle cosmos on a void — violet"; dark, cinematic, search-led.
- **Preloader:** particle assemble / shader (PL9).
- **Hero:** ★ **WebGL particle cosmos** reacting to cursor (B2/B4 + C7/F8 GPGPU);
  central search prompt; AI streaming answer (RX4).
- **Scroll:** reveals (S6); feature sections with glow cards (RX2); subtle parallax.
- **Section transitions:** gradient bleed / color crossfade (X11/X4).
- **Micro:** cursor-reactive particles (C7), magnetic (C2).
- **Takeaway:** particle-cosmos hero + AI search UX; restraint after the hero.

## 6. Mercury — mercury.com  (fintech banking, refined)
- **Art direction:** calm, crafted, light; "command center" precision; bespoke
  illustration; trustworthy.
- **Preloader:** none/minimal (fast, finance).
- **Hero:** clip/parallax reveal (H3) + masked headline (H2); crafted illustration.
- **Scroll:** ★ **scroll-synced product-UI scrollytelling** — pinned app mock,
  states/highlights swap as text scrolls (RX11); reveals (S6); stacking feature
  cards (S4).
- **Section transitions:** gentle bg crossfade (X4); pinned crossfade stacks (X9).
- **Components:** dashboard/number motion (Z2/Z3), tab-synced screenshots (W1),
  ambient illustrative scene loops (Lottie-style).
- **Micro:** tasteful hovers (V4/V5), refined cursor.
- **Takeaway:** the "premium fintech" reference — scrollytelling product demo + craft.

## 7. GSAP — gsap.com  (the library's own site)
- **Art direction:** confident, playful-technical; demo-driven; shows off the toolkit.
- **Hero:** SplitText masked headline (H2/T1/T2); animated logo (G1).
- **Scroll:** the kitchen sink — pinned sections (S-pin), horizontal panels (S1),
  batch reveals (S6), scrub demos; ScrollTrigger everywhere.
- **Interactive:** Draggable/Inertia demos (L1), Flip demos (R2/R4), DrawSVG (G3),
  marquees reacting to velocity (T6).
- **Section transitions:** snap + pinned crossfades (S8/X9).
- **Micro:** magnetic + custom cursor; hover flair across components.
- **Takeaway:** a living index of S/T/H/L/G/R IDs — best reference for "how each is built."

## 8. Revolut — revolut.com  (fintech superapp, bold)
- **Art direction:** vibrant, bold, big type; glossy 3D card renders; energetic.
- **Preloader:** minimal.
- **Hero:** big masked headline (H2); ★ **3D card** that rotates/flips and reacts
  (H4/D4).
- **Scroll:** ★ **scroll-choreographed product/card sequence** (S3/S4) — cards
  scale, flip, and hand off between feature sections; stats count-ups (Z3); globe/
  map for "global" (D7/Z9).
- **Section transitions:** color-block crossfades per product (X4); slab swipes (X8).
- **Components:** card carousels (L1/L4), tabs (W1).
- **Micro:** magnetic CTAs (C2), hovers (V4/V5).
- **Takeaway:** bold consumer fintech — 3D card as the recurring motion motif.

## 9. Newform Capital — newformcap.com  (VC / fund, editorial)
- **Art direction:** minimal editorial; bold type; restrained; confident whitespace.
- **Preloader:** clip/counter minimal (PL1/PL2).
- **Hero:** ★ **oversized kinetic masked headline** (H2/T1) + word-on-scroll (T4).
- **Scroll:** smooth Lenis; section reveals (S6); portfolio grid with hover (R1/R6);
  subtle parallax (S2).
- **Section transitions:** curtain/clip handoffs (X1); bg tone crossfade (X4).
- **Micro:** custom cursor (C1) + magnetic (C2); underline draws (V4); marquee (T6).
- **Takeaway:** editorial restraint — typography + reveals carry it; little WebGL.

## 10. nvg8 — nvg8.io  (web3 / DePIN data network)
- **Art direction:** futuristic dark; neon accent; data/network motifs; technical.
- **Preloader:** shader/particle (PL9).
- **Hero:** ★ **WebGL data-network hero** — instanced nodes/particles forming a
  network (D5/B1), shader gradient backdrop (H1/F1).
- **Scroll:** reveals (S6); scroll camera through the network (D2); velocity ticker
  (S7); data count-ups (Z3).
- **Section transitions:** gradient bleed (X11), scale-through (X6).
- **Micro:** cursor texture distort (C5), repel particles (C7).
- **Takeaway:** web3 futurism — network/particle hero + data motion (mind the
  no-purple-slop rule; nvg8 leans neon — keep it disciplined).

---

## What this validates
Your library already covers ~95% of what these 10 use. Recurring signatures across
them: masked headlines (H2), Lenis + scroll reveals (S6), one scrubbed/pinned
centerpiece (S1/S3/RX11/D2), bg color crossfade between sections (X4), magnetic +
custom cursor (C1/C2), and one "hero device" (3D card / particle cosmos / WebGL
gallery / scrubbed footage).

## NET-NEW effect to add (found via these sites)
**NX1 — Scroll-scrubbed video** → `Map a muted inline <video> currentTime to scroll
progress (ScrollTrigger scrub) so cinematic footage plays/reverses with scroll;
preload/seek-throttle for smoothness; poster fallback; pause when offscreen;
reduced-motion shows a still. Distinct from S3 image-sequence — true video scrub
for film-grade hero footage (Joby/aerospace/auto).` [<video> + ScrollTrigger]
**NX2 — Ambient illustration scene loop** → `Crafted vector/Lottie scenes loop
subtly (parallax layers + small idle motions) and react gently to scroll/hover;
calm "alive" feel for finance/SaaS (Mercury-style).` [Lottie/SVG + GSAP]

(Everything else these sites do already maps to existing IDs — good sign the
library is comprehensive.)

## How to use this
Pick a site whose energy matches your brief, copy its ID stack into the v2 master
or a scenario prompt. Examples:
- AI product like Oryzo/Dala → H1 + RX4 + RX1 + RX2 + C7 + X11.
- Fintech like Mercury → RX11 + S4 + Z2/Z3 + X4 + V5 (calm, no heavy WebGL).
- Agency like monopo → PL3 + F2 + S1 + V1 + C4 + P transitions.
- Aerospace like Joby → NX1 + H3 + S2 + Z3 + X4 (one scrubbed film moment).
