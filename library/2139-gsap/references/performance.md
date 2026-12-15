# Performance

## Animate transform and opacity

`x`/`y`/`scale`/`rotation`/`skew` and `opacity`/`autoAlpha` stay on the
compositor and avoid layout/most paint work. Avoid `width`, `height`,
`top`, `left`, `margin`, `padding` when a transform achieves the same
visual result — they trigger layout and are the most common source of
GSAP-adjacent jank.

## `will-change`

Hint the browser to promote a layer only for elements that are actually
animating:

```css
will-change: transform;
```

Don't apply it globally "just in case" — it costs memory per element.

## Many elements

- Use **`stagger`** instead of many separate tweens with manual delays
  when the animation is identical across items.
- For long lists, animate the container once or limit staggers to
  visible items — hundreds of simultaneous tweens can cause jank
  regardless of how cheap each one is individually.
- Reuse timelines where reasonable instead of constructing a new one
  every frame or on every interaction tick.

## Frequently-updated values — `gsap.quickTo()`

For properties updated on every pointer-move or scroll tick (a
mouse-follower, a live drag readout), use `quickTo()` instead of
creating a new tween per update — it reuses one tween instance:

```javascript
const xTo = gsap.quickTo("#dot", "x", { duration: 0.4, ease: "power3" });
const yTo = gsap.quickTo("#dot", "y", { duration: 0.4, ease: "power3" });

container.addEventListener("mousemove", (e) => {
  xTo(e.pageX);
  yTo(e.pageY);
});
```

## ScrollTrigger-specific

- Pin only what's needed — `pin: true` promotes the pinned element.
- A small `scrub` value (e.g. `scrub: 1`) can smooth work during scroll;
  test on a low-end device before committing to a value.
- Call `ScrollTrigger.refresh()` only when layout actually changed
  (after content/image/font load), not on every resize — resize is
  already debounced automatically.

## Cleanup as a performance concern, not just correctness

Stray tweens and ScrollTriggers on removed/hidden elements keep doing
work every frame. Killing/reverting them on unmount (see
`frameworks.md`) isn't only about avoiding bugs — it's directly a
performance rule once a page has more than a handful of animated
components.

## Do not

- Animate `width`/`height`/`top`/`left` for movement when
  `x`/`y`/`scale` produce the same look.
- Set `will-change` on elements that aren't currently animating.
- Create hundreds of overlapping tweens/ScrollTriggers without testing
  on a throttled/low-end device.
- Leave dead tweens or ScrollTriggers running on unmounted/removed
  elements.
