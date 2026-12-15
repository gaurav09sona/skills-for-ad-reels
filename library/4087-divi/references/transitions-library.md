# Transitions Library — Deploy-Ready Compressed Prompts
### Page/route, section seams, overlay/menu, loader→content, image/media. Same IDs preserved (X1–X12, P1–P7) + many new.

GLOBAL TRANSITION RULES (paste once):
```
React-first — Next.js (template.tsx + AnimatePresence or View Transitions API) or
Nuxt (<NuxtPage> transitions). Vanilla multi-page → Barba.js. Keep a PERSISTENT
shell (nav/logo/canvas) across routes; prefetch next route on intent; total ≤600ms
(out ~.3/in ~.3, expo.inOut); cover the swap (no white flash/FOUC); restore/reset
scroll per route; re-init/refresh ScrollTrigger + Lenis after each transition;
lazy-mount heavy WebGL/physics after the incoming page settles.
prefers-reduced-motion → instant crossfade only.
```
Format: **ID — name** → `prompt` [tools]

═══ PT — PAGE / ROUTE TRANSITIONS ═══
**P1 — Slab swap** → `Accent slab sweeps in to cover, swap route behind it, sweep out; .6 each expo.inOut; restore scroll.` [router + GSAP]
**P2 — Circular clip** → `Expand a circle clip from the clicked link to cover, swap, contract to reveal.` [router + clip-path]
**P3 — Thumbnail FLIP** → `FLIP the clicked thumbnail into the next page's hero image (shared element); reverse on back.` [router + GSAP Flip]
**P4 — Column cover** → `Sequential columns cover viewport (stagger .06), swap, reveal back in reverse.` [router + stagger]
**P5 — Slide-up swap** → `Current page slides out up while next slides in from below; .6 expo.inOut.` [router + GSAP]
**P6 — Loader crossfade** → `Crossfade pages behind a brief animated progress/counter loader (0→100).` [router + GSAP]
**P7 — Shader morph** → `Render outgoing+incoming to textures; morph via displacement/RGB shader.` [router + Three.js]
**P8 — Label-wipe** → `Panel slides over; destination NAME masks up centered (SplitText) while loading, then lifts to reveal.` [router + SplitText]
**P9 — Logo bridge** → `Panel covers; brand mark draws/scales center (DrawSVG); FLIPs to nav as page reveals.` [router + DrawSVG + Flip]
**P10 — Curtain split** → `Two halves close to cover, swap, then part to reveal; .5 expo.inOut.` [router + clip-path]
**P11 — Rounded-card flip** → `Current page scales to a rounded card + lifts away; next scales up from a card (perspective).` [router + GSAP]
**P12 — Image-takeover bridge** → `Clicked work image grows full-bleed to become next page's hero bg (FLIP); text fades over.` [router + Flip]
**P13 — Blur/scale dissolve** → `Outgoing blurs + scales 1→1.04 + fades; incoming reverses; .4, editorial.` [router + GSAP/Framer]
**P14 — Scan/pixel morph** → `Quick RGB-split/scanline/pixel-stretch shader covers the swap (web3/tech).` [router + Three.js]

═══ ST — SECTION-TO-SECTION (SEAM) TRANSITIONS ═══
**X1 — Curtain lift handoff** → `Pin outgoing; incoming slides up over it (clip inset 100%→0, scrub); outgoing scales .95 + dims.` [ScrollTrigger + clip-path]
**X2 — Blinds/strip wipe** → `Vertical strips scaleY 0→1 staggered (.05) cover, swap, scaleY 1→0 to reveal next.` [ScrollTrigger + stagger]
**X3 — SVG-mask scroll wipe** → `Animated SVG mask (expanding shape) on scrub reveals the next full-bleed section.` [SVG mask + ScrollTrigger]
**X4 — Background color crossfade** → `Tween --bg between brand colors as each section crosses center (scrub); text auto-contrasts.` [ScrollTrigger]
**X5 — Sticky overlap clip** → `Sections position:sticky; next clips a rounded corner over previous (radius 64→0 + y).` [CSS sticky + ScrollTrigger]
**X6 — Scale-through portal** → `Current scales 1.2 + fades into a center portal; next scales .8→1; scrub.` [ScrollTrigger]
**X7 — Shared-element morph** → `An element FLIPs from section A to a new place/size in B across the seam.` [GSAP Flip + ScrollTrigger]
**X8 — Slab swipe seam** → `Accent slab sweeps across the seam (x -100%→100%, .6), swapping content mid-sweep.` [GSAP + clip-path]
**X9 — Pinned crossfade stack** → `Pin a wrapper; crossfade + slight scale between 2–3 panels over scroll; unpin at end.` [ScrollTrigger]
**X10 — Velocity skew seam** → `Section skews/translates by scroll velocity at the boundary, settling as it centers.` [ScrollTrigger velocity]
**X11 — Gradient bleed** → `Section A's accent gradient bleeds into B (mask gradient moves on scrub).` [ScrollTrigger + CSS mask]
**X12 — Chapter divider** → `Full-bleed divider (numeral + label) pins and wipes between major sections (clip + counter roll).` [ScrollTrigger + SplitText]
**X13 — Scroll-snap chapter** → `Full-height sections snap (eased pin); side chapter index highlights active.` [ScrollTrigger snap]
**X14 — Rounded-corner rise** → `Next section rises with large border-radius (64→0) + scale .96→1 overlapping previous.` [CSS sticky + ScrollTrigger]
**X15 — Headline-wipe seam** → `A full-width word/headline wipes across the boundary (clip L→R) as content swaps.` [GSAP + clip-path + SplitText]
**X16 — Image grows to bg** → `A framed image in A scales full-bleed to become B's background (scrub FLIP); caption fades.` [GSAP Flip + ScrollTrigger]
**X17 — Split-panel open** → `Two panels part (V or H) on scroll to reveal the next section; scrub.` [ScrollTrigger + clip-path]
**X18 — Mask-shape morph** → `An SVG/clip shape morphs (circle→blob→rect) while content crossfades through it.` [GSAP MorphSVG + clip-path]

═══ OT — OVERLAY / MENU TRANSITIONS ═══
**OT1 — Clip-circle menu** → `Overlay clip circle(0)→circle(150%) from toggle (.7 expo.out); links translateY(110%)→0 from masks, stagger .06.` [clip-path + GSAP]
**OT2 — Column cover menu** → `Vertical columns scaleY 0→1 sequentially to build overlay; links + featured image fade after.` [GSAP + clip-path]
**OT3 — Hover-preview menu** → `Big nav links; hovering one crossfades a large preview image/video beside them; displacement optional.` [GSAP + Three.js/clip]
**OT4 — Alternating panels** → `Colored panels slide in from alternating sides (.5 stagger .08), then links fade.` [GSAP + clip-path]
**OT5 — Burger→X + scale-in** → `MorphSVG burger→X (.3) while overlay scales/clips in.` [GSAP MorphSVG]
**OT6 — Drawer push-back** → `Opening menu pushes page back (scale .92 + translate + radius) as a panel slides in.` [GSAP/Framer]
**OT7 — Reel-behind takeover** → `Full-screen menu with an autoplaying showreel/marquee behind oversized links.` [GSAP + video]
**OT8 — Marquee-link menu** → `Each nav item is an oversized marquee scrolling on hover; active accents.` [GSAP + CSS marquee]

═══ HT — LOADER → CONTENT HANDOFF ═══
**HT1 — Counter→clip→hero** → `Counter hits 100 → panel wipes up → hero headline masks up in the SAME timeline.` [GSAP]
**HT2 — Logo→nav FLIP** → `Preloader logo draws, then FLIPs/scales to its final nav position as hero reveals.` [DrawSVG + Flip]
**HT3 — Word→headline mask** → `Last preloader word masks straight up into the hero H1 (shared element).` [GSAP SplitText]
**HT4 — Panel-stack lift** → `Stacked color panels lift sequentially (y -100%, stagger .08) to uncover hero.` [GSAP]
**HT5 — Shader dissolve** → `Full-screen shader curtain dissolves (threshold 0→1) to reveal hero.` [Three.js + GSAP]
**HT6 — First-visit gate** → `Full intro on first visit; repeat → 200ms fade (sessionStorage); never block returning users.` [GSAP + storage]

═══ IT — IMAGE / MEDIA TRANSITIONS (in-page) ═══
**IT1 — Displacement crossfade** → `Transition image A→B through a WebGL displacement map (intensity 0→.6→0, .7).` [hover-effect.js / Three.js + GSAP]
**IT2 — Clip-path image swap** → `Swap images via a clip-path wipe (inset/polygon), .5 expo.inOut; captions mask.` [GSAP + clip-path]
**IT3 — Grid→detail FLIP** → `Clicked grid cell expands to detail/lightbox via Flip; ESC/scroll reverses.` [GSAP Flip]
**IT4 — Link→fullscreen preview** → `Hovering/clicking a work link grows its preview to full-bleed takeover (FLIP), then routes.` [GSAP Flip + router]
**IT5 — Poster→video** → `Poster crossfades to an autoplaying muted loop on hover/scroll-in; pause off-view.` [CSS/GSAP]
**IT6 — WebGL item→fullscreen** → `A WebGL gallery plane morphs/scales from its grid slot to fullscreen with distortion.` [Three.js + GSAP]
**IT7 — Before/after wipe** → `Drag a handle to wipe between two images (clip on x); inertial.` [GSAP Draggable + clip-path]

---
## Recipes
- Agency portfolio: HT3 + OT3/OT7 + P3 or P12 + X16 + IT6.
- Restaurant/brand: HT1 + OT1 + X4 + X14 + IT2.
- Studio/dev: HT2 + OT5 + P8 + X1 + X12.
- Editorial/personal: HT6 + OT2 + P13 + X13 + X15.
- Web3/tech: HT5 + P14 + X6 + X11.
Golden rule: ONE page transition (P*) + ONE section-seam (X*) applied consistently + ONE menu (OT*) + an HT handoff. Don't mix three page transitions — coherence reads as craft.
