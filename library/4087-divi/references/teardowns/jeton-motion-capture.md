# Jeton.com — Full Frame-by-Frame Motion Capture
### Detailed motion reconstruction of every animated section + a reproduction prompt

> **Method note:** Jeton was built by Bürocratik with Vue/Nuxt, **Lenis** (smooth
> scroll), **GSAP** (general motion), **Rive** (scroll-indexed device animation),
> **Matter.js** (flag physics), and **pre-rendered 3D** (3D Studio Max image
> sequences scrubbed to scroll — not live WebGL). The exact internal keyframe
> values are not public, so the timings/easings below are a precise, faithful
> reconstruction of the observed behavior — accurate enough to rebuild it 1:1.
>
> Notation: `t` = seconds, `→` = animates to, `ease` = GSAP ease,
> "scrub" = tied to scroll progress (0–1), not time.

---

## 0. Global motion settings (the engine)

```
Smooth scroll:   Lenis, lerp ~0.1, duration ~1.2, wheelMultiplier ~1
Ticker:          gsap.ticker drives lenis.raf; ScrollTrigger.update on lenis scroll
Default ease:    power3.out (reveals), expo.out (emphasis), expo.inOut (transitions)
Durations:       micro 0.2s · ui 0.4s · reveal 0.6–0.9s · hero/cinematic 1.0–1.4s
Stagger:         0.06–0.10s between siblings
Color:           bg burnt-orange #F73B20 · text near-white/cream · soft pastels
                 (almost no pure black anywhere)
Reduced motion:  all scrubbing/parallax/physics disabled → final state shown
```

---

## 1. PAGE LOAD / INTRO  (timeline, ~0 – 1.6s)

| Time | Element | Motion |
|------|---------|--------|
| 0.00 | Screen | Solid orange fills viewport (no flash of white). |
| 0.00–0.40 | Preloader mark | Wordmark/coin disk scales `0.9 → 1`, opacity `0 → 1`, ease power2.out. |
| 0.30–0.70 | Coin disk | Begins its continuous slow spin (the brand's "money never stands still"). |
| 0.50–1.10 | Hero headline | Split into lines; each line masked (`overflow:hidden`), inner text `translateY(110% → 0)`, stagger 0.08s, ease expo.out. |
| 0.80–1.20 | Subhead + CTA | Fade + `y:20 → 0`, ease power3.out, after headline. |
| 0.90–1.20 | Top nav | Fade in `opacity 0 → 1`, slight `y:-10 → 0`. |
| 1.00–1.40 | Hero 3D scene | Pre-rendered coin universe eases to resting frame; subtle float begins. |

Whole intro is **one GSAP timeline** so it reads as choreographed, not random.
Skips/short-circuits on repeat visits (sessionStorage).

---

## 2. HERO — idle + scroll handoff

**Idle loop (continuous):**
- Coin disk: rotateY/rotateZ slow loop, ~12–20s per cycle, linear.
- Gentle float: `y: -6px ↔ +6px`, ~4s ease-in-out (sine), infinite.

**On first scroll (scrub 0 → 0.15):**
- Coin scales down slightly `1 → 0.85` and drifts up/out of the way.
- Headline parallax: moves up faster than scroll (`yPercent -20`, scrub).
- Background hue holds orange; next section's content begins its reveal.

---

## 3. STORYSCROLL FEATURE SEQUENCE  (scrub-driven)

The spine of the site. Each feature is revealed one at a time as a pre-rendered
3D loop is scrubbed.

**Per feature block (scrub 0 → 1 across its scroll range):**
| Progress | Motion |
|----------|--------|
| 0.00–0.15 | Section pins (ScrollTrigger pin). Heading masked-reveals line-by-line. |
| 0.15–0.70 | Pre-rendered 3D image sequence scrubs (e.g. coin assembling into a store scene / payment flow). Frame index = `Math.round(progress * (frames-1))`. |
| 0.30–0.80 | Supporting copy fades up in staggered beats as the 3D hits key poses. |
| 0.80–1.00 | Section un-pins; content lifts and fades, handing off to the next. |

Key trait: **one idea on screen at a time**, no competing autoplay. The 3D does
the talking; text is minimal and timed to the 3D's beats.

---

## 4. SIGNATURE MOMENT — DEVICE MORPH  (Rive, scroll-indexed)

The standout. A single **Rive** animation morphs the product across three states.

**Scrub 0 → 1 over a tall pinned section:**
| Progress | State | Motion |
|----------|-------|--------|
| 0.00 | **Desktop** | Web app shown on a laptop frame, crisp, centered. |
| 0.00–0.40 | Desktop → Mobile | Laptop geometry collapses/folds; UI elements re-flow and scale down; corners round; everything tweens as one Rive state machine (vector, so it stays retina-sharp). |
| 0.40 | **Mobile** | Phone with the app UI, fully formed. |
| 0.40–0.85 | Mobile → Card | Phone thins and reshapes into a physical payment card; UI condenses to card art; subtle metallic shading shifts. |
| 0.85–1.00 | **Card** settle | Card lands, micro rotation to rest, slight specular sweep. |

Because it's Rive driven by scroll progress (not time), the user "scrubs" the
transformation both directions — feels tactile and razor-sharp at any size.
Replaces three separate explainer sections with **one continuous transform**.

---

## 5. FLAGS / MULTI-CURRENCY  (Matter.js physics)

| Trigger | Motion |
|---------|--------|
| Section enters | Circular container fades/scales in; flag tokens drop in with gravity, settling inside the circle (Matter.js bodies + circular boundary). |
| Mouse move | Cursor acts as a physics body — flags are nudged, collide, jostle, and settle back. Restitution ~0.6, friction low. |
| Hover a flag | Slight scale-up + raise in z-order; label/currency appears. |
| Idle | Bodies settle to rest under gravity; tiny ambient drift. |

Paired with a **live fiat conversion calculator** — functional, not decorative:
typing a value updates the converted amount with a quick count-up/odometer tween
(ease power2.out, ~0.4s).

---

## 6. MULTI-CURRENCY / LOCALIZATION SCREENS

- Real UI screenshots (incl. Japanese, shot on location) reveal with soft
  `opacity 0 → 1` + `y:30 → 0`, stagger 0.08s, ease power3.out, once.
- Device frames get gentle scroll parallax (`yPercent -8`, scrub).
- No heavy motion here — it's a "proof/depth" beat, intentionally calmer.

---

## 7. APP DESIGN-SYSTEM SECTIONS

Each main app feature has its own **custom 3D loop** (pre-rendered) that plays/
scrubs on enter, reinforcing the action (send, exchange, pay) while avoiding the
"all app screenshots look the same" trap. Reveal pattern matches §3.

---

## 8. GLOBAL MICRO-INTERACTIONS (everywhere)

| Element | Motion |
|---------|--------|
| Custom cursor | Dot tracks 1:1; ring follows with lerp ~0.15; ring scales up + relabels over interactive items. Hidden on touch. |
| Buttons/links | Magnetic: ease toward cursor within radius (spring, stiffness ~150, damping ~15), scale `1 → 1.05`; underline draws in (`scaleX 0 → 1`, transform-origin left). |
| Nav on scroll | Condenses to a frosted pill; hides on scroll-down, reveals on scroll-up (`y:-100% ↔ 0`, ease expo.out). |
| Tabs/toggles | Active indicator slides between items (`x` tween, expo.out 0.4s); content crossfades. |
| Section reveals | Masked line reveals for headings; fade-up + stagger for bodies; once, no reverse. |
| Hover media | Subtle scale `1 → 1.03` + inner-image parallax. |

---

## 9. FOOTER / CTA

- Large kinetic CTA line (masked reveal on enter).
- Magnetic email/contact link.
- Coin motif returns (loop closes the brand story).
- Marquee or oversized type optional, accent on hover.

---

## 10. Why it wins (the rules baked into the motion)

1. **Scroll drives everything** — almost nothing autoplays aggressively.
2. **One signature transform** (device morph) > many small effects.
3. **Pre-render heavy 3D**, scrub it → retina-sharp + fast (no live-WebGL jank).
4. **One bold color**, near-zero black, soft pastels for balance.
5. **One physics play moment** (flags), not physics everywhere.
6. **Reveal one idea at a time**; copy is minimal and timed to the visuals.
7. **Reduced-motion respected** — degrades to clean final states.

---

# THE REPRODUCTION PROMPT (paste into Claude Code / Cursor)

Apply the Jeton motion language to ANY site. Tool-agnostic; defaults to GSAP +
Lenis (Framer Motion if React).

```
ROLE
You are a senior creative developer recreating the motion language of jeton.com
(by Bürocratik) on MY website. Add motion only — keep my content and layout.
Goal: "emotional, restrained scroll" where scroll drives everything and one idea
appears at a time. Award-level, retina-sharp, 60fps.

STACK
Lenis smooth scroll (lerp ~0.1) synced with GSAP ScrollTrigger. Use an IMAGE
SEQUENCE or a Rive file for any heavy 3D/product animation — scrub it to scroll,
do NOT run live WebGL. Use Matter.js for ONE physics play moment. (React: add
Framer Motion for component UI; keep GSAP for scrubbed/pinned sections.)

ART DIRECTION
One bold single-color background (default deep burnt-orange #F73B20), text in
near-white/cream, soft pastel accents, almost NO pure black. Big confident type.

GLOBAL MOTION CONFIG (one shared module)
- Easing: power3.out (reveals), expo.out (emphasis), expo.inOut (transitions);
  spring (stiffness 150, damping 15) for magnetic/hover.
- Durations: micro .2s, ui .4s, reveal .6–.9s, hero/cinematic 1.0–1.4s.
- Stagger children .06–.10s. Animate ONLY transform + opacity.
- prefers-reduced-motion: disable scrub/parallax/physics, show final states.

BUILD THESE, IN ORDER
1) INTRO TIMELINE (~1.4s, skip on repeat via sessionStorage): solid color fill →
   logo/mark scale .9→1 + fade → headline masked line reveal (translateY 110%→0,
   stagger .08, expo.out) → subhead/CTA fade-up → nav fade-in. One GSAP timeline.
2) HERO: a looping signature element (slow spin + sine float). On first scroll it
   scales down and hands off (scrub), headline parallaxes up faster than scroll.
3) STORYSCROLL: pin each feature section; reveal heading line-by-line; scrub a
   pre-rendered image sequence (frame = round(progress*(frames-1))); fade copy in
   on the visual's key beats; unpin and hand off. One idea on screen at a time.
4) SIGNATURE MORPH: one tall pinned section where a single scrubbed animation
   (Rive or image sequence) morphs a product through 3 states A→B→C (e.g.
   desktop→mobile→card), both scroll directions, razor-sharp.
5) PHYSICS PLAY: one Matter.js moment — tokens/flags/coins inside a shape that
   react to the cursor (restitution ~.6), settle under gravity; optional live
   calculator with an odometer count-up (power2.out, .4s).
6) MICRO-INTERACTIONS: custom cursor (dot 1:1 + ring lerp .15, relabels on hover),
   magnetic buttons (+ underline draw), frosted pill nav that hides down/reveals
   up, sliding tab indicators with content crossfade.
7) REVEALS EVERYWHERE: masked line reveals for headings; fade-up + stagger for
   bodies; play once; gentle image parallax + hover scale 1.03.
8) FOOTER: kinetic masked CTA, magnetic contact link, the hero motif returns.

RULES
Edit my files in place; one shared motion config (no duplicated magic numbers);
complete working code, no placeholders; fully responsive; verify 60fps
(transform/opacity only) and reduced-motion fallback.

ACCEPTANCE: smooth scroll synced; choreographed intro; scroll-driven storyscroll;
ONE signature scrubbed morph; ONE physics moment; custom cursor + magnetic +
frosted nav; one-color art direction; nothing autoplays aggressively.
List the files you'll touch and the config first, then implement.
```

### Optional one-line vibe overrides
- Cinematic/lux: "slower (1.0–1.4s), heavier masking reveals, expo easing."
- Energetic: "faster (.2–.4s), springier hovers, quicker staggers."
- Different brand: replace #F73B20 with your single bold color.

---

### Sources
Bürocratik case study (Awwwards): awwwards.com/case-study-jeton-by-burocratik.html ·
Jeton SOTD: awwwards.com/sites/jeton · Stack: Vue/Nuxt, Sanity, Vercel, Lenis,
GSAP, Rive, Matter.js (per Bürocratik).
