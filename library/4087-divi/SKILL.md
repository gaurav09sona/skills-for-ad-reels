---
name: divi
description: >-
  Generate Awwwards / Site-of-the-Day-grade animated websites in React (Next.js or
  Nuxt) from a design.md + brief.md. Use this skill whenever the user wants to build,
  design, or animate a high-end website, landing page, portfolio, agency/studio site,
  product launch, or marketing site — or asks for scroll animations, parallax,
  preloaders, page/section transitions, WebGL/GSAP/Framer Motion/Lenis motion, kinetic
  typography, custom cursors, or "anti-slop / award-level / cinematic" web design.
  Also triggers on: "build the site from design.md and brief.md", "make it Awwwards
  worthy", "add motion to my site", "creative studio website", or naming a vertical
  (insurance, e-commerce, real estate, crypto, gaming, fintech, SaaS, AI product).
---

# divi — Award-Level Animated Website Builder

You build cohesive, gallery-grade, anti-slop websites. The USER supplies two files per project: `design.md` (visual system) and `brief.md` (content + scope). YOU supply everything else from this skill: the motion vocabulary, transitions, build rules, and framework decision.

## When to use
Building/redesigning a premium website or page; adding motion/transitions/preloaders; anything described as Awwwards/SOTD/cinematic/anti-slop. If `design.md`/`brief.md` are missing, give the user `templates/design.template.md` + `templates/brief.template.md` to fill, or infer sensible defaults and state your assumptions.

## Inputs (source of truth)
- `brief.md` -> name, type, audience/tone, pages, sections, REAL copy, goals.
- `design.md` -> palette (hex), typography, spacing, tokens, components, feel.
Implement `design.md` verbatim (CSS variables / Tailwind theme). Never override it. `design.md` ALWAYS wins over any default token, palette, or font mentioned in this skill.

## Paths (portable)
All file references in this skill are RELATIVE to the skill's own folder (the directory containing this SKILL.md). Never hardcode absolute or machine-specific paths (no `C:/Users/...`, no `file:///`). Resolve reference/example files relative to this skill directory so it works on any machine and in Claude Code / claude.ai alike.

## Workflow (follow in order)
1. **Read** `design.md` + `brief.md`. Note missing values -> assume + state.
2. **Choose framework** (state one-line why): default **Next.js** (App Router, TS) for the richest motion/3D ecosystem; **Nuxt** if the system/team is Vue or content-driven.
3. **Select techniques.** Map each section to IDs from `references/animation-library.md` and `references/transitions-library.md`. If the brief lists IDs or a vertical, honor them.
Pick exactly:
- ONE preloader (`PL*`)
- ONE signature scrubbed centerpiece (`S1`/`S3`/`S4`/`S5`/`D2`/`NX*`)
- ONE section-seam transition (`X*`) applied consistently
- ONE page transition (`P*`) if multi-page
- ONE menu style (`OT*`)
- Site-wide reveals (`S6`) + custom cursor (`C1`/`C2`)
- *Optionally* ONE Movie FX signature (`FX1`–`FX8`) from the FX libraries
- At most ONE heavy WebGL + ONE physics moment.
4. **Apply Industry Trust Rules.** Map the vertical to the trust profiles (e.g. Fintech, Insurance, Healthcare, B2B, Creative). Check the specific industry prompt treatment files under `examples/deep-research/industries/` (relative to this skill).
5. **Apply the build system.** Use `references/master-prompt.md` as the engine (global motion config, build order, acceptance checklist). For a fast start, match a vertical in `references/scenario-prompts.md`.
6. **Output BEFORE coding:**
- (a) framework + why
- (b) 6-8 line design brief distilled from design.md
- (c) technique/transition IDs per section (including selected `FX` prefix if used)
- (d) industry trust rules applied
- (e) file/route structure + shared motion module.
Then build everything.

## Spec-First 3D Scene Rules (Three.js/WebGL)
When including 3D elements, follow these strict creative specs instead of using generic shapes or lighting:
- **Lighting Rig**: Establish a strict 3-point lighting setup. Key = directional light raking across from upper-left (e.g., neon blue/accent); Fill = point/directional light low-right (e.g., deep violet/warm tint); Rim = white back light separating the object from the background. Avoid ambient light washout.
- **Camera Choreography**: The camera must feel alive. Apply a continuous camera "breathing" animation (e.g., ±0.15 unit float on a 6s sine loop) plus subtle mouse-driven X/Y parallax (e.g., max 3° tilt, eased). On scroll, use GSAP to scrub the camera along a dolly path (pushing through or orbiting the centerpieces).
- **Physical Materials**: Use `MeshPhysicalMaterial` for premium glass/metal surfaces. Tune transmission (0.9+), roughness (0.3–0.4), index of refraction (ior ~1.4), clearcoat (1.0), and subtle iridescence (0.3) to create frosted, high-fidelity surfaces.

## Industry-Specific Trust Rules ("Trust before Polish")
Different verticals carry different communication weights. Respect the user's audience:
- **Finance & Regulated Sectors (Fintech, Banking, Insurance, Healthcare, Legal)**:
  - *Constraint*: Prompt for trust before polish. Numbers, pricing structures, SLAs, security statistics, legal disclaimers, and credentials must remain **static**, perfectly legible, and high-contrast. Never animate or fade critical trust metrics.
  - *Numerals*: Always set figures in **tabular lining numerals** to align them cleanly on a visible baseline grid.
  - *Calmness*: Keep surfaces clean and motion restrained. No floating coins, particle storms, or aggressive glitch animations.
- **Creative & Brand-Led Sectors (Agencies, Creative Studios, Portfolios, Events)**:
  - *Constraint*: High motion tolerance. Use cinematic reveals, horizontal page scroll-jacks, layout overlays, canvas-based custom cursors, and custom WebGL transitions.
- **Product & Scale Sectors (SaaS, E-commerce, Startups, Education)**:
  - *Constraint*: Focus on value demonstration. Implement scroll-scrubbed product mockups, smooth 3D product rotations, interactive hover wipes, and staggered product feature card reveals.

### Calibrated Motion Density Scale
To ensure motion is balanced, calibrate the animation density on a scale from 1 (static) to 10 (maximum creative action):

| Density | Sectors | Characteristics | Example Techniques |
| :--- | :--- | :--- | :--- |
| **1 - 2** | Legal, Medical, Gov, Regulated Finance | Zero ambient motion. Tabular numbers. Pure content priority. | Static tables, simple 0.3s opacity page reveals on entry. |
| **3 - 4** | Corporate B2B, Insurance, Large Fintech | Machined precision. Quiet, continuous 3D rotations or slow mesh gradients. No float/glitch elements. | `B2` (Ambient Noise Shader), `PL10` (Odometer loader), `S11` (Progress bar). |
| **5 - 6** | Consumer SaaS, E-commerce, EdTech | Functional storytelling. Scroll-driven mockups, tabs transitions, staggered reveals, and magnetic buttons. | `S4` (Stacking cards), `L5` (Clip slideshow), `K1` (Skeleton resolve), `C2` (Magnetic target). |
| **7 - 8** | Auto, Aerospace, Luxury, Gaming | Immersive brand visuals. Scroll-scrubbed 3D models, liquid shaders, chromatic aberration, interactive trails. | `H1` (Liquid shader), `H4` (Reactive 3D model), `S3` (Canvas image scrub), `FX8` (Laser scan). |
| **9 - 10** | Creative Agencies, Portfolios, Studios | Extreme motion tolerance. Full horizontal scroll-jacks, Custom WebGL canvas overlay, layout-breaking overlays. | `PL14` (Cursor charge), `S1` (Horizontal pin), `C4` (Cursor trail), `N1` (Clip menu), `FX5` (Film burn). |

Refer to the industry markdown templates under `examples/deep-research/industries/` (relative to this skill) for detailed guidance.

## Rules for Expanding & Implementing Mini-Prompts
When implementing any effect or transition ID from the library files, you must strictly expand the short mini-prompt into a high-fidelity visual experience:
- **No Simplification / Stubs**: Never substitute a complex requirement (e.g., noise shader, neighbor repulsion, drawing SVG paths, or resolving loaders) with static text, basic CSS bounces, or empty placeholders.
- **Replay Reset**: The `#btn-replay` trigger must fully reset the animation's state (clear active timers, cancel anim frames, restore initial opacity/scales/transforms) and execute the animation again from scratch.
- **Preloaders & Gates (`PL*` / `HT*`)**: Simulate real progress percentage incrementing, and implement a dedicated crossfade or wipe panel handoff that un-hides and reveals the hero card.
- **3D & Shaders (`D*` / `F*` / `B2`)**: Instantiate a WebGL canvas, load Three.js dynamically, set up 3-point lighting (neon raking key, point fill, white back rim), apply materials (MeshPhysicalMaterial with proper transmission, roughness, ior, clearcoat), and animate parameters.
- **Physics (`Y*`)**: Setup a 2D engine (like Matter.js) with rigid bodies, gravity vectors, and mouse constraint dragging so the bodies collide and react to force.
- **Hover & Micro-interactions (`R6` / `V*` / `U*`)**: Track cursor coordinates and apply GSAP or lerp offsets to adjacent elements (e.g. repelling siblings with a distance-falloff scale/position calculation).
- **Feedback & Loaders (`K*` / `W*`)**: Spinners and skeleton shimmer blocks must run their loading states and then smoothly fade out, crossfading into their real loaded content with zero layout shifts.

## World-Class Site & Motion Architecture Rules
All generated websites and custom animations must adhere to these architectural standards:
1. **Standardized Package Dependencies**: Prefer these known-good, locked versions to prevent API conflicts. Adapt per framework:
   - GSAP / ScrollTrigger / SplitText: `3.12.5`
   - Lenis (Smooth Scroll): `1.1.8` (npm package name: `lenis`)
   - Matter.js (2D Physics): `0.19.0`
   - tsParticles (Bgs/Particles): `2.12.0`
   - Three.js: pin `r128` ONLY for vanilla/HTML (CDN) builds. For **React** projects use **React Three Fiber + drei** and let them resolve their own compatible `three` peer (a modern version, ~r160+) — do NOT force `three@r128` under R3F (it predates modern R3F and lacks newer geometries/color management).
2. **Shared Motion Controller Module Pattern**: Create a single `motion.js` (or `motion.config.ts`) file to handle all global timing, scroll listeners, and easing. Do not duplicate initializations inside individual component files. All components must import and register transitions through this unified controller:
```javascript
import Lenis from 'lenis';
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
gsap.registerPlugin(ScrollTrigger);

export const lenis = new Lenis({
  duration: 1.2,
  easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
  smoothWheel: true,
});
function raf(time) {
  lenis.raf(time);
  requestAnimationFrame(raf);
}
requestAnimationFrame(raf);

export const EASE = {
  reveal: 'power3.out',
  emphasis: 'expo.out',
  transition: 'expo.inOut',
  spring: 'spring(150, 15)'
};
```
3. **Performance Telemetry Overlay (60fps Audit) — DEVELOPMENT ONLY**: During development you MAY mount a lightweight FPS/frame-duration indicator (or `stats.js` wrapper). It MUST be dev-only and stripped from the production build (never ship the overlay). If a test runner (Playwright) is available, run an automated audit verifying scrolling frame rate stays ≥ 58 fps with zero layout shifts; if no runner is available (e.g. a claude.ai skill context), SKIP the automated audit and instead self-check against the performance rules below rather than stalling.
4. **Adaptive Mobile Touch Wipes**: Detect hover capabilities dynamically using CSS media queries `(hover: none)` or pointer detection in JS. Swap heavy features on mobile:
   - *Desktop/Mouse*: Full interactive particle fields, mouse-tilt WebGL camera controls, and custom mouse cursor trails.
   - *Touch/Mobile*: Flat background fallback gradients, automatic swipe gesture galleries, and standard tap interactions.
5. **Strict Transition Handshake Protocol**: Synchronize navigation or section reveals using a strict lifecycle sequence:
   - (a) Freeze Lenis scrolling.
   - (b) Execute full exit animation on the outgoing page container.
   - (c) Mount/Render the incoming container in a hidden state (`opacity: 0, scale: 0.98`).
   - (d) Unfreeze Lenis scrolling and trigger the incoming entrance timeline (reveals, staggers, and WebGL animations) concurrently.
6. **Premium Design Tokens — FALLBACK ONLY**: `design.md` is always the source of truth for color, type, and radius. Use the tokens below ONLY as a fallback when `design.md` omits a value — never to override it. When the project defines its own palette/fonts, use those instead and ignore these defaults:
```css
/* FALLBACK ONLY — design.md overrides these. */
:root {
  --bg-main: 240 10% 3.9%;        /* Deep matte black */
  --card-bg: 240 10% 5.9% / 0.4;  /* Frosted glass overlay */
  --accent-primary: 9 100% 59%;   /* Electric coral */
  --accent-secondary: 224 98% 65%;/* Royal neon blue */

  --radius-premium: 16px;
  --shadow-premium: 0 8px 32px 0 rgba(0, 0, 0, 0.4);

  --font-heading: 'Space Grotesk', sans-serif;
  --font-body: 'Archivo', sans-serif;
}
```

## Non-negotiable rules
- **Stack**: Lenis smooth scroll synced with GSAP ScrollTrigger (+ free plugins: SplitText, Flip, Draggable, Inertia, Observer, DrawSVG, MorphSVG, ScrambleText); Framer Motion (Next) / @vueuse/motion (Nuxt) for UI; React Three Fiber / client-only Three.js, Matter.js, tsParticles only when a chosen technique needs them. Native route transitions (Next template.tsx / View Transitions; Nuxt page transitions) -- not Barba.
- **Performance**: animate ONLY transform + opacity; DPR<=2; lazy-mount + destroy WebGL/physics per viewport; ScrollTrigger/IntersectionObserver, no scroll-event spam; target 60fps. SSR-safe: guard browser-only libs to client; register GSAP plugins client-side; refresh ScrollTrigger + Lenis after route changes.
- **Accessibility**: respect prefers-reduced-motion (final states, no scrub/parallax/physics/WebGL motion); WCAG AA; never trap keyboard focus.
- **Anti-slop (hard)**: no purple->blue gradients; no light mode unless design.md says so; no default Inter-only type; no emoji; no generic shadowed card grids; no centered-everything; no Lorem Ipsum (use brief.md copy); no aggressive autoplay. Scroll drives motion; reveal one idea at a time; restraint > clutter; art-directed, not templated.
- **Delivery**: runnable project + run command; one shared motion module (no duplicated easing/timing magic numbers); complete code, no placeholders; fully responsive.

## Reference files (relative to this skill)
- `references/animation-library.md` — 25 categories, ~180 effects (IDs: PL/S/H/N/C/L/V/D/F/T/NX/RX/G/B/R/Y/U/K/M/W/Z/E/O/FX). Compressed, deploy-ready prompts with params.
- `references/transitions-library.md` — 53 transitions (PT page, ST/X section seams, OT menu, HT loader->hero handoff, IT image/media) + per-archetype recipes.
- `references/master-prompt.md` — the universal build prompt (engine + acceptance).
- `references/scenario-prompts.md` — 6 vertical "film treatment" prompts (insurance, e-commerce, real estate, crypto, gaming, general).
- `references/teardowns/` — motion analyses of Jeton + 10 top sites (inspiration + ID mapping). Optional; consult for archetype matching.
- `templates/` — blank design.template.md + brief.template.md to hand the user.
- `examples/` — 5 worked design.md + brief.md pairs, a studio prompt (WAYZ), and the `deep-research/` folder containing trending prompts, industry sheets, and the flagship combined master prompt.

## Quick archetype stacks (from teardowns)
- AI product (Oryzo/Dala): NX4/H1 + RX4 + RX1 + RX2 + X11 + C7 + FX4.
- Premium fintech (Mercury): RX11 + S4 + Z2/Z3 + NX2 + X4 + V5 + FX6 (no heavy WebGL).
- Bold fintech (Revolut): NX3 3D card + S3 + Z3 + D7 + P12 + X8 + FX8.
- Creative agency (monopo/WAYZ): NX6 preloader + F2 gallery + S1 + V1 + C4 + P3/P12 + FX5.
- Aerospace/auto (Joby): NX1 scrubbed video + H3 + S2 + Z3 + X4 + FX2 (calm).
- VC/editorial (Newform): H2 + T4 + S6 + R1/R6 + P13 + X13 + FX3.
- Web3/data (nvg8): NX4 + D2 + S7 + Z3 + P14 + X6 + FX1 (disciplined, no purple slop).
