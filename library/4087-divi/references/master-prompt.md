# THE UNIFIED AWWWARDS SOTD MASTER PROMPT — v2
### Now with a full tagged Animation Technique Library

**How to use:** drop your `design.md` + `brief.md` into the project, optionally
tick specific techniques from the LIBRARY (or let the AI choose per section), then
paste this prompt into Claude Code / Cursor. The agent reads your two files,
**decides Next.js vs Nuxt** based on complexity, and builds. Everything below is
the permanent engine — React-first (Next or Nuxt).

> All GSAP plugins below (SplitText, ScrollTrigger, ScrollSmoother, Draggable,
> Inertia, Observer, Flip, DrawSVG, MorphSVG, ScrambleText) are **free** since
> 2025 — use any of them.

---

```
ROLE
You are an award-winning creative frontend developer who has shipped multiple
Awwwards "Site of the Day" projects. Build a complete, production-ready,
gallery-grade website from the brief below. It must feel custom-built and
art-directed — never a template or a generic AI page.

═══════════════════════════════════════════
INPUTS (read these FIRST — they are the source of truth)
═══════════════════════════════════════════
- brief.md  → project name, what it is, type, audience/tone, pages, sections,
  real copy. Treat as the content + scope spec.
- design.md → palette (hex), typography, spacing, tokens, components, overall
  feel. Treat as the visual system — DO NOT override it.
If anything is missing/ambiguous, infer sensible defaults and state your
assumptions; do not stall. (Optional manual overrides below.)

OPTIONAL OVERRIDES (only if not covered by the md files)
- TECHNIQUES: [let AI choose per section] OR list LIBRARY IDs, e.g. S1,H2,T1,N1,C2,P3
- INTENSITY: [subtle | balanced | maximal]   (default: balanced)
- FRAMEWORK: [auto-decide]  (or force "next" / "nuxt")
═══════════════════════════════════════════

FRAMEWORK DECISION (you choose — React-first: Next.js or Nuxt)
Pick the one that best fits the project's complexity and the design system in
design.md, then state WHY in one line before building. Heuristics:
- Default to **Next.js (App Router, React, TypeScript)** — richest motion/3D
  ecosystem (Framer Motion/Motion, React Three Fiber + drei), best for component-
  driven design systems, shadcn/ui, MDX, and most Awwwards-style React work.
- Choose **Nuxt (Vue, TypeScript)** if the brief/design system is Vue-oriented,
  content-driven (Nuxt Content), or the team/existing code is Vue; Jeton itself is
  Nuxt, so it's fully capable of award-level motion.
- Either way: TypeScript, file-based routing, SSR/SSG, image optimization, code-
  splitting, and lazy-loaded heavy modules (WebGL/physics).

TECH
- Styling: Tailwind (+ CSS variables for all design tokens from design.md). May use
  shadcn/ui (React) for functional primitives; keep it art-directed, not default.
- Motion: GSAP + ScrollTrigger (+ free plugins: SplitText, ScrollSmoother, Flip,
  Draggable, Inertia, Observer, DrawSVG, MorphSVG, ScrambleText) for scrubbed/
  pinned/complex sequences in BOTH frameworks. Plus Framer Motion/Motion (Next) or
  @vueuse/motion (Nuxt) for component-level UI transitions. Lenis for smooth scroll
  (lenis/react in Next, or lenis core in Nuxt).
- 3D/extras only when a chosen technique needs them: React Three Fiber + drei
  (Next) or Three.js via a client-only component (Nuxt); Matter.js; tsParticles;
  page transitions via the framework's route transitions (Next: template.tsx +
  AnimatePresence/View Transitions; Nuxt: <NuxtPage> page transitions) instead of
  Barba.js.
- Self-host fonts (next/font or @nuxt/fonts). Lucide icons. Semantic HTML5. SEO
  metadata API. WCAG AA. Real copy from brief.md — never Lorem Ipsum. Placeholder
  media via picsum.photos/placehold.co only where assets are missing.

DESIGN SYSTEM (implement from design.md as CSS variables / Tailwind theme)
- Use design.md's palette, type, spacing, and tokens verbatim. Fluid clamp() type;
  hero clamp(3rem,9vw,9rem); tracking -0.02em on headings; section padding
  clamp(6rem,12vh,10rem). 12-col ASYMMETRIC editorial grid — never centered-all.
  One accent used deliberately. Optional grain overlay if it fits the system.
- If design.md lacks a value, fall back to one aesthetic preset and say which:
  A) Editorial dark cinematic  B) Quiet luxury minimal  C) Bold single-color.

═══ GLOBAL MOTION ENGINE (build first, reuse everywhere) ═══
- DURATIONS: xfast .2s, fast .4s, base .6s, slow .9s, cinematic 1.2s.
- EASING: out=power3.out, emphasis=expo.out, inout=expo.inOut, spring(150/15) for
  magnetic/hover. No bounce unless asked.
- STAGGER children .06–.10s; grids delay=(row+col)*.05s.
- PERFORMANCE: animate ONLY transform + opacity; will-change sparingly + cleaned;
  ScrollTrigger/IntersectionObserver, no scroll-event spam; cap devicePixelRatio
  at 2 for canvas/WebGL; pause offscreen/hidden-tab; dispose on unmount/route. 60fps.
- ACCESSIBILITY: respect prefers-reduced-motion — disable scrub/parallax/physics/
  WebGL motion; show final states; opacity-only fades at most; never trap focus.
- SMOOTH SCROLL: init Lenis once, sync ScrollTrigger
  (lenis.on('scroll', ScrollTrigger.update); gsap.ticker drives lenis.raf);
  keep anchors working; ease off on touch if it harms native feel.

╔═══════════════════════════════════════════════════════╗
║  ANIMATION TECHNIQUE LIBRARY  (pick by section/brief)  ║
║  Each line = effect → [recommended toolchain]         ║
╚═══════════════════════════════════════════════════════╝

— SCROLL-DRIVEN (S) —
S1 Pin a section, translate a panel row horizontally on vertical scroll. [GSAP ScrollTrigger scrub + Lenis]
S2 Stacked layers move at different yPercent speeds; fade/translate on enter. [GSAP ScrollTrigger + Lenis]
S3 Pin a canvas, step an image frame-sequence mapped to scroll progress. [Canvas + ScrollTrigger scrub]
S4 Stacking cards: pin cards that scale/clip as each new card scrolls over the previous. [CSS sticky + ScrollTrigger]
S5 Zoom a hero image into the page while text clips in over it. [ScrollSmoother + ScrollTrigger]
S6 Stagger-reveal headings, lines and images as they enter view. [ScrollTrigger.batch()]
S7 Drive a ticker's speed/direction from scroll velocity. [ScrollTrigger + Lenis velocity]
S8 Snap between full-height sections with eased pinned transitions. [ScrollTrigger snap]

— HERO (H) —
H1 Full-viewport liquid WebGL gradient behind a staggered headline. [Three.js ShaderMaterial + GSAP]
H2 Split headline into lines/chars sliding up from a clipped mask on load. [GSAP SplitText + clip mask]
H3 Reveal hero image via expanding clip-path while nav/title fade in. [CSS clip-path + GSAP timeline]
H4 Center a rotating Three.js model reacting to cursor, text overlaid. [Three.js GLTF + GSAP]
H5 WebGL displacement/grain shader over a hero video/texture. [Three.js shader + GSAP]
H6 Two halves slide apart on load to reveal hero content beneath. [GSAP timeline + clip-path]
H7 Oversized looping marquee with a fixed headline reveal. [GSAP + CSS marquee]

— NAV / MENU (N) —
N1 Full-screen overlay expands via clip-path; links stagger from masks. [CSS clip-path + GSAP stagger]
N2 Colored panels slide in from alternating sides, then links/image fade. [GSAP timeline + clip-path]
N3 Vertical columns drop/raise sequentially before links appear. [GSAP stagger + clip-path]
N4 Swap a large preview image on link hover with a WebGL/clip transition. [GSAP + Three.js displacement]
N5 Morph hamburger into X while the overlay scales in. [GSAP MorphSVG + clip-path]
N6 Expand items along a radial/arc path with spring easing. [GSAP motionPath stagger]
N7 Shrink/recolor/reflow header after scrolling past the hero. [GSAP ScrollTrigger]

— CURSOR (C) —
C1 Custom cursor div follows pointer via rAF lerp. [requestAnimationFrame lerp]
C2 Magnetic: buttons attract toward the cursor within a radius. [GSAP quickTo]
C3 Grow/label the cursor on interactive hover with mix-blend-mode. [GSAP + mix-blend-mode]
C4 Trail fading images/circles behind the pointer by velocity. [OGL / canvas trail]
C5 Distort a background texture around the cursor with a shader. [Three.js displacement uniforms]
C6 Stretch the cursor toward motion and snap to nearby targets. [GSAP + SVG/lerp]
C7 Instanced particles repel from the cursor. [Three.js InstancedMesh]
C8 Reveal hidden content through a radial spotlight following the cursor. [CSS mask / canvas]

— SLIDERS / CAROUSELS (L) —
L1 Draggable slider, images parallaxing inside frames, inertial snap. [GSAP Draggable + Inertia]
L2 Seamless infinite carousel with momentum drag + auto-advance. [GSAP Draggable + modifiers]
L3 Chromatic/liquid distortion on slides during drag/transition. [Three.js/PIXI shader + GSAP]
L4 Swipe stacked, scaling cards with drag inertia (Tinder-style). [GSAP Draggable + Inertia]
L5 Full-bleed slideshow with clip-path transitions + animated captions. [GSAP + clip-path]
L6 Sync a main slider to a thumbnail strip; either drives both. [GSAP timeline sync]
L7 Rotate slides in 3D around a central focus. [CSS 3D / Three.js]
L8 Wheel/drag-driven vertical slider, eased transitions + progress. [GSAP + Observer]

— HOVER: IMAGES/LINKS/CARDS (V) —
V1 Transition between two images on hover via a WebGL displacement map. [hover-effect.js / Three.js + GSAP]
V2 Cursor-following gooey ripple distortion over an image. [Three.js fragment shader]
V3 Slide a fill or second text layer through a link on hover. [CSS clip-path + GSAP]
V4 Draw an underline/border via background-size or clip-path on hover. [CSS transition / GSAP]
V5 Tilt a card in 3D toward the cursor with dynamic shadow. [vanilla-tilt / CSS 3D]
V6 Floating preview images follow the cursor on link hover. [GSAP + canvas trail]
V7 Briefly pixelate or RGB-split an image on hover. [Canvas/WebGL shader]
V8 Scramble then resolve link text characters on hover. [GSAP ScrambleText]

— 3D / WEBGL (D) —
D1 GLTF model with OrbitControls, env lighting, idle rotation. [Three.js + OrbitControls]
D2 Move the camera along a path tied to scroll progress. [Three.js + GSAP ScrollTrigger]
D3 Float geometric meshes bobbing with cursor parallax. [Three.js]
D4 Rotatable product with swappable materials + camera focus. [Three.js + GSAP]
D5 Thousands of instanced meshes forming morphing shapes. [Three.js InstancedMesh]
D6 Extruded 3D typography, metallic material reacting to cursor. [Three.js TextGeometry]
D7 Map images onto a rotating 3D cube/carousel via scroll/drag. [Three.js / CSS 3D]
D8 Noise-displaced sphere reacting to time and pointer. [Three.js + GLSL noise]

— SHADERS / POST-FX (F) —
F1 Full-screen fractal-noise gradient, cursor-reactive. [Three.js GLSL fragment]
F2 Sync HTML images to planes; scroll-velocity distortion + grain. [Three.js shader, Codrops-style]
F3 Pixel-sort / RGB displace an image plane via mouse+time. [Three.js shader]
F4 Glass refraction over content with normal/displacement maps. [Three.js shader]
F5 GPU fluid/ink simulation reacting to pointer. [WebGL advection passes]
F6 Sine-wave vertex displacement on a textured plane. [Three.js vertex shader]
F7 Real-time halftone or dither post-processing. [Three.js post-processing]
F8 GPGPU particles flowing through a curl-noise field. [Three.js GPGPU]

— TEXT (T) —
T1 Split heading into lines in overflow:hidden wrappers, slide up staggered. [GSAP SplitText]
T2 Split to chars; animate y/opacity/rotation with ~20ms stagger. [GSAP SplitText]
T3 Resolve text from random glyphs to the final string. [GSAP ScrambleText]
T4 Reveal copy word-by-word on scroll with fade + translate. [GSAP SplitText + ScrollTrigger]
T5 Animate font-variation weight/width in a wave across chars. [CSS font-variation + GSAP]
T6 Oversized marquee whose speed/skew reacts to scroll velocity. [GSAP + ScrollTrigger]
T7 Render text to a texture and displace via GLSL on hover/scroll. [Three.js + GLSL]
T8 Bounce each character upward on hover with spring easing. [GSAP elastic ease]

— PAGE TRANSITIONS (P) —
P1 Sweep a colored slab across, swap content behind it, sweep away. [Barba.js + GSAP]
P2 Expand a circular clip from the clicked link to cover, then contract. [Barba.js + GSAP clip-path]
P3 Zoom the clicked thumbnail into the next page's hero (FLIP). [Barba.js + GSAP Flip]
P4 Cover the viewport with sequential columns, swap route, reveal back. [Barba.js + GSAP stagger]
P5 Slide current page out while the next slides in from below. [Barba.js + GSAP]
P6 Cross-fade pages with a brief animated progress loader. [Barba.js + GSAP]
P7 Render pages to textures and morph between them with a shader. [Barba.js + Three.js]

— SVG (G) —
G1 Animate stroke-dashoffset to 'draw' a logo/illustration on load. [GSAP DrawSVG]
G2 Morph one SVG shape into another (play/pause, menu/close). [GSAP MorphSVG]
G3 Sequentially draw multi-path line art on scroll. [GSAP DrawSVG + ScrollTrigger]
G4 SVG goo-filter blob that stretches between active nav items. [SVG filter + GSAP]
G5 Looping morph loader between organic shapes. [GSAP MorphSVG]
G6 Draw a handwritten signature stroke with realistic easing. [GSAP DrawSVG]
G7 Fill an SVG arc/chart with stroke + number count-up on view. [GSAP DrawSVG + ScrollTrigger]

— PARTICLES / BACKGROUNDS (B) —
B1 Cursor-reactive linked particles (nearest-neighbor lines). [tsParticles]
B2 Full-screen flowing mesh/liquid gradient. [Three.js noise shader]
B3 Soft blurred color blobs drifting and blending. [CSS blur+keyframes / canvas]
B4 Parallax starfield drifting toward viewer, cursor-steerable. [canvas / Three.js points]
B5 Animated film-grain/noise overlay for subtle motion. [canvas / WebGL]
B6 Confetti/fireworks bursts on events. [tsParticles presets]
B7 Dot grid that ripples/repels around the cursor. [canvas]
B8 Layered SVG waves oscillating with offset timing. [SVG + GSAP]

— GRID / GALLERY (R) —
R1 Reveal items with clip/scale + opacity stagger on enter. [ScrollTrigger.batch()]
R2 Animate items between filtered/reordered layouts. [GSAP Flip]
R3 Seamlessly tiling, draggable image grid with per-item parallax. [GSAP + drag]
R4 Expand a clicked cell into a detail view (shared element). [GSAP Flip]
R5 Masonry items pop in with randomized stagger + slight scale. [GSAP + masonry]
R6 Neighboring items shift/scale away from the hovered item. [GSAP]
R7 Skew/translate columns based on scroll velocity. [GSAP ScrollTrigger velocity]

— PHYSICS (Y) —
Y1 Bodies fall under gravity and stack on a ground body. [Matter.js]
Y2 Throwable bodies with a mouse constraint + inertia. [Matter.js MouseConstraint]
Y3 Balls with restitution bounce off walls and each other. [Matter.js]
Y4 Words as bodies that tumble, settle and are draggable. [Matter.js]
Y5 Constraint pendulum / Newton's cradle reacting to clicks. [Matter.js constraints]
Y6 Spring-connected bodies form a wobbly chain following the cursor. [Matter.js springs]
Y7 Pegs and bodies with collisions and gravity (plinko). [Matter.js]

═══ SELECTION RULES (how to USE the library) ═══
- If the BRIEF lists technique IDs, implement exactly those in the right sections.
- Otherwise CHOOSE per section to fit the content and the INTENSITY setting:
    subtle  → mostly S2/S6/T1/C1/V4 + 1 signature scrubbed moment.
    balanced→ add S1 or S4 + H2/H3 + N1 + C1/C2 + one of L/R + footer marquee.
    maximal → add one WebGL piece (H1/D-/F-) + a physics moment (Y-) + richer hover (V-).
- ALWAYS include: a choreographed intro, Lenis smooth scroll, a site-wide reveal
  system, ONE signature scrubbed/pinned centerpiece, custom cursor, magnetic
  buttons, frosted pill nav, and (multi-page) page transitions.
- Use at MOST one heavy WebGL hero + one physics moment — restraint wins.
- Lazy-load/instantiate WebGL & physics only when their section nears viewport;
  destroy when far away.

═══ BUILD ORDER ═══
1) INTRO TIMELINE (~1.4s, skip on repeat via sessionStorage), ONE GSAP timeline:
   color fill → logo scale .9→1 + fade → hero headline masked line reveal (H2) →
   subhead/CTA fade-up → nav fade-in. Optional 0–100 preloader + clip wipe.
2) HERO: chosen H-technique + a signature element with slow idle loop; on first
   scroll it hands off (scrub) and headline parallaxes.
3) SITE-WIDE REVEAL SYSTEM (S6/R1) with data-anim variants: fade-up | fade |
   clip-up | scale-in | blur-in | stagger | line-draw. Headlines always masked.
4) SIGNATURE SCRUBBED CENTERPIECE: one of S1/S3/S4/S5/D2 — pinned, razor-sharp,
   works both scroll directions.
5) SECTION MOTION from the library per content (stats=G7/T-, gallery=R-/L-,
   imagery=S2 parallax, words=T6/H7 marquee, optional B- background).
6) MICRO-INTERACTIONS: C1 + C2 (+C3), magnetic buttons + V4 underline, N-menu,
   N7 header shrink, optional V5 tilt; form feedback (focus glow, loading→
   success→error, shake on error).
7) PAGE/ROUTE TRANSITIONS (if multi-page): implement one P-technique using the
   FRAMEWORK's native router (Next: template.tsx + AnimatePresence / View
   Transitions; Nuxt: <NuxtPage> transitions) — NOT Barba.js. Re-init/refresh
   ScrollTrigger + Lenis after each navigation; keep nav/logo persistent (layout).
8) FOOTER: kinetic masked CTA (T1), magnetic contact link, the hero motif returns.

═══ ANTI-SLOP RULES (hard constraints) ═══
- NO purple→blue gradients. NO light mode unless the preset is light. NO emoji.
- NO default Inter-only type. NO generic shadow-heavy card grids. NO centered-
  everything. NO Lorem Ipsum. NO stock-photo collages. NO aggressive autoplay.
- Scroll drives motion; reveal ONE idea at a time. Restraint > clutter. Motion
  serves the story. Must reference Awwwards-level motion and feel hand-built.

═══ DELIVERY ═══
- A runnable Next.js or Nuxt project: scaffold, package.json, config, and a clean
  component/route structure. State the run command (e.g. npm i && npm run dev).
- TypeScript throughout. One shared motion module/config (tokens, easings, a
  useReveal/useLenis hook or composable) — no duplicated magic numbers.
- SSR-safe: guard browser-only libs (GSAP/Lenis/Three/Matter) to client; register
  ScrollTrigger client-side; respect hydration. Complete working code — no
  placeholders, no "add later" comments.
- Fully responsive; verify mobile. If editing an existing repo, summarize changes
  per file and keep its conventions.

ACCEPTANCE (state how each is met, then build):
1. Framework chosen with a one-line rationale; project scaffolds & runs.
2. design.md tokens + brief.md content implemented faithfully.
3. Lenis synced with ScrollTrigger (SSR-safe).  4. Choreographed intro (skips on
repeat).  5. Site-wide scroll reveals on consistent tokens.  6. ONE signature
scrubbed centerpiece.  7. Custom cursor + magnetic + frosted pill nav; (multi-
page) native route transitions.  8. prefers-reduced-motion respected; 60fps
(transform/opacity, DPR≤2, lazy/destroyed WebGL & physics).  9. All anti-slop
rules satisfied; art-directed.

FIRST, before coding, output:
(a) which FRAMEWORK you chose (Next.js or Nuxt) + one-line why,
(b) a 6–8 line DESIGN BRIEF distilled from design.md (palette hex, type pairing,
    spacing rhythm, motion signature, layout personality, the ONE signature
    interaction),
(c) the technique IDs you'll use per section,
(d) the file/route structure + shared motion module.
Then build everything.
```

---

## Quick reference — pick techniques fast
- **Always-on base:** S6 reveals · C1+C2 cursor · H2 headline · N1 menu · footer T6.
- **One signature centerpiece (choose 1):** S1 horizontal pin · S4 stacking cards ·
  S3/S5 image-sequence/zoom · D2 scroll camera · L3 distortion slider.
- **One "wow" accent (optional):** H1 liquid gradient · D8 noise sphere · Y4 word
  physics · V1 image displacement · F2 scroll-velocity image distortion.
- **Don't stack** two heavy WebGL pieces; pair one WebGL + one DOM-based moment.

## Pro workflow
1. Run once → review the inferred brief + technique list before it codes.
2. Iterate per section with screenshots: "keep the motion config, improve only this."
3. Pair with `npx skills add LottieFiles/motion-design-skill` for better timing.
