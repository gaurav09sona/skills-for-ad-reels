# Motion Craft, Fluid Physics, Gestures, and Interactive Engines (V3)

Deep interaction and motion repertoire synthesizing design engineering practice (Emil Kowalski, Rauno Freiberg, Jakub Krehel, Apple WWDC *Designing Fluid Interfaces*, Motion, GSAP, Rive, and Web View Transitions). Treat all numeric examples as **calibrated starting points to adapt to mass, distance, and brand voice** — never as rigid universal laws.

## 1. Physics, Easing, and Perceived Speed

- **Behavior over fixed timelines (Springs):** whenever an interaction can be interrupted, grabbed, or retargeted mid-flight, springs outperform fixed durations because they animate from the current *presentation* value and preserve live velocity. Think in **damping ratio** (`1.0` = critically damped, crisp settle with zero overshoot; `< 1.0` = controlled bounce reserved for momentum-driven gestures or playful brand character) and **response** (how fast it reacts). For 2D dragged elements, decompose motion into **independent X and Y springs** so differing horizontal/vertical velocities stay natural.
- **Purposeful curves when duration fits:**
  - Strong `ease-out` (e.g., `cubic-bezier(0.23, 1, 0.32, 1)` or iOS-sheet `cubic-bezier(0.32, 0.72, 0, 1)`) starts fast so the interface feels responsive immediately and lands smoothly; avoid sluggish `ease-in` on UI entrances.
  - Strong `ease-in-out` (e.g., `cubic-bezier(0.77, 0, 0.175, 1)`) suits on-screen repositioning, morphing, and camera travel.
  - `linear` suits honest time/progress visualization (scrub bars, hold-to-confirm timers, continuous ambient loops).
- **Calibrate to distance, scale, and brand:** small controls settle faster than full sheets; scale duration proportionally when container sizes vary, and scale overshoot inversely with surface area. Expressive editorial or brand surfaces have full freedom to breathe longer when pacing serves the story.
- **Scope transitions strictly:** never write `transition: all` or `will-change: all`; specify exact properties (`transform, opacity, clip-path`) and add `will-change` sparingly only when measured first-frame stutter requires it. Use `initial={false}` on `AnimatePresence` when mount should not replay enter animations.

## 2. Choreography, Continuity & Expressive Motion

1. **Roles & relationships:** cast moving elements as **Lead** (carries the eye first), **Support** (follows closely with shorter travel), **Decoration** (subtle fade or static), and **Static** (anchors spatial orientation). Coordinate them via **Together**, **Overlap** (eased/capped gaps that feel like a wave, not a slow metronome), **Sequence** (when simultaneous motion collides), or **Carry** (animating the parent). Avoid unintentionally animating both a container *and* all its children unless deliberate hierarchy earns it.
2. **Spatial consistency & shared elements:**
   - Anchor popovers/menus to their trigger via `transform-origin`; enter and exit along consistent axes; remember left/right directionality flips in RTL locales.
   - Use **shared-element transitions** (`layoutId` in Motion, `Flip` in GSAP, or native **CSS View Transitions API** `view-transition-name`) so cards, tabs, active pills, and detail pages morph continuously rather than cutting abruptly.
   - Remove exiting list/stack items from layout flow immediately (`mode="popLayout"` or absolute detachment) so siblings glide cleanly into the gap.
3. **Expressive vocabulary beyond `translateY + opacity`:**
   - **Masks & clipping:** `clip-path: inset(...)` / `polygon(...)` / SVG masks for editorial reveals and wipe transitions.
   - **Shape morphing & SVG trajectories:** matched-topology SVG path morphing, `stroke-dashoffset` line drawing, and motion along `offset-path`.
   - **Typographic motion:** masked line/word reveals (`SplitText` or line wrappers), variable-font axis animation (`wght`, `wdth`, `opsz`) driven by scroll or proximity, and kinetic pacing where landed headlines rest cleanly for legibility.
   - **Scroll storytelling & camera depth:** scrub-linked camera shifts, pinned chapter progression, and parallax layers that clarify narrative structure — always preserving native scroll feel and keyboard/reduced-motion access.
   - **DOM ↔ Canvas & bespoke visualizers:** synchronize HTML typography/controls with Canvas/WebGL/SVG reactive canvases (audio, physics, data streams) so motion feels unified across layers.
   - **Motivated ambient motion:** continuous motion works when it belongs to the world (live telemetry, spinning vinyl, water/light, audio visualizer), never as meaningless idle wobble on static headlines.

Entrance motion does not repair a layout shift: fading or sliding in content that arrives late still pushes its neighbors. Reserve the space first, then animate `transform` and `opacity` inside it.

## 3. Invisible Craft & Fluid Gesture Physics (Rauno / Apple / Emil)

- **Immediate pointer-down response:** highlight or subtly depress interactive controls on pointer-down (e.g., slight tactile `:active` compression around `scale(0.96–0.98)`), not waiting for `click` release.
- **Frequency nuance:** even when high-frequency menus (like OS context menus) open with *zero* animation for raw speed, a brief selection confirmation blink + gentle exit fade can provide graceful closure without slowing down the user.
- **Tooltip warm-up:** delay the first tooltip briefly to avoid hover flicker, then open adjacent tooltips in the same group instantly.
- **Contextual icon swaps:** replace muddy double-exposed opacity crossfades with crisp geometric rotation or brief `scale + opacity + subtle blur` swaps (e.g., critically damped spring or CSS crossfade with both icons mounted).
- **Gesture split — Track 1:1 vs. Projected Release:**
  1. **Track phase:** attach `setPointerCapture`, respect the **initial grab offset** (never snap to center), apply zero easing/React re-renders per `pointermove`, and respond with immediate continuous delta from pixel 1 (never stay frozen until a threshold snaps 0→1). Past boundaries, apply smooth rubber-banding: `rubberband(overshoot, dim, c = 0.55) = (overshoot * dim * c) / (dim + c * Math.abs(overshoot))`.
  2. **Trigger timing by reversibility:** lightweight reversible peeks/overlays feel best triggering *whilst* swiping past a threshold; destructive or committing actions (delete, dismiss unsaved work) must wait for **gesture release** so the user can reverse mid-swipe without losing work.
  3. **Momentum projection & velocity handoff:** on release, project where momentum carries the element (`project(v, decel = 0.998) = (v / 1000) * decel / (1 - decel)`), pick the nearest valid snap point to `currentPos + project(v)`, and hand the raw release velocity straight into the settling spring.
  4. **Touch content visibility:** fingers are opaque — keep slider drags alive if the thumb drifts slightly off-axis while pressed, and surface offset previews/values above the thumb on precision controls.
  5. **Asymmetric hold gestures:** hold-to-confirm uses honest `linear` fill while held and crisp `ease-out` snap-back on early release.

## 4. Stateful Interactive Engines — Rive vs. Lottie vs. Code

| Mechanism | Strengths | Best fit | Practical caveats |
| --- | --- | --- | --- |
| **CSS / WAAPI / View Transitions** | Zero runtime cost, compositor-friendly, native route/element morphing | Everyday UI polish, press states, route crossfades, scroll-driven CSS | Limited complex physics or stateful multi-track blending |
| **Motion (`motion/react`)** | First-class React `layout`/`layoutId`, `popLayout`, velocity-seeded springs, drag | React/Next.js apps, interactive dashboards, fluid components | Keep `useMotionValue` off React render loops |
| **GSAP** | Precision multi-scene timelines, `ScrollTrigger`, `Flip`, `SplitText`, `MorphSVG` | Editorial launches, complex scroll storytelling, SVG choreography | Verify GSAP Standard License commercial terms |
| **Rive (`rive-wasm`)** | Real-time **State Machines**, **Data Binding**, skeletal/mesh rigs, WASM + WebGL2/WebGPU offscreen replay workers | Interactive brand mascots, custom tactile controls, stateful product demos, live data-driven vector UI | Runtime is MIT with zero fees; exporting `.riv` requires a Rive account and free exports play a Rive splash screen |
| **Lottie (`lottie-web` / dotLottie)** | Familiar After Effects / Lottie Creator handoff for linear vector clips | Linear promo loops, simple icons, designer-delivered clips | Weak native state logic/data binding; large JSONs tax CPU |
| **Canvas 2D / WebGL / WebGPU** | Unlimited procedural physics, particles, shaders, high-count visualizers | Creative coding, audio/data visualizers, generative experiences | Must provide accessible DOM controls and static fallback |

## 5. Multimodal Feedback, User Preferences & Mobile Web Layer

- **Optional sound/haptic coupling:** only when the product earns it, apply three rules — **Causality** (tied to the exact snap/commit), **Harmony** (triggered on the exact same frame as visual contact), and **Utility** (sparingly reserved for meaningful events, never noisy clutter).
- **Three accessibility media signals:**
  - `prefers-reduced-motion: reduce`: replace travel/bounce/parallax with crisp opacity crossfades or instant state clarity; preserve direct 1:1 pointer control and all functional feedback.
  - `prefers-reduced-transparency: reduce`: replace heavy `backdrop-filter` glass with solid/high-opacity surfaces.
  - `prefers-contrast: more`: strengthen surface separation and borders cleanly.
- **Native-feeling mobile web layer:** gate hover styles behind `@media (hover: hover) and (pointer: fine)`, clear `-webkit-tap-highlight-color: transparent` (paired with explicit `:active`), use `100dvh` for app shells/sheets and `100svh` for heroes, keep inputs `≥ 16px` on coarse pointers (never disable pinch-zoom), set `touch-action` (`manipulation`, `pan-y`, `pan-x`) and `overscroll-behavior: contain` on inner sheets, honor `env(safe-area-inset-*)`, and inspect animations at **10% speed** in DevTools before shipping.
