---
name: house-motion
description: The motion spine for landing pages — the single map of which motion skill to load for which need, the per-page motion budget, and the settled house easing convention. Load whenever a page involves animation, transitions, scroll interactions, hover physics, entrances/exits, or motion choreography, BEFORE pulling a specific technique skill. Resolves the easing-direction conflict and enforces the two-motion-worlds rule.
---

# House Motion

Motion carries most of the "premium and alive" feeling, so it is a primary design layer — but a **budgeted** one. This file is the spine: it tells you *which* source to load, *how much* motion a page gets, and settles the calls that the underlying skills disagree on. Load it before reaching for any technique skill.

## Why motion exists (delete anything that serves none of these)
1. **Hierarchy** — show what matters.
2. **Feedback** — confirm an action.
3. **Attention** — guide where to look next.
4. **Continuity** — preserve spatial relationships.
5. **Polish** — a craft signal.

"It looks cool" is not a reason on frequently-seen UI.

## The motion map — which source for which need

| Need | Load | Notes |
|---|---|---|
| Interaction **physics** — springs, gestures, momentum, rubber-banding, translucent materials | `apple-design` | The only source with real interaction math; use for drag/swipe/sheet, respond-on-pointer-down, velocity handoff |
| **Implementation craft** — clip-path reveals, WAAPI, `@starting-style`, Framer caveats, before/after review | `emil-design-eng` | The hands: how to actually build it well in code |
| **Expressive / brand motion** — emotion, personality, Disney-12 vocabulary, weight, material easing | `motion-design` | **Specialist. Load ONLY for expressive/brand-led briefs** (`MOTION_INTENSITY ≥ 7` and playful/agency). Not for product UI |
| **Audit** an existing page's motion, then plan fixes | `improve-animations` | A workflow, not a doctrine — read-only survey → prioritized plan |
| **Principles / critique** — the 12 principles, failure modes | [`lab/knowledge/motion/12-principles-of-animation.md`](../../knowledge/motion/12-principles-of-animation.md) | Grounding vocabulary; pairs with the reference `animations.md` files |
| **Per-page choreography examples** — real timings, easings, stagger, load sequences | any `references/landings/<site>/animations.md` | Best-in-class captures of how premium pages actually move |
| **Techniques (on demand)** — resident skills: `animation-on-scroll`, `cinematic-scroll` (consolidated scroll storytelling), `gsap`; catalog notes: [`word-reveal`](../../catalog/motion/word-reveal.md), [`marquee-loop`](../../catalog/motion/marquee-loop.md) | the matching skill or catalog note | Pull one only when the design calls for it (see budget) |

**Don't load the whole map.** For a normal product landing: `emil-design-eng` + this file is enough. Add `apple-design` when there's real direct manipulation; add `motion-design` only for expressive briefs.

## The two motion worlds — never both on one page
- **Component-UI motion:** Motion (formerly Framer Motion), springs, sub-300ms, interruptible. For interactions and micro-states.
- **Cinematic scroll:** GSAP + Lenis, pinning, scrub, parallax. For narrative landings.

They rarely belong together. One library per tree — never mix GSAP and Motion on the same page.

## The motion budget (per page)
Gated by `MOTION_INTENSITY` (the dial from [house-picker](../picker/SKILL.md)):

- **Meaningful entrance moments**, not a uniform reflex applied to every section — each reveal fits what it reveals.
- **Restrained hover physics** on interactive elements.
- **At most one marquee.**
- **Staggers under ~500ms** total (30–100ms per sibling).
- `MOTION_INTENSITY > 3` → **`prefers-reduced-motion` is mandatory** (crossfade or instant, content always visible).
- `MOTION_INTENSITY > 4` → **motion claimed = motion shown.** The page must actually move (hero entrance, scroll-reveal on key sections, CTA hover physics at minimum). If you can't ship clean motion in scope, **drop the dial to 3 and ship a clean static page** — never half-built motion (cut-off ScrollTriggers, jumpy enters, missing cleanups).

## The settled easing convention (house call)

These are house canon. The underlying skills mostly agree; where they don't, this wins.

- **Entrances decelerate (ease-out). Exits accelerate (ease-in).** Entrances happen while the user is watching, so they must not feel sluggish. Backed by `emil-design-eng`, `apple-design`, `animation-systems`, and our [CLAUDE.md](../../../CLAUDE.md).
- **Custom cubic-beziers only.** Built-in CSS easings are too weak; never `linear` for spatial movement. Use exponential ease-out curves (quart/quint/expo).
- **No bounce / elastic for product UI.** Overshoot is allowed **only** when the `motion-design` specialist is loaded for a deliberately playful/expressive brief.
- **Nothing appears from nothing.** Never animate from `scale(0)`; start `scale(0.95–0.98)` + opacity.
- **Pressable elements respond** — `scale(0.96–0.98)` on `:active` (never below 0.95).
- **Animate `transform` and `opacity`** for anything performance-sensitive. Premium materials — blur, `backdrop-filter`, `clip-path`, `mask`, shadow/glow — are part of the palette when they materially improve the effect and stay smooth.
- **`transform-origin` from the trigger**, not the center (modals exempt). Prefer interruptible transitions/springs over keyframes.

> **The house call.** Raphael Salaja's *12 Principles* essay recommends the *opposite* (ease-in for entrances, ease-out for exits). We reject it for interface motion; the full reasoning is in [`lab/knowledge/motion/easing-direction.md`](../../knowledge/motion/easing-direction.md).

## Output format (when asked to add motion to a page)
1. **Motion goals** — what each moment communicates (from the 5 above).
2. **Motion tokens** — durations, easing curves, offsets (8/16/24px), stagger defaults.
3. **Choreography plan** — timeline beats (hero → headline → CTA; primary moves first, secondary follows).
4. **Implementation notes** — performance + reduced-motion.
5. **A small code recipe** — CSS or GSAP/Motion for the stack.
