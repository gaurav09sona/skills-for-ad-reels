# GSAP core

Setup, tween methods, easing, and the responsive/reduced-motion
mechanism. Everything else in this skill assumes you've read this file.

## Install

```bash
npm install gsap
```

All plugins ship in the same package (`gsap/ScrollTrigger`,
`gsap/SplitText`, `gsap/Flip`, …) — no separate license or auth token is
needed for any of them.

## Tween methods

- `gsap.to(targets, vars)` — animate from the current state to `vars`.
  The default choice.
- `gsap.from(targets, vars)` — animate from `vars` to the current
  state. Good for entrances.
- `gsap.fromTo(targets, fromVars, toVars)` — explicit start and end;
  doesn't read the current value at all.
- `gsap.set(targets, vars)` — apply immediately, no animation.

Use camelCase property names (`backgroundColor`, `rotationX`, `scaleY`).

## Common vars

| Var | Notes |
|---|---|
| `duration` | Seconds, default `0.5`. |
| `ease` | String (`"power1.out"`, `"power3.inOut"`, `"back.out(1.7)"`, `"elastic.out(1, 0.3)"`, `"none"`) or a custom ease. |
| `stagger` | Number (seconds between starts) or object `{ amount, from: "center" \| "random" \| "edges" \| … }`. |
| `repeat` / `yoyo` | Number of repeats (`-1` = infinite) / alternate direction each repeat. |
| `overwrite` | `false` (default), `true` (kill all active tweens of the same targets immediately), or `"auto"` (kill only overlapping properties). |
| `onStart` / `onUpdate` / `onComplete` | Callbacks scoped to the Tween/Timeline instance. |
| `immediateRender` | Defaults to `true` for `from()`/`fromTo()`. When stacking several `from()`/`fromTo()` tweens on the *same property of the same target*, set `immediateRender: false` on the later ones so the first tween's end state isn't clobbered before it runs. |

## Transforms

Prefer GSAP's transform aliases over the raw `transform` string — they
compose in a consistent order and are the fastest path:

| Property | Meaning |
|---|---|
| `x`, `y`, `z` | translate (px by default) |
| `xPercent`, `yPercent` | translate in %, works on SVG |
| `scale`, `scaleX`, `scaleY` | scale |
| `rotation`, `rotationX`, `rotationY` | rotate (deg by default) |
| `skewX`, `skewY` | skew |
| `transformOrigin` | e.g. `"left top"`, `"50% 50%"` |

- **`autoAlpha`** — prefer over `opacity` for show/hide; at `0` it also
  sets `visibility: hidden` (no stray pointer events on invisible
  elements).
- Relative values work: `x: "+=20"`, `rotation: "-=30"`.
- `clearProps: "all"` (or a comma list) removes inline styles once a
  tween completes, so a CSS class can take over afterward.

```javascript
gsap.to(".box", { x: 100, rotation: "360_cw", duration: 1 });
gsap.to(".fade", { autoAlpha: 0, duration: 0.5, clearProps: "visibility" });
```

## Easing

Stick to documented eases unless a custom curve is required:

```
"power1.out"      // default feel, most UI motion
"power3.inOut"    // stronger curve, cross-screen transitions
"back.out(1.7)"   // slight overshoot
"elastic.out(1, 0.3)"
"none"            // linear — required for scroll-tied "fake" horizontal scroll, see scrolltrigger.md
```

`power1`–`power4` scale from gradual to steep; `.in` / `.out` / `.inOut`
select which end of the curve is eased. For a custom cubic-bezier or SVG
path curve, use `CustomEase` (see `plugins-and-utils.md`).

## Stagger

```javascript
gsap.to(".item", { y: -20, stagger: 0.1 });
gsap.to(".item", { y: -20, stagger: { amount: 0.3, from: "center" } });
```

Keep staggered groups small (see `emilkowalski-motion`'s orchestration
guidance) — a 40-item stagger reads as slow, not choreographed.

## Responsive and reduced motion — `gsap.matchMedia()`

`gsap.matchMedia()` runs setup code only while a media query matches,
and automatically reverts everything it created when the query stops
matching. Use it for breakpoints *and* for
`(prefers-reduced-motion: reduce)` so motion actually respects the
user's OS setting instead of a hand-rolled listener that's easy to
forget to clean up.

```javascript
const mm = gsap.matchMedia();

mm.add(
  {
    isDesktop: "(min-width: 800px)",
    reduceMotion: "(prefers-reduced-motion: reduce)",
  },
  (context) => {
    const { isDesktop, reduceMotion } = context.conditions;
    gsap.to(".box", {
      rotation: isDesktop ? 360 : 180,
      duration: reduceMotion ? 0 : 2,
    });
    return () => {
      /* optional cleanup when no condition matches anymore */
    };
  },
);

// later, e.g. after a user toggles a reduced-motion control in-app:
gsap.matchMediaRefresh();
```

Pass a scope (element/ref) as the third argument to `mm.add()` so
selector text inside the handler is scoped to that root, and never nest
`gsap.context()` inside `matchMedia()` — it already creates one.

## Defaults

```javascript
gsap.defaults({ duration: 0.6, ease: "power2.out" });
```

## Do not

- Animate layout-triggering properties (`width`, `height`, `top`,
  `left`) when a transform alias achieves the same result.
- Rely on `immediateRender: true` (the default) when stacking multiple
  `from()`/`fromTo()` tweens on the same property/target.
- Hand-roll a `window.matchMedia()` listener for reduced motion when
  `gsap.matchMedia()` already reverts cleanly.
- Use an undocumented/invalid ease name.
