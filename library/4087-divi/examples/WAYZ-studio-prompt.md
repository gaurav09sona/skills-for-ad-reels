# WAYZ — Creative Studio Website Prompt
### Branding × Web Dev × Design × Motion studio. Built from Animation Library v3 (agency archetype).

Paste into Claude Code / Cursor. Technique IDs (NX6, F2, S1…) reference
`animation-library-deploy-ready.md`. React-first; agent picks Next.js or Nuxt.

```
ROLE
You are an award-winning creative developer who has shipped multiple Awwwards
Site of the Day projects. Build a complete, production-ready website for WAYZ — a
creative studio doing Branding, Web Design & Development, and Motion Design. It
must feel art-directed and gallery-grade — a studio's site is its loudest portfolio
piece. Anti-slop, SOTD-eligible.

FRAMEWORK (you decide, state why in one line)
Default Next.js (App Router, TypeScript) for the richest motion/3D ecosystem;
choose Nuxt only if asked. TypeScript, file-based routing, SSR-safe (guard
window; register GSAP plugins client-side), self-hosted fonts, image optimization,
lazy-load + destroy WebGL per viewport.

STACK
Lenis smooth scroll (lerp .1) synced with GSAP ScrollTrigger (+ free plugins:
SplitText, Flip, Draggable, Inertia, Observer, DrawSVG, ScrambleText). Framer
Motion for component UI. Three.js (or R3F) ONLY for the gallery displacement +
hero shimmer. Tailwind + CSS variables for tokens.

ART DIRECTION  (editorial dark cinematic)
- Palette: --bg #0B0B0C, --surface #141416, --text #F4F1EA (warm off-white),
  --muted #8A8A85, --accent #FF4D2E (electric vermilion). Almost no pure black UI.
- Type: display "Clash Display" 600–700 (tight tracking -0.03em, HUGE), body
  "Inter", labels mono ("Space Mono"). Fluid clamp(); hero clamp(3rem,9vw,9rem).
- Layout: 12-col ASYMMETRIC editorial grid, big bleeds, generous negative space,
  section padding clamp(6rem,12vh,10rem). Subtle film grain overlay.
- One accent, used deliberately. No purple→blue gradients, no light mode.

GLOBAL MOTION CONFIG (one shared module/hook)
Easing: power3.out (reveals), expo.out (emphasis), expo.inOut (transitions),
spring 150/15 (magnetic). Durations: micro .2, ui .4, reveal .6–.9, cinematic
1.0–1.4. Stagger .06–.10. Animate ONLY transform + opacity. DPR≤2.
prefers-reduced-motion → final states, no scrub/parallax/WebGL motion.

═══ SCENES (each = role + animation IDs + transition out) ═══

PRELOADER — NX6 multilingual word preloader: cycle "WAYZ / Hello / Bonjour /
مرحبا / こんにちは" synced to real asset load (~max 2.2s, skip on repeat via
sessionStorage); last word masks UP into the hero headline as one continuous
GSAP timeline (→ hero). aria-live polite, focus trapped.

SCENE 1 — HERO: oversized statement headline (H2 masked line + T2 char cascade),
e.g. "We design the way brands move." A subtle WebGL grain/shimmer plane behind
(H5, lightweight). Thin client/awards marquee at the bottom (T6). Custom cursor
boots here (C1) + grow/label on interactive (C3).
→ TRANSITION X4: background eases from #0B0B0C toward a warmer tone into the intro.

SCENE 2 — STATEMENT / POSITIONING: one large editorial paragraph, words highlight
on scroll (T4): what WAYZ does (branding, web, motion) in confident studio voice.
→ TRANSITION G3: a thin accent line draws across and pulls down.

SCENE 3 — SELECTED WORK (the signature): ★ F2 WebGL image gallery with
scroll-velocity distortion + grain, arranged as a horizontal-scroll rail (S1)
driven by vertical scroll; each project card has inner-image parallax, V1
displacement image-swap on hover, and a "View" cursor follower (C3). Project
titles scramble-resolve on hover (V8).
→ TRANSITION X1 curtain: the next section slides up over the rail (clip-path), rail
scales .95 + dims.

SCENE 4 — CAPABILITIES (3 disciplines): a pinned storyscroll (S9 / pinned scrub)
stepping through BRANDING → WEB DESIGN & DEV → MOTION; each step reveals a
heading line-by-line (T1), a short blurb, and a looping demo (NX2 ambient
illustration / motion loop or a muted reel). Numbered 01–03 with a pinned chapter
counter (S12).
→ TRANSITION X11 gradient bleed into the process section.

SCENE 5 — PROCESS: a horizontal pinned panel row (S1) — Discover / Define /
Design / Develop / Deliver — each panel clip-reveals; a side progress bar fills
(S11).
→ TRANSITION X9 pinned crossfade into stats.

SCENE 6 — STUDIO BY THE NUMBERS: KPI count-ups (Z3) — projects shipped, awards,
years, clients — with underline draws (G7); faint particle field behind (B1).
→ TRANSITION X4 color crossfade into voices.

SCENE 7 — VOICES / CLIENTS: testimonial crossfade carousel with drag (L1/L5);
client logo wall as a two-direction marquee (RX6).
→ TRANSITION slab swipe X8 into contact.

SCENE 8 — CONTACT / CTA (footer): giant kinetic masked CTA "Let's find the way"
(T1), a magnetic email link (C2) + underline draw (V4), socials, a small WAYZ
mark that returns the opening motif, and a live local-time clock. Contact form
with focus glow + validation (U3/K4/K5).

MULTI-PAGE (if building Work detail + About + Contact routes):
Native route transitions (Next template.tsx + AnimatePresence, or Nuxt page
transitions) — P3 thumbnail-FLIP from a work card into the project hero; persistent
nav/logo. Full-screen overlay menu N1 (links stagger from masks) + N7 header shrink
past hero + N5 burger→X morph.

ANTI-SLOP (hard): no purple→blue gradients, no light mode, no default Inter-only
type, no emoji, no generic shadowed card grids, no centered-everything, no Lorem
Ipsum — write real studio copy. Scroll drives motion; reveal one idea at a time.
ONE heavy WebGL piece (the gallery) — lazy-loaded. Restraint > clutter.

DELIVERY: runnable project + run command; one shared motion module; complete
working code, no placeholders; fully responsive; 60fps (transform/opacity, DPR≤2);
reduced-motion pass.

FIRST output: (a) framework + one-line why, (b) a 6–8 line design brief
(palette hex, type pairing, spacing rhythm, motion signature, layout personality,
the ONE signature interaction = Scene 3 distortion gallery), (c) technique IDs per
scene, (d) file/route structure + motion module. THEN build everything.
```

---
## Quick swaps
- Calmer/luxury: drop F2 → use plain S1 rail + V1; slow durations to 1.0–1.4.
- More maximal: add NX4 particle hero behind Scene 1; add C4 cursor image-trail.
- Lighter build (no Three.js): replace Scene 3 F2 with S1 + V1 (CSS) + RX10 hover-play tiles.
