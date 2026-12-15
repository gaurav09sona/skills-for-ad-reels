---
name: apple-design
description: Apple design language specification — typography, color, materials/Liquid Glass, shape, depth, iconography, components, layout, motion, and motion graphics. Use when designing, building, animating, or reviewing any UI, web page, motion graphics piece, brand system, or presentation that must feel authentically Apple.
license: Reference spec for design reasoning. Apple trademarks belong to Apple Inc.
---

# Apple Design — Universal Specification

Platform-agnostic, value-level specification of Apple's design language. Written for autonomous agents: every rule is a concrete number or a decidable test, not an aesthetic impression.

## Initialization response

When invoked with no specific question, reply **only** with:

> I'm ready to apply Apple's design language with full specification across your medium — typography, color, materials, motion, shadows, iconography, and layout are all loaded.

Then stop. Wait for the user's actual request.

---

## 1. How to use this skill

```
apple-design/
├── SKILL.md                  ← you are here (router + core rules + checklists)
├── docs/                     ← 13 deep-dive specs
├── reference/                ← lookup tables, tokens, image index
└── assets/                   ← 203 reference images in 12 topic folders
```

**Routing table — load only what the task needs.**

| If the task involves… | Read | Images |
|---|---|---|
| Intent, restraint, what to cut, principle names | [docs/01-philosophy.md](docs/01-philosophy.md) | [`assets/01-foundations/`](assets/01-foundations/) |
| Fonts, sizes, weights, tracking, leading, Dynamic Type | [docs/02-typography.md](docs/02-typography.md) | [`assets/02-typography/`](assets/02-typography/) |
| Hex values, semantics, dark mode, gradients, contrast | [docs/03-color.md](docs/03-color.md) | [`assets/03-color/`](assets/03-color/) |
| Spacing, grids, margins, safe areas, alignment | [docs/04-layout-spacing.md](docs/04-layout-spacing.md) | [`assets/01-foundations/`](assets/01-foundations/) |
| Corner radii, squircles, nesting, shape language | [docs/05-shape-corners.md](docs/05-shape-corners.md) | [`assets/05-shape-depth/`](assets/05-shape-depth/) |
| Blur, translucency, vibrancy, Liquid Glass | [docs/06-materials-liquid-glass.md](docs/06-materials-liquid-glass.md) | [`assets/04-materials-glass/`](assets/04-materials-glass/) |
| Shadows, elevation, lighting model | [docs/07-shadows-lighting.md](docs/07-shadows-lighting.md) | [`assets/05-shape-depth/`](assets/05-shape-depth/) |
| Icons, glyph grids, app icons, symbol rendering modes | [docs/08-iconography.md](docs/08-iconography.md) | [`assets/06-iconography/`](assets/06-iconography/) |
| Buttons, bars, lists, sheets, alerts, toggles, fields | [docs/09-components.md](docs/09-components.md) | [`assets/07-components/`](assets/07-components/) |
| Springs, easing, interruptibility, velocity, gestures | [docs/10-motion-core.md](docs/10-motion-core.md) | [`assets/09-motion-principles/`](assets/09-motion-principles/) |
| Screen pushes, sheets, popovers, microinteractions | [docs/11-motion-transitions.md](docs/11-motion-transitions.md) | [`assets/10-motion-transitions/`](assets/10-motion-transitions/) |
| **Film/broadcast motion graphics, titles, 3D, logo reveals, styleframes** | **[docs/12-motion-graphics.md](docs/12-motion-graphics.md)** | [`assets/11-motion-graphics/`](assets/11-motion-graphics/), [`assets/12-motion-craft/`](assets/12-motion-craft/) |
| iOS / iPadOS / macOS / watchOS / visionOS specifics | [docs/13-platforms.md](docs/13-platforms.md) | [`assets/08-platforms/`](assets/08-platforms/) |
| Accessibility, reduced motion/transparency, contrast | [docs/14-accessibility.md](docs/14-accessibility.md) | [`assets/03-color/`](assets/03-color/) |
| Anti-patterns — what Apple never does | [docs/15-anti-patterns.md](docs/15-anti-patterns.md) | — |

**Reference files (load for lookups, not reading):**
- [reference/TOKENS.md](reference/TOKENS.md) — every numeric token in one table
- [reference/tokens.json](reference/tokens.json) — machine-readable token set
- [reference/tokens.css](reference/tokens.css) — drop-in CSS custom properties
- [reference/QUICK-ANSWERS.md](reference/QUICK-ANSWERS.md) — decision → answer table
- [reference/CHECKLIST.md](reference/CHECKLIST.md) — pre-ship verification
- [reference/IMAGE-INDEX.md](reference/IMAGE-INDEX.md) — all 203 images, captioned by folder

---

## 2. The core mindset (compressed)

The interface should never feel like software. It should feel like a physical object under the user's finger. Four human needs drive every decision:

1. **Safety / predictability** — nothing surprises; if something moves, its origin and destination are legible.
2. **Understanding** — current state is never ambiguous.
3. **Achievement** — the user always succeeds; errors are gentle, undo is one gesture away.
4. **Joy** — beauty and tactility are worth building for their own sake.

**Golden rule:** the interface becomes invisible. The user should perceive their own intent, not the software.

**Design is subtraction with intention.** Not minimalism as style — removal of anything that doesn't serve the goal. If a decorative element doesn't earn its place through comprehension, hierarchy, or delight, cut it.

Full treatment and the eight named principles (Purpose, Agency, Responsibility, Familiarity, Flexibility, Simplicity, Craft, Delight): [docs/01-philosophy.md](docs/01-philosophy.md).

---

## 3. The ten laws (memorize these; everything else is detail)

1. **Type hierarchy = weight + size + leading as a set**, never size alone. Body is 17pt/Regular. Tracking is size-specific: negative on large, positive on small. → [docs/02-typography.md](docs/02-typography.md)
2. **Color is semantic, never decorative.** Blue = action, green = success, red = destructive, orange = warning. Mostly neutral grays; one accent. → [docs/03-color.md](docs/03-color.md)
3. **Everything spaces on a 4/8pt rhythm.** 16pt is the default padding. Touch targets ≥ 44×44pt. → [docs/04-layout-spacing.md](docs/04-layout-spacing.md)
4. **Corners are continuous curves (squircles), from a fixed scale, concentric when nested.** → [docs/05-shape-corners.md](docs/05-shape-corners.md)
5. **Depth comes from material and light, not borders.** Translucency + blur + a hairline top highlight. Opacity scales with importance. → [docs/06-materials-liquid-glass.md](docs/06-materials-liquid-glass.md)
6. **One overhead light source.** Top edges catch light, shadows fall downward, soft and low-opacity. → [docs/07-shadows-lighting.md](docs/07-shadows-lighting.md)
7. **Springs, not curves — damping 1.0 by default, 0.8 only when momentum was involved.** → [docs/10-motion-core.md](docs/10-motion-core.md)
8. **All motion is interruptible and velocity-aware.** Read live on-screen position on interrupt; never lock input. → [docs/10-motion-core.md](docs/10-motion-core.md)
9. **Spatial consistency.** Things exit the way they entered; overlays grow from their trigger. → [docs/11-motion-transitions.md](docs/11-motion-transitions.md)
10. **Feedback fires on press-down, never on release.** Latency is the whole game. → [docs/10-motion-core.md](docs/10-motion-core.md)

---

## 4. Instant-answer table

| Question | Answer |
|---|---|
| Default spring | Damping 1.0, Response 0.3–0.4 |
| Momentum spring | Damping 0.8, Response 0.3–0.4 |
| Signature push curve | `cubic-bezier(0.32, 0.72, 0, 1)` |
| Mirror pop curve | `cubic-bezier(0, 0, 0.68, 0.32)` |
| Body text | SF Pro Text, 17pt, Regular, 0 tracking, ~1.29 leading |
| Large title | 34pt, Regular, −0.02em, ~1.04 leading |
| Accent blue | `#007AFF` light / `#409CFF` dark |
| Grouped background | `#F2F2F7` light / `#1C1C1E` dark |
| Card surface | `#FFFFFF` light / `#2C2C2E` dark |
| Default padding | 16pt all sides |
| Card radius | 14–16pt · Button 10–12pt · Sheet top 24pt+ |
| Card shadow | Y 2–4pt, blur 8–16pt, black 8–12% |
| Nav bar material | blur 30–40px, saturate 180%, white 50% (light) |
| Min touch target | 44 × 44pt |
| Animatable props | `transform`, `opacity`, `filter` — nothing else |
| Reduced motion | Slides/springs → opacity cross-fade, 150–200ms |

Extended version: [reference/QUICK-ANSWERS.md](reference/QUICK-ANSWERS.md).

---

## 5. Motion graphics — read this before any animated piece

Motion graphics (title sequences, product reveals, explainer film, logo animation, broadcast, keynote-style presentation) is **not** UI animation with a longer duration. It obeys a separate, equally strict spec:

- **UI motion** is reactive, interruptible, gesture-owned, 0.15–0.4s, spring-driven.
- **Motion graphics** is authored, linear, camera-owned, 0.4–2.0s per beat, curve-driven, and edited to a timeline with a rhythm.

Both share Apple's physics intuition — nothing linear, nothing arbitrary, weight implied by every move — but the parameter sets differ. The full treatment, with 60 reference images covering title sequences, kinetic type, logo reveals, 3D/glass product renders, gradient and particle systems, liquid morphs, data-viz animation, styleframe process, camera language, and delivery specs, is in:

**→ [docs/12-motion-graphics.md](docs/12-motion-graphics.md)**

Supporting reference imagery: [`assets/11-motion-graphics/`](assets/11-motion-graphics/) (46 images) and [`assets/12-motion-craft/`](assets/12-motion-craft/) (15 images), plus the shared principles library in [`assets/09-motion-principles/`](assets/09-motion-principles/) (21 images).

---

## 6. Standard working procedure

1. **Identify the medium** — UI, web, motion graphics, print/brand, presentation. Load the matching docs from §1.
2. **Pull tokens, don't invent values.** Everything comes from [reference/tokens.json](reference/tokens.json) or the doc tables.
3. **Design visuals and motion together** from the first sketch. Motion is not a layer applied afterwards.
4. **Prototype interactively** where possible. A touchable prototype reveals timing and gesture conflicts a static mock cannot.
5. **Review motion slowed down** — 25% speed or frame-by-frame. Uneven spacing and bad overshoot are invisible at full speed.
6. **Test against real content** — long strings, messy photos, dense data. Glass and shadow behave differently over real material.
7. **Run [reference/CHECKLIST.md](reference/CHECKLIST.md)** before declaring anything done.
8. **Scan [docs/15-anti-patterns.md](docs/15-anti-patterns.md)** — a single anti-pattern breaks the illusion faster than ten correct details build it.

---

## 7. Self-audit — the four questions

Before shipping, answer these honestly:

1. **Does every element earn its place?** Remove it — is comprehension or task completion harmed? If no, it stays removed.
2. **Is every number defensible?** Point at any spacing, radius, duration, or opacity and name why it's that value. "It looked right" is not an answer; "16pt, the standard card inset" is.
3. **Would this survive slow motion?** Play the animation at quarter speed. Jitter, pops, and mistimed pairs must not appear.
4. **Does it feel like a computer?** If yes, it has failed. It should feel like an object.
