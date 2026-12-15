# 11 — UI Transitions & Microinteractions

← [SKILL.md](../SKILL.md) · Images: [`assets/10-motion-transitions/`](../assets/10-motion-transitions/) (23 refs)

Reference sheets:
- [`dynamic-island-01…04`](../assets/10-motion-transitions/) — morphing container states
- [`shared-element-01…05`](../assets/10-motion-transitions/) — hero/shared-element morph sequences
- [`screen-transition-01…05`](../assets/10-motion-transitions/) — onboarding and screen-to-screen motion
- [`loading-states-01…05`](../assets/10-motion-transitions/) — skeletons vs spinners
- [`microinteraction-01…04`](../assets/10-motion-transitions/) — button, rating, selector feedback

Physics parameters come from [10 — Motion Core](10-motion-core.md).

---

## 11.1 Screen push (navigation forward)

1. Incoming screen slides in from the right edge (100% → 0% of its width).
2. Outgoing screen slides left by **~30% of screen width** — a parallax offset, not a full exit — and dims to ~80% brightness.
3. If a nav bar is present, the back-button chevron and title cross-fade.
4. Spring: **damping 1.0, response 0.35** — or `cubic-bezier(0.32, 0.72, 0, 1)` over 300–400ms.
5. Interactive back-swipe tracks the finger 1:1 from the left edge; on release, momentum decides whether it completes or returns, carrying release velocity.

## 11.2 Screen pop (navigation back)

Exact reverse. The outgoing screen slides right and off; the underlying screen slides back from −30% to 0.

Curve is the **mirror** of push: `cubic-bezier(0, 0, 0.68, 0.32)`, or identical spring parameters for symmetry.

## 11.3 Modal sheet

### Appearance
1. Sheet slides up from the bottom edge.
2. A dimming scrim fades in behind it — 0 → black at 30–40%.
3. **Background content scales to 0.96 and shifts up ~20pt** — the "pushed back" depth cue. This is what makes the sheet read as a physical layer rather than an overlay.
4. Spring: **damping 0.8, response 0.3** — a slight settle at the top of travel, natural for upward motion.
5. Top corners at 24pt+ radius.

### Dismissal
- Slides down along the same path; scrim fades out; background scales back to 1.0 and returns.
- **By flick/drag:** sheet follows the finger 1:1; on release, continues downward with release velocity, momentum-projected to the nearest detent. Spring damping 0.8, response 0.3, initial velocity = release velocity.
- **By button:** damping 1.0, response 0.3 — no bounce, because no gesture occurred.

### Between detents
Dragging between medium and large detents uses momentum projection to pick the target, then springs to it with the release velocity handed off.

## 11.4 Popover / tooltip

| Phase | Spec |
|---|---|
| Appear | Scale 0.92 → 1.0, opacity 0 → 1, `transform-origin` = the trigger element (or its nearest edge) |
| Spring | Damping 1.0, response 0.2 — snappy, immediate |
| Shadow | Fades in simultaneously |
| Dismiss | Scale 1.0 → 0.92, fade out, **same origin, same spring** |

It grows *from the button*, never from its own center. This is the anchored-origins principle made concrete.

## 11.5 Tab switch

- Content cross-fades (old out, new in) with a slight horizontal offset in the direction of the tab.
- The tab indicator (pill or underline) slides horizontally from old to new position.
- **Indicator spring:** damping 0.8, response 0.25 — a snap with slight bounce, like a physical detent.
- **Content cross-fade:** damping 1.0, response 0.2 — quick, no bounce.

The indicator and the content start on the same frame. A lagging indicator reads as broken.

## 11.6 Toggle / switch

- Knob slides side to side; spring damping 0.7–0.8, response 0.15–0.2 — quick with a tiny bounce, mimicking a physical switch.
- Track color cross-fades simultaneously (not after).
- Total visible duration: 150–200ms.

## 11.7 Button press

| Phase | Spec |
|---|---|
| Press-down | Scale → 0.96 (0.97 for large buttons), opacity → ~80%. 50–80ms, ease-out. **Fires on pointer-down, not click.** |
| Release | Spring back to scale 1.0, opacity 100%. Damping 1.0, response 0.1–0.15. |
| With navigation | The highlight releases **simultaneously** with the push transition starting — never wait for the button spring to finish |

## 11.8 Pull to refresh

1. Content follows the finger 1:1, rubber-banded past the boundary.
2. At ~60pt of pull, a refresh indicator appears and snaps into place with a slight bounce as the threshold is crossed.
3. On completion, content springs back up — damping 1.0, response 0.3.

## 11.9 Drag and release (cards, sheets, items)

**During drag:** 1:1 tracking, grab offset respected.

**On release:**
1. Compute release velocity from the last few pointer samples.
2. Project the resting point: `projected = current + (v/1000) × d/(1−d)`, d ≈ 0.998.
3. Find the nearest snap point **to the projection**.
4. Animate there — damping 0.8 (momentum present), response 0.3–0.4, initial velocity = release velocity.
5. If released with zero velocity: damping 1.0, response 0.3 — settle to the nearest snap point, no bounce.

## 11.10 Shared element / hero morph

Used when the same content object appears in two contexts (grid thumbnail → detail view).

1. Identify the source and destination frames of the shared element.
2. The element animates position, scale, and corner radius **continuously** between them — it is one object, never two cross-fading copies.
3. Surrounding content fades independently.
4. Duration 300–450ms, `cubic-bezier(0.4, 0, 0.2, 1)`, or spring damping 1.0 / response 0.4.
5. Corner radius interpolates too — a 12pt thumbnail becoming a 0pt full-bleed image must animate the radius, not cut it.

Reference: [`assets/10-motion-transitions/shared-element-*`](../assets/10-motion-transitions/).

## 11.11 Morphing containers (Dynamic Island pattern)

A container that changes size and content rather than being replaced:

- The container's shape animates — width, height, and corner radius on a spring (damping 0.85, response 0.35).
- Outgoing content fades and scales down slightly (to ~0.9) **while** the container is still moving.
- Incoming content fades and scales up from ~0.9, starting ~40% into the container's motion, not after it.
- The corner radius stays capsule-proportional throughout, so the shape always looks intentional mid-flight.

Reference: [`assets/10-motion-transitions/dynamic-island-*`](../assets/10-motion-transitions/).

## 11.12 List item entrance (stagger)

- Items animate in with a **30–50ms offset** per item.
- Each item: opacity 0 → 1 plus a small translate (8–16pt from the direction of travel). No scale, no bounce.
- Cap the stagger at ~8–10 items; beyond that, the last item arrives too late. Either animate the first 10 and show the rest immediately, or reduce the offset.

## 11.13 Loading and skeletons

| Rule | Detail |
|---|---|
| Prefer skeletons to spinners | For content with known structure |
| Zero layout shift | Skeleton dimensions must match the final content exactly |
| Shimmer | 1200–1500ms, linear, repeating — one of the few correct uses of linear easing |
| Transition to content | Cross-fade 150–200ms; do not pop |
| Spinner | Only for genuinely unknown, short durations |
| Under ~300ms | Show nothing. A loading indicator that flashes is worse than no indicator. |

## 11.14 Microinteraction catalog

The details that make it feel Apple:

| Interaction | Specification |
|---|---|
| Selection tick | Checkmark draws (stroke path) over 150ms, ease-out, with a light haptic |
| Value commit | Field background flashes accent-at-8% for 200ms then fades |
| Error shake | Horizontal translate ±8pt, 3 oscillations, 300ms total, decaying amplitude. Pair with an error haptic. Use only for genuine input rejection. |
| Number change | Digits roll or count over 150–300ms — never cut |
| Icon state change | Outline → filled morphs via path interpolation where possible, otherwise cross-fade at 120ms with a 1.05 scale pulse |
| Long-press reveal | Element scales to 1.03 with a growing shadow over 400ms as the press is held, telegraphing that something will happen |
| Swipe actions | Action buttons scale from 0.9 as they're revealed, tracking the swipe 1:1 |
| Badge appearance | Scale 0 → 1 with damping 0.6, response 0.25 — one of the rare legitimate playful springs |
| Scroll-edge effect | Nav bar material opacity ramps from 0 to full over the first 20pt of scroll — never a hard cut |

## 11.15 Transition selection table

| Situation | Transition |
|---|---|
| Going deeper into a hierarchy | Push from right |
| Coming back | Pop to right |
| A temporary task over current context | Modal sheet from bottom |
| A short list of choices from a control | Popover anchored to the trigger |
| Switching peer sections | Tab cross-fade with sliding indicator |
| The same object in a new context | Shared-element morph |
| System-level interruption | Banner from the top |
| Same container, new content | Morph the container |

---

**Prev:** [10 — Motion Core](10-motion-core.md) · **Next:** [12 — Motion Graphics](12-motion-graphics.md)
