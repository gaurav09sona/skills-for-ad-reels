---
name: animation-principles
description: >
  Use when adding, changing, or judging any UI motion — a transition, an entrance, a hover, a
  drag, a spring, a loading state. Also use when choosing an easing curve or a duration, when
  motion feels sluggish or jumpy, when deciding whether something should animate at all, and
  whenever another skill needs an exact curve, duration, or spring config.
---

# Animation Principles

The canonical values and rules for UI motion. `reviewing-animations`, `auditing-animations`, and
`finding-animation-opportunities` all cite this file — **copy values from here, never approximate
them**.

**Core principle: the best animation is often no animation.** Motion earns its place by doing a
job. Everything below assumes that gate has already been passed.

Derived from Emil Kowalski's design engineering work — [emilkowal.ski](https://emilkowal.ski/),
[animations.dev](https://animations.dev/).

## 1. Should this animate at all?

Frequency decides, before taste does:

| How often a user sees it | Decision |
|---|---|
| **100+/day** — keyboard shortcuts, command palette, core navigation | **No animation. Ever.** |
| **Tens/day** — hover states, list navigation, frequent toggles | Remove, or reduce until nearly imperceptible |
| **Occasional** — modals, drawers, toasts, settings | Standard animation |
| **Rare / first-time** — onboarding, empty states, success | The delight budget lives here |

**Never animate a keyboard-initiated action.** Repeated hundreds of times a day, animation makes
it feel slow, delayed, and disconnected from the keypress. Raycast has no open/close animation,
and that is the correct call for something opened that often.

Then name the purpose. It must be one of: **feedback** (the interface heard you), **spatial
consistency** (where it came from, where it went), **state indication**, **preventing a jarring
change**, or **explanation** (marketing and onboarding). "It looks cool" is only admissible at
the rare/first-time tier.

## 2. Easing

| The element is… | Curve |
|---|---|
| Entering or exiting | **`ease-out`** — starts fast, feels responsive |
| Moving or morphing on screen | **`ease-in-out`** |
| Hovering, or changing colour | **`ease`** |
| In constant motion — marquee, progress | **`linear`** |
| Anything else | **`ease-out`** |

**`ease-in` on UI is always wrong.** It starts slow, which delays movement at the exact moment
the user is watching most closely. `ease-out` at 200ms *feels* faster than `ease-in` at 200ms —
same duration, different perception.

Built-in CSS easings are too weak for deliberate motion. Use strong curves as tokens:

```css
--ease-out:     cubic-bezier(0.23, 1, 0.32, 1);      /* UI entrances and exits */
--ease-in-out:  cubic-bezier(0.77, 0, 0.175, 1);     /* on-screen movement */
--ease-drawer:  cubic-bezier(0.32, 0.72, 0, 1);      /* iOS-like drawer (Ionic) */
```

Find curves at [easing.dev](https://easing.dev/) or [easings.co](https://easings.co/) rather than
hand-rolling them.

## 3. Duration

| Element | Duration |
|---|---|
| Button press feedback | 100–160ms |
| Tooltips, small popovers | 125–200ms |
| Dropdowns, selects | 150–250ms |
| Modals, drawers | 200–500ms |
| Marketing, explanatory | Can be longer |

**UI animations stay under 300ms.** A 180ms dropdown feels more responsive than a 400ms one, and
the difference is not subtle.

Speed is perception, not just fact: a faster-spinning spinner makes an identical load feel
quicker, and tooltips that open instantly after the first one make a whole toolbar feel faster.

**Asymmetric timing.** Slow where the user is deciding, fast where the system is responding. A
hold-to-confirm fills over 2s linear; the release snaps back in 200ms ease-out. Symmetric timing
on a press-and-release is a defect.

## 4. Physicality

**Never animate from `scale(0)`.** Nothing in the real world appears from nothing. Start at
`scale(0.9)`–`scale(0.97)` with `opacity: 0`.

**Popovers, dropdowns, and tooltips scale from their trigger**, not from their own centre:

```css
.popover { transform-origin: var(--transform-origin); }   /* Base UI supplies this */
```

**Modals are exempt** — they are not anchored to a trigger, so `transform-origin: center` is
correct there and is not a finding.

**Press feedback** on anything pressable: `transform: scale(0.97)` on `:active`, transitioned
over 160ms ease-out. Keep it between 0.95 and 0.98.

`translate` percentages are relative to the element's own size, so `translateY(100%)` moves an
element by exactly its own height whatever that is. Prefer them to hardcoded pixels — this is how
Sonner positions toasts and Vaul hides drawers.

## 5. Interruptibility

**CSS transitions retarget from the current value; `@keyframes` restart from zero.** Anything
triggered rapidly or reversible mid-motion — toasts stacking, toggles, drags, expand/collapse —
must use transitions or springs.

```css
.toast { transition: transform 400ms ease; }     /* interruptible */
@keyframes slideIn { … }                          /* restarts from zero — wrong here */
```

`@starting-style` animates entry with no JavaScript:

```css
.toast {
  opacity: 1; transform: translateY(0);
  transition: opacity 400ms ease, transform 400ms ease;
  @starting-style { opacity: 0; transform: translateY(100%); }
}
```

The legacy equivalent is `useEffect(() => setMounted(true), [])` plus a `data-mounted` attribute.

**In React, exit animations need `AnimatePresence` or an equivalent.** React unmounts immediately,
so the element is gone before any transition can run — an exit animation on a plain conditional
render is dead code that looks correct.

```tsx
<AnimatePresence>
  {items.map(item => (
    <motion.div key={item.id} exit={{ opacity: 0, y: -20 }}>…</motion.div>
  ))}
</AnimatePresence>
```

**The `key` must be stable and come from the data.** An index key makes the library animate out
the wrong element whenever the list reorders — the item leaves, and a different one plays its
exit.

## 6. Springs

Springs have no fixed duration — they settle from physics, and they **carry velocity through an
interruption**, which is what makes them right for gestures a user may reverse mid-motion.

```js
{ type: "spring", duration: 0.5, bounce: 0.2 }        // Apple-style — easier to reason about
{ type: "spring", mass: 1, stiffness: 100, damping: 10 }   // traditional, more control
```

Keep bounce at 0.1–0.3 and reserve it for drag-to-dismiss and playful moments. Most UI wants no
bounce at all.

Use springs for: drag with momentum, elements that should feel alive, interruptible gestures,
decorative mouse-tracking. For mouse-following, interpolate through a spring rather than binding
the value directly to the pointer — direct binding has no momentum and reads as artificial. Only
do that when the motion is decorative; on a functional chart, no motion is better.

## 7. Gestures

- **Dismiss on velocity, not distance.** `Math.abs(distance) / elapsedMs > ~0.11` dismisses; a
  quick flick should be enough without dragging past a threshold.
- **Rubber-band at boundaries.** Past the natural edge, the element moves progressively less.
  Real things slow before they stop; a hard wall reads as frozen.
- **Capture the pointer** once a drag starts, so it survives the pointer leaving the element.
- **Ignore extra touch points** after a drag begins, or switching fingers makes the element jump.

## 8. Performance

- **Animate `transform` and `opacity` only.** `width`, `height`, `margin`, `padding`, `top`,
  `left` trigger layout, paint, *and* composite every frame.
- **`transition: all` is always a finding.** It animates properties you never intended, off the
  GPU, including ones that change on a theme switch.
- **Framer Motion's `x` / `y` / `scale` shorthands are not hardware-accelerated.** They run on
  the main thread and drop frames under load; `animate={{ transform: "translateX(100px)" }}` does
  not.
- **Don't drive child transforms from a CSS variable on the parent** — it recalculates styles for
  every child. Set `transform` on the element directly.
- **CSS beats rAF under load**, because it runs off the main thread. Use CSS for predetermined
  motion, JS and springs for dynamic and gesture-driven motion. **WAAPI** gives JS control at CSS
  performance.
- Keep transition-time `filter: blur()` under 20px — heavy blur is expensive, especially in
  Safari.
- **`will-change` only for a measured first-frame stutter**, only on `transform`, `opacity`, or
  `filter`, and never `will-change: all`. It promotes a layer permanently and costs memory — used
  pre-emptively it is a pessimisation that looks like an optimisation.

## 9. Accessibility

```css
@media (prefers-reduced-motion: reduce) {
  .element { transition: opacity 200ms ease; transform: none; }
}
@media (hover: hover) and (pointer: fine) {
  .element:hover { transform: scale(1.05); }
}
```

**Reduced motion means gentler, not zero.** Keep opacity and colour transitions that aid
comprehension; drop movement and position changes. In JS, branch on `useReducedMotion()`.

**Gate hover motion**, or touch devices fire it on tap and the effect sticks.

## 10. Polish

- **Blur masks an imperfect crossfade.** When two states visibly overlap during a transition no
  amount of easing fixes, `filter: blur(2px)` during it blends them into one perceived
  transformation instead of two objects swapping.
- **Stagger group entrances** at 30–80ms per item. Longer feels slow. Stagger is decorative and
  must never block interaction.
- **`clip-path: inset(t r b l)`** is an underused animation tool — each value eats in from that
  side. Reveals (`inset(0 0 100% 0)` → `inset(0 0 0 0)`), hold-to-delete overlays, before/after
  sliders, and seamless tab colour transitions (duplicate the list, clip the active copy) all
  come from it.
- **Cohesion.** Match motion to the product's personality — a playful component can bounce, a
  dashboard stays crisp. Sonner feels right partly because its easing, timing, design, and name
  are all in harmony.

## Judging it

Motion can be mechanically correct and still feel wrong, so **feel-check rather than guess**:

- **Slow motion** — multiply the duration by 2–5×, or use the DevTools Animations panel. Watch
  for two states visibly overlapping, easing that stops abruptly, a wrong `transform-origin`, and
  coordinated properties drifting out of sync.
- **Frame by frame** for timing drift between properties.
- **Real devices** for anything gestural. Simulators do not reproduce touch feel.
- **Fresh eyes the next day.** You will see what you missed while building it.

## Non-goals

Doesn't review a diff (`reviewing-animations`), audit a codebase (`auditing-animations`), or find
missing motion (`finding-animation-opportunities`). Static polish — radii, alignment, type,
shadows — is `make-interfaces-feel-better`. Gesture physics and materials at depth are
`apple-interface-patterns`.
