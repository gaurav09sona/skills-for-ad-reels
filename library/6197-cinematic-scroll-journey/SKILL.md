---
name: cinematic-scroll-journey
description: Use when building an immersive scroll-based website from a macro video, brand brief, or engineering journey concept. Triggers on requests like "make an immersive scroll website", "video scroll experience", "cinematic product showcase", "scroll-scrubbed video website", or "build a scroll journey from this video".
---

# 🎬 Cinematic Scroll Journey

## Overview

An authoritative, full-stack design & engineering protocol for building world-class immersive scroll-scrubbed websites from macro video footage or technical brand narratives. This skill integrates high-performance animation physics (**Lenis.js**, **GSAP ScrollTrigger**, and **Framer Motion**) with luxury editorial UI aesthetics, delivering zero-lag video scrubbing and engaging multi-stage user journeys.

**Core Principle:** *Scroll position = Video timestamp.* As the user progresses down the page, each pixel of vertical delta decodes the corresponding video frame in real-time while choreographing floating callout cards, kinetic velocity marquees, asymmetric parallax image galleries, and a fixed bottom footer that reveals seamlessly from underneath the primary view.

---

## Phase 0 — Interactive Requirements Gathering & Discovery

Before drafting code or scaffolding components, invoke an interactive dialogue or check provided materials for the following foundational targets:

| Requirement Element | Target Guidance |
|---|---|
| **Video Asset** | Must be placed in `/public/video/`. Verify if it is an All-Intra MP4 (`keyint=1`). If standard H.264, execute the bundled conversion script in `scripts/convert-video.sh`. |
| **Brand Identity** | Name, tagline, and core industry (e.g., Autonomous Aviation, Deep Sea Exploration, Quantum Supercomputing, Hypercar Engineering, Swiss Horology). |
| **Visual Persona** | 3–5 structural adjectives defining tone (e.g., *sleek aerodynamic stealth, ice-cold high-altitude atmosphere, dark brutalist metal*). |
| **Color System** | Primary background (`--bg-base`), elevated card tone (`--bg-deep`), text contrast (`--text-warm`), and a commanding signature accent color (`--accent`, default: `#D4AF37` gold or `#38bdf8` ice blue). |
| **4 Gallery Specs** | Descriptive filenames located in `/public/images/` with corresponding technical specifications and architectural narratives. |
| **Scene Chapters** | 4 structured scroll stages mapping 0% to 100% of the video duration with precise floating annotation cards. |
| **Concierge Contact** | Email destination or interactive lead endpoint for the footer reveal curtain. |

> **Action Required for No-Video Scenarios:** If the user presents a brand concept without existing footage, immediately invoke **Phase 0B (AI Video Prompt Synthesis)** and output a complete, publication-ready prompt before implementation.

---

## Phase 0B — AI Video Prompt Synthesis Framework

When synthesizing AI macro journey video prompts for state-of-the-art generative models (**Sora, Runway Gen-4, Kling 1.6, Luma Ray 2, Veo 2**), enforce the following architectural formula:

```
[Duration] continuous macro camera sequence. 
[0.0s - X.0s | Opening Shot]: Extreme macro close-up tracking across [KEY MATERIAL/TEXTURE] with dynamic interactive elements ([water condensation, heat shimmer, cryo vapor, light refractions]).
[X.0s - Y.0s | Internal Penetration]: Camera swoops inward through [NARROW MECHANICAL/STRUCTURE DUCT OR TRANSITION] alongside visible physical fluid dynamics ([ice-blue vapor trails, plasma ionization, plankton currents]).
[Y.0s - Z.0s | Sensor / Mechanical Passage]: Camera glides across [ANTI-REFLECTIVE OPTICAL COATING / MICRO-GEAR ASSEMBLY / SUPERCONDUCTING LOOP] pulsing with energy or light.
[Z.0s - 8.0s | Hero Reveal & Elevation]: Camera exits via [SLOT / HINGE / HOLE] pulling back smoothly into open space to reveal a dramatic wide shot of the full [SUBJECT / DRONE / HYPERCAR / TURBINE / WATCH] operational against an epic ambient environment ([sunset stratosphere, deep blue coastal shelf, mountain pass]).
Photorealistic, physically accurate materials, strong forward parallax, seamless single continuous motion, no cuts, restrained natural color grading, documentary cinematography, ultra-wide cinematic aspect ratio.
```

> **📚 Full Reference Library:** Inspect `references/video-prompts.md` for proven industry-specific templates across Aerospace, Sub-sea Infrastructure, Hypercars, Quantum Hardware, Biotechnology, and Precision Watchmaking.

---

## Phase 1 — Project Scaffold & Tooling Integration

Initialize a modern Vite + React + TypeScript workspace with essential animation libraries:

```bash
# Initialize high-performance Vite SPA
npx create-vite-app@latest . -- --template react-ts
npm install lenis gsap framer-motion lucide-react clsx tailwind-merge @types/gsap
```

### Video Codec Optimization (Critical for Zero-Lag Scrubbing)
Standard compressed H.264/H.265 files utilize predictive P-frames and bidirectional B-frames. When browsers attempt programmatic timeline scrubbing (`video.currentTime = scrollRatio`), decoding must traverse backwards to find the nearest I-frame (keyframe). This causes severe rendering freezes and black video blanks. 

**Execute All-Intra keyframe injection via FFmpeg:**
```bash
# Convert any input video to zero-lag All-Intra MP4 (every frame is a keyframe)
ffmpeg -i raw-video.mp4 \
  -vcodec libx264 -x264-params "keyint=1:scenecut=0:bframes=0" \
  -crf 18 -preset slow -acodec copy \
  public/video/scrub.mp4

# Extract exact zero-second poster thumbnail for Preloader buffering
ffmpeg -i public/video/scrub.mp4 -ss 00:00:00 -frames:v 1 -q:v 2 public/video/poster.jpg
```
*(Alternatively, execute `./scripts/convert-video.sh input.mp4 public/video/scrub.mp4` directly).*

---

## Phase 2 — Architectural Layout & Directory Schema

Structure components cleanly to segregate animation engines from UI presentation layers:

```
public/
  video/
    scrub.mp4             ← All-Intra zero-lag video
    poster.jpg            ← Initial loading frame
  images/
    [brand-assets.png]    ← High-res editorial visuals
src/
  components/
    Preloader.tsx         ← Telemetry boot sequence counter with PointerLock overlay
    HeroScroller.tsx      ← 380vh scroll-to-timestamp engine + floating glass annotations
    VelocityMarquee.tsx   ← Kinetic scroll-driven kinetic typography loops
    AsymmetricGallery.tsx ← Masonry layout with clip-path dynamic polygon reveals
    NarrativeSection.tsx  ← Scrollytelling editorial crossfader (sticky media + scrolling text)
    FooterCurtain.tsx     ← Reveal-from-underneath fixed footer layout
    CustomCursor.tsx      ← RAF-synchronized magnetic interactive indicator
    MagneticButton.tsx    ← Spring physics hover button
    TextScramble.tsx      ← Hover-triggered cryptographic character decode effect
  hooks/
    useSmoothScroll.ts    ← Unified Lenis + GSAP ScrollTrigger ticker synchronizer
  App.tsx                 ← Navigation anchoring, state management, audio toggle
  index.css               ← Tailormade editorial design system tokens & glass aesthetics
  main.tsx
```

---

## Phase 3 — Core Smooth Scroll Engine (useSmoothScroll)

When wiring Lenis to GSAP ScrollTrigger, abide by strict lifecycle laws to prevent synchronization stutter or anchor misfires:

```typescript
import { useRef, useEffect } from 'react';
import Lenis from 'lenis';
import gsap from 'gsap';
import ScrollTrigger from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

export function useSmoothScroll() {
  const lenisRef = useRef<Lenis | null>(null);

  useEffect(() => {
    // 1. Force manual scroll restoration to prevent browser anchor jumping on reload
    if ('scrollRestoration' in window.history) {
      window.history.scrollRestoration = 'manual';
    }
    window.scrollTo(0, 0);

    // 2. Initialize Lenis with smooth luxury damping
    const lenis = new Lenis({
      duration: 1.4,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
      lerp: 0.1,
    });
    lenisRef.current = lenis;

    // 3. Bind Lenis scroll ticker directly to GSAP ScrollTrigger evaluation
    lenis.on('scroll', () => ScrollTrigger.update());

    // 4. Hook GSAP ticker to drive Lenis RAF for absolute frame synchronization
    const tick = (time: number) => lenis.raf(time * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0, 0); // Disable lag smoothing to prevent visual skipping

    return () => {
      gsap.ticker.remove(tick);
      lenis.destroy();
    };
  }, []);

  return { lenisRef };
}
```

> **📚 Architecture Dive:** See `references/scroll-engine-architecture.md` for full explanation of ticker loops, mobile touch optimization, and why canvas frame sequence drawing can serve as an alternative to `<video>` elements.

---

## Phase 4 — Hero Video Scrubber & Annotation Matrix

The hero section establishes a massive scroll canvas (`h-[380vh]`) containing a sticky inner screen frame (`sticky top-0 h-screen w-full`). The ratio of vertical travel across this 380vh container corresponds linearly to `videoRef.current.currentTime / duration`.

### Scene Definitions & Annotation Triggers
Divide the total vertical domain into four thematic chapters. When scroll progress falls between an annotation's `[in, out]` window, spring-animate its floating glassmorphism card into view:

```typescript
// Sample Chapter Schema
const SCENES = [
  { in: 0.04, peak: 0.15, out: 0.27, chapter: '01 · SURFACE AERODYNAMICS', annotations: [...] },
  { in: 0.29, peak: 0.41, out: 0.52, chapter: '02 · SUPERSONIC PROPULSION', annotations: [...] },
  { in: 0.54, peak: 0.67, out: 0.77, chapter: '03 · OPTICAL SENSOR ARRAY', annotations: [...] },
  { in: 0.79, peak: 0.89, out: 0.98, chapter: '04 · STRATOSPHERIC DOMINANCE', annotations: [...] },
];
```

### Full Journey Auto-Scroll Integration ("Begin Aerial Journey" Button)
When the primary call-to-action button is pressed, smoothly transport the user across the entire 380vh duration over an 8-second cinematic timeline so every frame of footage and annotation callout plays smoothly without skipping:

```typescript
const handleInitiateJourney = () => {
  const heroEl = document.getElementById('hero-scroller');
  if (heroEl && lenisRef.current) {
    // Scroll precisely to the final pixel before leaving the hero container
    const target = heroEl.offsetTop + heroEl.offsetHeight - window.innerHeight;
    lenisRef.current.scrollTo(target, {
      duration: 8.0, // Match 8-second macro video runtime
      easing: (t: number) => (t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t), // Smooth easeInOutQuad
    });
  }
};
```

---

## Phase 5 — Editorial Section Ecosystem

### 1. Velocity Marquee (`VelocityMarquee.tsx`)
Construct three infinite looping text bands moving in opposing directions. Bind speed multipliers dynamically to scroll velocity using Framer Motion's `useScroll` and `useSpring`. Apply open-stroke typography (`text-outline`) on outer bands and solid signature accent fills on the center band.

### 2. Asymmetric Masonry Gallery (`AsymmetricGallery.tsx`)
A dual-column editorial layout. The left column operates on an upward scroll parallax (`y: [-80, 80]`), while the right column counter-shifts downwards (`y: [60, -60]`).
* **Critical Responsive Law:** On mobile devices (<768px), disable Y-axis parallax completely (`isMobile ? [0, 0] : [-80, 80]`) to prevent card overlaps and touch scrolling conflicts.

### 3. Scrollytelling Narrative Section (`NarrativeSection.tsx`)
* **Desktop:** Left column remains pinned (`position: sticky; top: 12vh`) featuring cross-fading imagery that transitions cleanly as the right column text chapters pass the center viewport threshold.
* **Mobile:** Unstick left container; display images directly stacked above each text chapter in linear flow to avoid element occlusion.
* Apply mask-bottom polygon reveals to text headlines with 0.1s staggering.

### 4. Reveal-from-Underneath Fixed Footer Curtain (`FooterCurtain.tsx`)
The footer sits beneath all interactive elements (`position: fixed; bottom: 0; z-index: 0`).
* To expose it seamlessly, assign `margin-bottom` to the parent wrapping `<main>` element matching the exact pixel height of the footer container (e.g., `<main className="relative z-10 bg-[var(--bg-base)] mb-[470px]">` with `<footer className="h-[470px]">`).
* **Fixed Footer Anchor Navigation Law:** Since `position: fixed` elements reside outside document scroll math, navigation links targeting the footer MUST execute:
  ```typescript
  const scrollToFooter = () => {
    lenisRef.current?.scrollTo(document.body.scrollHeight, { duration: 1.4 });
  };
  ```

---

## Phase 6 — Telemetry Preloader & Layout Recalibration

When loading heavy media components, present a cinematic boot interface displaying escalating telemetry readouts (*"INITIALIZING ENGINE → BUFFERING VIDEO KEYFRAMES → CALIBRATING SCROLL INERTIA → READY"*).

```typescript
// Inside Preloader exit sequence:
useEffect(() => {
  if (progress === 100) {
    // 1. Unblock document overflow
    document.body.style.overflow = 'auto';
    
    // 2. FORCE GSAP TO RECALCULATE PIN HEIGHTS AFTER DOM ATTACHMENT
    setTimeout(() => {
      ScrollTrigger.refresh(true);
    }, 200);
  }
}, [progress]);
```
> **Critical Memory Loop Trap:** Never place completion callbacks directly inside `useEffect` dependencies without stable `useRef` wrapping, otherwise progress counter interval timers will repeatedly unmount and reset to 0%.

---

## 🚫 Iron-Clad Architectural Commandments (What Never To Do)

1. **NEVER add `overflow: hidden`, `overflow-x: hidden`, or `overflow: clip` directly to `<main>` or parent wrappers of sticky elements.** Doing so immediately truncates the viewport boundary in CSS spec, destroying `position: sticky` behavior across the entire site. Use `overflow-x: clip` exclusively on the root `body` or specific atomic section blocks.
2. **NEVER navigate to a fixed footer via `#footer-id`.** Fixed elements yield `offsetTop = 0` or unpredictable viewport deltas. Always calculate bottom target via `document.body.scrollHeight`.
3. **NEVER use standard H.264 P-frame videos for scroll scrubbing.** If scrubbing lags or cuts to black on fast scroll, immediately re-encode with FFmpeg All-Intra (`-x264-params keyint=1`).
4. **NEVER ignore responsive touch viewports.** Mobile phones operating below 768px must have vertical translate parallax offsets disabled in gallery grids and scrollytelling image pins uncoupled into inline document order.
5. **NEVER leave placeholder content in production.** All image references must be wired to generated editorial artifacts in `/public/images/` and typographic copy must be thoroughly tailored to the brand persona.
6. **NEVER combine Framer Motion `whileInView` clipPath reveals with negative translateY parallax on masonry grids.** When an element is parallaxed upward (e.g. `y: [-80, 80]`) while Lenis inertia is operating, Framer Motion's IntersectionObserver can miscalculate container thresholds and leave the clip-path stuck at `polygon(0 0, 100% 0, 100% 0, 0 0)` (0 height). Allow the parallax engine and luxury hover states to drive visual elegance without clipping element dimensions.

---

## 📚 Deep-Dive Reference Manuals

For advanced modifications, consult the detailed documentation inside the `references/` directory:
- `references/video-prompts.md` — Complete generative AI macro prompt frameworks, physical rendering parameters, and model comparisons.
- `references/aeris-vapor-example.md` — Complete reference implementation detailing state configurations, copy lines, and data schemas for an aerospace drone brand.
- `references/scroll-engine-architecture.md` — Advanced physics of Lenis frame interpolation, canvas image sequence alternatives, and performance diagnostic procedures.
- `references/ui-ux-design-tokens.md` — Curated color palette formulas, typographic scale definitions, grain texture SVG generators, and Framer Motion spring constants.
- `examples/` — Production-ready, copy-paste starter templates for components and hooks.
- `scripts/convert-video.sh` — Automated executable bash utility for high-precision all-intra video transformation and optimization.
