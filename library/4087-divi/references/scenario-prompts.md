# SCENARIO PROMPTS — Websites as Film Treatments
### 6 paste-ready, Awwwards-SOTD-grade prompts (each site = a movie, each section = a scene)

How to use: paste ONE block into Claude Code / Cursor. Drop your `design.md` +
`brief.md` in the repo if you have them (they override the palettes below). The
agent picks **Next.js or Nuxt**, builds the global motion engine, then directs each
scene with its own animation + the named transition into the next. Technique IDs
(S1, H2, …) reference the master Animation Technique Library.

Shared rules baked into every prompt:
- Smooth inertial scroll (Lenis) + GSAP/ScrollTrigger; React-first (Next/Nuxt auto).
- Parallax depth everywhere; ONE signature scrubbed centerpiece per site.
- Anti-slop: no purple→blue gradients, no light-mode-by-default unless stated, no
  emoji, no Lorem Ipsum, no centered-everything, no generic shadowed card grids.
- 60fps (transform/opacity only, DPR≤2, lazy/destroy WebGL+physics), prefers-
  reduced-motion fallback, WCAG AA, real copy.
- Before coding, output: chosen framework + why, a distilled design brief, the
  technique IDs per scene, and the file/route structure. Then build.

═══════════════════════════════════════════════════════════════
## 1) INSURANCE — "Solid Ground" (trust, calm, protective)
═══════════════════════════════════════════════════════════════
```
DIRECT a website like a calm, reassuring film about protection. Build a
production-ready Next.js or Nuxt site (you choose; TypeScript). React-first.
The mood: trustworthy, human, grounded — NOT corporate stock-photo slop.

SETTING (global engine)
Lenis smooth scroll; GSAP + ScrollTrigger. Palette: deep teal #0E3B34 base,
soft cream #F4F1EA text, one warm accent #E9A23B; generous negative space; serene
pacing. Display: a humanist serif or confident grotesk; body clean sans. Parallax
depth on every scene. Motion durations slow .9–1.4s, ease expo.out — calm, never
flashy. One idea at a time.

SCENE 1 — TITLE CARD (Hero): a single line of large type masks up line-by-line
[H2/T1] over a softly parallaxing layered illustration of "shelter" (abstract
overlapping planes drifting at different depths [S2]). A subtle grain overlay.
→ TRANSITION to Scene 2: the layered planes slide apart [H6] to reveal the promise.

SCENE 2 — THE PROMISE (Statement): one large editorial sentence; words highlight
as they enter [T4]. Quiet.
→ TRANSITION: a thin accent line draws across [G3] and pulls the eye down.

SCENE 3 — COVERAGE (Stacking cards) [S4]: pinned cards (Home, Life, Health, Auto)
scale/clip over one another as you scroll — each a calm scene with an icon line-
draw [G1] and a one-line benefit.
→ TRANSITION: last card lifts away; background eases to a lighter tone.

SCENE 4 — TRUST IN NUMBERS (Stats): count-ups [G7] (clients protected, claims
paid, years) with underline draws, on a steady parallax field.
→ TRANSITION: numbers settle; a testimonial fades up.

SCENE 5 — VOICES (Testimonials): crossfade carousel with drag [L1], real quotes,
soft portrait reveals.
→ TRANSITION: cards recede into depth; FAQ rises.

SCENE 6 — CLARITY (FAQ accordion): smooth height transitions, one open at a time,
accent tick.
→ TRANSITION: section compresses; CTA expands.

SCENE 7 — THE HANDSHAKE (CTA + Footer): kinetic masked CTA line [T1], a magnetic
"Get protected" button [C2], multi-column footer with a quiet returning motif.

SIGNATURE centerpiece: Scene 3 stacking cards. Custom cursor [C1] + magnetic
[C2]; frosted pill nav that shrinks past hero [N7]; full-screen overlay menu [N1].
ANTI-SLOP: warmth over clipart; restraint over motion-for-motion's-sake.
First: framework + why, design brief, technique IDs per scene, structure. Then build.
```

═══════════════════════════════════════════════════════════════
## 2) E-COMMERCE — "The Drop" (tactile, editorial, product-forward)
═══════════════════════════════════════════════════════════════
```
DIRECT a website like a fashion film for a premium product drop. Production-ready
Next.js or Nuxt (you choose; TypeScript). React-first.
Mood: editorial, tactile, confident — gallery, not a generic Shopify template.

SETTING: Lenis + GSAP/ScrollTrigger. Palette: off-black #0B0B0C, bone #FAF7F2,
one electric accent (your pick, not purple). Big grotesk display, tight tracking;
asymmetric editorial grid; product is the hero. Parallax inside every frame.

SCENE 1 — COLD OPEN (Hero): oversized product name splits into chars and slides
from a clipped mask [H2/T2]; the hero product image zooms into the page while the
title clips over it [S5]. Marquee of collection names beneath [H7].
→ TRANSITION: product image scales down and "hands off" as the page scrolls.

SCENE 2 — THE LOOK (Featured product): a pinned scene where the product rotates or
swaps angles tied to scroll [S3 image-sequence] with floating spec captions.
→ TRANSITION: camera "pulls back" (scale + parallax) into the catalog.

SCENE 3 — THE RAIL (Catalog): horizontal-scroll product gallery on vertical scroll
[S1], cards with inner-image parallax + hover scale; hover swaps the product image
via WebGL displacement [V1].
→ TRANSITION: the rail eases to a stop; a full-bleed lookbook slides in.

SCENE 4 — LOOKBOOK (Slideshow): full-bleed clip-path slideshow with animated
captions [L5], draggable [L1].
→ TRANSITION: last slide wipes; reviews stagger in.

SCENE 5 — PROOF (Reviews + UGC grid): masonry items pop with randomized stagger
[R5]; star ratings draw [G7].
→ TRANSITION: grid recedes; sticky add-to-cart bar rises.

SCENE 6 — CHECKOUT INVITE (CTA): magnetic "Add to cart" [C2] with success-state
micro-animation; trust badges line-draw.
SCENE 7 — FOOTER: kinetic CTA [T1], newsletter field with focus glow, socials.

SIGNATURE: Scene 3 horizontal rail with displacement hovers. Custom cursor that
relabels "View/Drag" [C1/C3]. ANTI-SLOP: real product copy, no stock collages.
First: framework + why, design brief, technique IDs per scene, structure. Then build.
```

═══════════════════════════════════════════════════════════════
## 3) REAL ESTATE — "The Walkthrough" (architectural, cinematic, spacious)
═══════════════════════════════════════════════════════════════
```
DIRECT a website like an architectural film — slow, cinematic, spatial.
Production-ready Next.js or Nuxt (you choose; TypeScript). React-first.
Mood: light, airy, premium; let the spaces breathe. NOT a listings-portal template.

SETTING: Lenis + GSAP/ScrollTrigger. Palette: warm white #F6F4F0, charcoal
#1A1A1A text, stone accent #B9A88F. Large refined serif display; immense negative
space; full-bleed imagery; gentle parallax. Slow cinematic pacing.

SCENE 1 — ESTABLISHING SHOT (Hero): a full-bleed property image reveals via an
expanding clip-path while the title and nav fade in [H3]; subtle Ken-Burns
parallax drift.
→ TRANSITION: image zooms in further as text clips over [S5], pulling us inside.

SCENE 2 — THE FLYTHROUGH (Signature): pinned canvas plays an image-frame sequence
of a walkthrough mapped to scroll [S3] — rooms reveal as you descend.
→ TRANSITION: sequence ends on a wide; the layout opens to listings.

SCENE 3 — THE COLLECTION (Featured homes): stacking cards [S4] OR a horizontal
rail [S1]; each property card has inner-image parallax, price count-up [G7], and a
"View" cursor follower [C1].
→ TRANSITION: a card expands (FLIP) [R4] into a detail scene.

SCENE 4 — THE DETAIL (Property detail / shared element): expanded gallery with
clip-path transitions [L5]; floor-plan SVG draws on scroll [G3]; amenities stagger.
→ TRANSITION: detail recedes; a map scene rises.

SCENE 5 — LOCATION (Map / neighborhood): parallax layered map with pins that
stagger in [R1]; soft data on the area.
→ TRANSITION: map dims; an agent/contact scene fades up.

SCENE 6 — THE INVITATION (Contact): elegant form with focus glow + validation;
magnetic "Book a viewing" [C2].
SCENE 7 — FOOTER: returning establishing motif, kinetic CTA [T1].

SIGNATURE: Scene 2 scroll-driven flythrough. ANTI-SLOP: cinematic restraint, real
neighborhood copy, no clutter. First: framework + why, brief, technique IDs, structure. Then build.
```

═══════════════════════════════════════════════════════════════
## 4) CRYPTO — "The Network" (futuristic, technical, kinetic)
═══════════════════════════════════════════════════════════════
```
DIRECT a website like a sleek sci-fi product film — futuristic but credible.
Production-ready Next.js or Nuxt (you choose; TypeScript). React-first.
Mood: dark, technical, confident. EXPLICITLY avoid purple→blue gradient slop and
generic "web3" clichés; aim for restrained, premium futurism.

SETTING: Lenis + GSAP/ScrollTrigger. Palette: near-black #07080A, off-white
#EDEFF2, ONE precise accent (e.g. acid lime #C6F432 or molten orange — your pick,
NOT purple). Mono + grotesk pairing. Parallax depth + subtle WebGL.

SCENE 1 — BOOT SEQUENCE (Hero): a full-viewport flowing mesh/liquid shader
gradient behind a headline that resolves from glyphs [H1 + T3]; thin data ticker
reacts to scroll velocity [S7].
→ TRANSITION: the shader calms; a 3D token descends.

SCENE 2 — THE ASSET (Signature 3D): a centered noise-displaced 3D coin/token (or
network of instanced nodes) rotates and reacts to the cursor [D8/D5], text overlaid;
camera nudges with scroll [D2].
→ TRANSITION: token recedes into a constellation of nodes.

SCENE 3 — HOW IT WORKS (Pinned storyscroll): pinned section advances through 3
states tied to scroll [S-pin]; each step’s line art draws [G3] beside resolving
copy [T4].
→ TRANSITION: steps collapse into a live stats band.

SCENE 4 — BY THE NUMBERS (Stats/data): count-ups [G7] (TVL, volume, users) with
underline draws over a faint particle field [B1]; mono numerals.
→ TRANSITION: particles disperse; security scene rises.

SCENE 5 — TRUST / SECURITY (Features grid): reveal items with clip/scale stagger
[R1]; audit badges line-draw; subtle glass-refraction panels [F4] (used sparingly).
→ TRANSITION: grid recedes; ecosystem marquee.

SCENE 6 — ECOSYSTEM (Logo marquee): seamless ticker whose speed/skew reacts to
scroll velocity [T6/S7].
SCENE 7 — CTA + FOOTER: magnetic "Launch app" [C2] with accent glow; mono footer.

SIGNATURE: Scene 2 cursor-reactive 3D token. Custom cursor [C1]; particles that
repel from cursor in hero only [C7]. Use AT MOST one heavy WebGL hero + the token —
lazy-load both. ANTI-SLOP: credible, restrained, no purple gradients, no buzzword
soup. First: framework + why, brief, technique IDs per scene, structure. Then build.
```

═══════════════════════════════════════════════════════════════
## 5) GAMING — "The Trailer" (immersive, high-energy, kinetic)
═══════════════════════════════════════════════════════════════
```
DIRECT a website like a AAA game-reveal trailer — immersive, kinetic, loud (but
controlled). Production-ready Next.js or Nuxt (you choose; TypeScript). React-first.
Mood: cinematic, energetic, world-building. Premium, not gamer-cliché slop.

SETTING: Lenis + GSAP/ScrollTrigger. Palette: deep void #060608, bright UI white
#F2F4F8, ONE searing accent + a secondary (your pick). Bold display, kinetic type.
Heavy parallax depth; a WebGL hero; sound-ready (muted toggle). Faster pacing
(.3–.7s) with cinematic moments (1.2s).

SCENE 1 — COLD OPEN (Hero): full-viewport WebGL displacement/grain over a hero
key-art/video [H5], title chars slam in with spring [T2/T8]; two halves slide apart
on load to reveal it [H6].
→ TRANSITION: camera punches in (scale + parallax) toward the world.

SCENE 2 — THE WORLD (Signature flythrough): pinned image-frame sequence or 3D
camera-on-path tied to scroll [S3/D2] flying through environments; biome captions
clip in.
→ TRANSITION: world fades to black; characters step forward.

SCENE 3 — THE ROSTER (Characters): horizontal rail [S1] of character cards; hover
triggers RGB-split/pixelate [V7] and a name scramble [V8]; 3D tilt [V5].
→ TRANSITION: selected character zooms (FLIP) [R4] into a feature spotlight.

SCENE 4 — FEATURES (Pinned storyscroll): pinned panels advance through gameplay
pillars [S-pin] with kinetic headings [T2] and line-draw HUD elements [G3].
→ TRANSITION: HUD powers down; stats/leaderboard rises.

SCENE 5 — STATS / EDITIONS (Pricing tiers): edition cards (Standard/Deluxe/
Ultimate), recommended one elevated; count-ups [G7]; magnetic CTAs [C2].
→ TRANSITION: cards recede; community marquee.

SCENE 6 — COMMUNITY (Marquee + social): oversized marquee reacting to scroll
velocity [T6]; embed/Discord CTA.
SCENE 7 — PRE-ORDER (CTA + Footer): full-viewport magnetic "Pre-order" [C2] with
accent glow; epic footer, returning key-art motif.

SIGNATURE: Scene 2 world flythrough. Optional physics easter-egg [Y3] in one
spot. Lazy-load/destroy WebGL per scene. ANTI-SLOP: art-directed, controlled
chaos, real world-building copy. First: framework + why, brief, technique IDs per
scene, structure. Then build.
```

═══════════════════════════════════════════════════════════════
## 6) GENERAL TEMPLATE — "Your Film" (modify freely)
═══════════════════════════════════════════════════════════════
```
DIRECT a website like a film. Production-ready Next.js or Nuxt (you choose based on
complexity + the design system; TypeScript). React-first. Read design.md + brief.md
if present (they override everything below). Goal: Awwwards-SOTD-grade, anti-slop.

SETTING (global engine)
Lenis smooth scroll + GSAP/ScrollTrigger; parallax depth on every scene; one shared
motion module (durations: xfast .2 / fast .4 / base .6 / slow .9 / cinematic 1.2;
ease power3.out / expo.out / expo.inOut; stagger .06–.10; transform+opacity only;
DPR≤2; lazy WebGL/physics; prefers-reduced-motion fallback).
PALETTE / TYPE: [from design.md, or pick ONE preset — Editorial dark / Quiet luxury
/ Bold single-color]. One accent, no purple→blue gradients, no default Inter-only.

Treat each section as a SCENE: give it (a) a role, (b) ONE animation style from the
library, (c) a named TRANSITION into the next scene. Keep ONE idea on screen at a
time and ONE signature scrubbed centerpiece for the whole film.

SCENE 1 — TITLE CARD (Hero): [choose H1–H7] + masked headline [H2/T1].
   → TRANSITION: [hand-off scale / two-halves split / clip wipe].
SCENE 2 — STATEMENT: [T4 word-highlight on scroll].  → [line-draw pull-down G3].
SCENE 3 — SIGNATURE CENTERPIECE: [pick ONE: S1 horizontal pin / S3 image-sequence /
   S4 stacking cards / S5 zoom / D2 scroll-camera].  → [recede into next].
SCENE 4 — SHOWCASE (gallery/products/work): [S1 rail or R5 masonry] + hover [V1/V5].
   → [FLIP expand R4 / wipe].
SCENE 5 — PROOF (stats/testimonials): [G7 count-ups] + [L1 crossfade carousel].
   → [fade to next].
SCENE 6 — DETAIL/FAQ: [accordion / pinned storyscroll].  → [compress to CTA].
SCENE 7 — CTA + FOOTER: kinetic masked CTA [T1], magnetic button [C2], returning
   opening motif.

ALWAYS-ON: custom cursor [C1] + magnetic [C2]; frosted pill nav that shrinks past
hero [N7]; full-screen overlay menu [N1]; site-wide scroll reveals [S6]; (multi-
page) native route transitions [P-style via Next template/Nuxt page transitions].
INTENSITY: [subtle | balanced | maximal] (default balanced — at most one heavy
WebGL + one physics moment).
ANTI-SLOP: real copy, asymmetric layouts, restraint > clutter, art-directed.
FIRST output: framework + one-line why, distilled design brief, technique IDs per
scene, file/route structure + shared motion module. THEN build everything.
```

---

### Tip: tune any film with one line
- Calmer: "slower 1.0–1.4s, heavier masking, fewer scenes animated."
- Hotter: "faster .3–.5s, springier hovers, add one WebGL accent."
- Swap the signature: change Scene 3 to any S-/D- technique ID.
