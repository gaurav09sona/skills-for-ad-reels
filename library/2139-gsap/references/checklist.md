# GSAP self-check

Run before calling GSAP work done.

## P0 — must pass

- [ ] **Every plugin used is registered** with `gsap.registerPlugin()`
  before first use.
- [ ] **ScrollTrigger config sits on a top-level tween/timeline**, never
  on a child tween nested inside a timeline.
- [ ] **Animated properties are transform/opacity-based**
  (`x`/`y`/`scale`/`rotation`/`autoAlpha`), not `top`/`left`/`width`/
  `height`.
- [ ] **Reduced motion is handled via `gsap.matchMedia()`**, not a
  hand-rolled listener, for anything beyond a trivial fade.
- [ ] **Component-framework code reverts on unmount** — `useGSAP()`'s
  automatic cleanup, or `gsap.context()` + `ctx.revert()` in the effect
  return.
- [ ] **`markers: true` and other dev-only ScrollTrigger config are
  removed** before shipping.

## P1 — should pass

- [ ] **Timelines use `defaults`** instead of repeating `duration`/`ease`
  on every child tween.
- [ ] **Long/duplicate sequences use labels**, not hardcoded absolute
  times, once there are more than two or three beats.
- [ ] **Frequently-updated values use `gsap.quickTo()`**, not a fresh
  tween per pointer/scroll tick.
- [ ] **`ScrollTrigger.refresh()` is called after layout-affecting async
  content changes** (images, fonts, dynamic data) — resize alone is
  already handled automatically.
- [ ] **Fake-horizontal-scroll tweens use `ease: "none"`** when driven by
  `containerAnimation`.

## Craft handoff

This checklist covers GSAP implementation correctness. Whether the
motion should exist at all, how long it should run, and what should earn
it are craft judgment calls owned by `emilkowalski-motion` — run that
skill's checklist too before calling a motion pass finished.
