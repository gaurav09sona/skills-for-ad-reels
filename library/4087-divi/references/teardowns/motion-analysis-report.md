# Award-Winning Motion Analysis Report
### Deep dive on jeton.com + the 2026 Awwwards/Godly motion playbook

---

## Part 1 — jeton.com (Bürocratik) — full motion teardown

Jeton is a new-generation eWallet site by Portuguese studio **Bürocratik**, an
Awwwards **Site of the Day** (≈7.55/10). It's one of the cleanest recent examples
of "maximum motion, minimum noise." Below is the verified stack and a
section-by-section breakdown.

### The stack (confirmed by Bürocratik's case study)
- **Framework:** Vue / Nuxt.js
- **CMS:** Sanity (headless — handles 19 languages)
- **Hosting:** Vercel
- **Smooth scroll:** Lenis
- **Motion:** GSAP (general), **Rive** (scroll-indexed device animation),
  **Matter.js** (flag physics)
- **3D:** Pre-rendered in 3D Studio Max (NOT real-time WebGL/Spline) — the
  "coin/disk" brand universe is rendered out and scrubbed, which is why it stays
  razor-sharp and performant.
- **Palette:** single deep burnt-orange (#F73B20) + soft pastels; they almost
  removed black from the CSS entirely. One-color confidence is a big part of the
  "wow."

### Core motion philosophy
"Emotional scroll, minimal interaction." Animation is indexed to scroll position
(you drive it), with **no overwhelming autoplay**. Every motion reinforces a
single narrative: *one app for all your money*. This restraint is exactly why it
won — motion serves story, never decoration.

### Section-by-section

**1. Hero**
A 3D coin/disk element always in motion (the brand's core metaphor — "money never
stands still"). Custom wordmark animates; the disk loops subtly. Big confident
type on solid orange. Sets the tone: tech-forward but minimal.

**2. Storyscrolling feature sections**
As you scroll, features reveal one at a time with scroll-tied 3D loops. Pre-rendered
3D "store scenario" scenes integrate the payment flow. Pace is deliberate —
content reveals with masked text + fades, never a wall of simultaneous animation.

**3. Devices-morphing (the signature moment)** — *Rive, scroll-indexed*
A single crisp Rive animation morphs the product across **desktop → mobile →
physical card**, scrubbed to scroll. This replaces three separate explainer
sections with one continuous, retina-sharp transformation. The standout technique
of the site.

**4. Flags / multi-currency tab** — *Matter.js physics*
Country flags arranged inside a circular shape with **physics-based interaction** —
move your mouse and they react/collide like real objects. Playful, exploratory,
no instructions needed. Paired with a working **fiat conversion calculator** (live,
functional, not decorative).

**5. Multi-currencies & localization**
Clean UI screenshots (real, shot in Tokyo for the Japanese build) presented with
soft reveals. 19 languages via Sanity. Demonstrates product depth without heavy
motion.

**6. App design-system sections**
Each main app section has a custom 3D loop reinforcing the action, deliberately
avoiding the "sameness" of typical app marketing. Consistency across web + app +
web-app is part of the polish.

**7. Throughout (global layer)**
Lenis inertial smooth scroll; GSAP-driven reveals, magnetic/hover micro-interactions,
and tab transitions; one shared design system so spacing/type/motion feel unified.

### What you can steal from Jeton
- **Pre-render heavy 3D** and scrub it to scroll (Rive or image sequence) instead
  of running live WebGL — sharper + faster.
- **One signature transform** (the device morph) beats ten small animations.
- **One bold color**, almost no black, soft pastel support.
- **Physics for play** (Matter.js) on one interactive moment, not everywhere.
- **Scroll drives motion; nothing autoplays aggressively.**

---

## Part 2 — The shared "motion engine" behind award sites

Across Jeton and nearly every Awwwards/Godly motion winner, the same toolkit
recurs:

- **Lenis** (or Locomotive) smooth scroll — the #1 "premium feel" signal.
- **GSAP + ScrollTrigger** — pinning, scrubbing, timelines, SplitText kinetic type.
- **Rive / Lottie or pre-rendered image sequences** — crisp, scrubbed product
  animation.
- **Three.js / React Three Fiber** — when live 3D/WebGL is the hero (Jeton
  deliberately avoided this and pre-rendered instead).
- **Matter.js** — physics play moments.
- **Custom cursor + magnetic buttons + masked text reveals** — the universal
  micro-interaction set.

### The recurring section choreography
1. Choreographed load/intro (logo + hero reveal, one timeline).
2. Hero with a signature looping/3D element.
3. Pinned, scroll-scrubbed "storyscroll" feature sequence.
4. One physics or interactive play moment.
5. Horizontal-scroll or morph transition as the centerpiece.
6. Soft reveals for proof/specs.
7. Big kinetic CTA + magnetic footer.

---

## Part 3 — Sites similar to jeton.com (design + motion)

**Closest in spirit (bold fintech, confident color, scroll storytelling):**
- **Stripe** (stripe.com) — skewed animated gradient-mesh hero, WebGL globe,
  custom 3D device mockups. The benchmark for "technical credibility + polish."
- **Wise** (wise.com) — vibrant single-color confidence (green), playful, clear.
- **Revolut** (revolut.com) — makes complex banking feel simple; bold, animated.
- **Ramp / Mercury / Cash App** — clean fintech motion, strong type, restrained.

**Studios that produce the same caliber (browse their work for lookalikes):**
- **Bürocratik** (burocratik.com) — Jeton's makers; whole portfolio is this style.
- **Active Theory** — kinetic, WebGL-heavy, cinematic.
- **Obys Agency** — editorial, bold type, heavy scroll motion.
- **Locomotive** — smooth-scroll storytelling pioneers.
- **Unseen Studio, Resn, Cuberto, Dogstudio/Merci-Michel** — award regulars.

**Where to find fresh equivalents (filter by motion):**
- Awwwards → Sites of the Day / Sites of the Year, filter by **GSAP**, **WebGL**,
  **3D**, **Animation**.
- Godly (godly.website) — curated, animation-forward.
- The FWA, CSS Design Awards, SiteInspire (for the cleaner end).

---

## Part 4 — How to reproduce this with AI prompts

Map the Jeton playbook onto your motion-engine prompt:
1. **Foundation:** Lenis + GSAP/ScrollTrigger (your motion-engine.md prompt).
2. **Signature moment:** one scroll-scrubbed morph — use a Rive file or an image
   sequence scrubbed with ScrollTrigger, rather than live WebGL.
3. **Play moment:** one Matter.js physics interaction (e.g., the flags/coins).
4. **Art direction:** one bold color, almost no black, soft pastel support, huge
   confident type.
5. **Restraint rule:** "scroll drives all motion; nothing autoplays aggressively;
   reveal one idea at a time."

Prompt seed to paste:
```
Rebuild the hero + feature flow in the style of jeton.com (Bürocratik): one bold
single-color palette (burnt orange, almost no black), Lenis smooth scroll, GSAP
ScrollTrigger reveals, ONE signature scroll-scrubbed product morph
(desktop→mobile→card) using an image sequence or Rive, and ONE physics play
moment (Matter.js) for an interactive element. Emotional, restrained scroll —
reveal one idea at a time, no aggressive autoplay. Masked line-by-line headline
reveals, magnetic buttons, custom cursor.
```

---

### Sources
- Bürocratik case study (Awwwards): awwwards.com/case-study-jeton-by-burocratik.html
- Jeton SOTD page: awwwards.com/sites/jeton
- Bürocratik: burocratik.com/work/jeton
- Awwwards Sites of the Year / WebGL / GSAP collections
- Godly: godly.website
