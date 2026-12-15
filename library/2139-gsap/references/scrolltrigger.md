# ScrollTrigger

Scroll-linked animation: triggering, pinning, scrubbing, and batching.
Register the plugin once before use:

```javascript
gsap.registerPlugin(ScrollTrigger);
```

## Basic trigger

```javascript
gsap.to(".box", {
  x: 500,
  duration: 1,
  scrollTrigger: {
    trigger: ".box",
    start: "top center",  // trigger's top hits viewport center
    end: "bottom center",
    toggleActions: "play reverse play reverse", // onEnter onLeave onEnterBack onLeaveBack
  },
});
```

`start`/`end` format is `"<trigger position> <viewport position>"`
(e.g. `"top top"`, `"bottom 80%"`), a pixel offset, a relative offset
(`"+=300"`), or a function (recomputed on `ScrollTrigger.refresh()`).

## Key options

| Option | Notes |
|---|---|
| `scrub` | `true` (direct) or a number of seconds of "catch-up" lag — ties animation progress to scroll position. |
| `toggleActions` | Four actions (`play`/`pause`/`resume`/`reset`/`restart`/`complete`/`reverse`/`none`) for enter/leave/enterBack/leaveBack. Default `"play none none none"`. Don't combine with `scrub` — pick one behavior. |
| `pin` | Pins the trigger element while active. Animate a child, not the pinned element itself. |
| `scroller` | A scroll container other than the viewport. |
| `markers` | Dev-only trigger markers — remove before shipping. |
| `once` | Kill the ScrollTrigger after the first end-of-range hit. |
| `toggleClass` | Add/remove a class while active. |
| `snap` | Snap scroll to increments, an array of values, or timeline labels. |

## Scrub vs toggleActions

Use `scrub` for a "tied to scroll position" feel (parallax, a
progress-linked draw). Use `toggleActions` for discrete play/reverse on
enter/leave. They solve different problems — don't set both on the same
trigger.

## Pinning

```javascript
scrollTrigger: {
  trigger: ".section",
  start: "top top",
  end: "+=1000",
  pin: true,
  scrub: 1,
}
```

`pinSpacing` (default `true`) adds a spacer so layout doesn't collapse
once the pinned element becomes `position: fixed`.

## Batching many elements

`ScrollTrigger.batch()` creates one ScrollTrigger per target but
coalesces callbacks that fire close together — the good alternative to
IntersectionObserver for "animate everything that just entered."

```javascript
ScrollTrigger.batch(".card", {
  interval: 0.1,
  batchMax: 4,
  onEnter: (batch) => gsap.to(batch, { opacity: 1, y: 0, stagger: 0.1, overwrite: true }),
  onLeaveBack: (batch) => gsap.set(batch, { opacity: 0, y: 50, overwrite: true }),
});
```

## Timeline + ScrollTrigger

```javascript
const tl = gsap.timeline({
  scrollTrigger: { trigger: ".container", start: "top top", end: "+=2000", scrub: 1, pin: true },
});
tl.to(".a", { x: 100 }).to(".b", { y: 50 });
```

Put the ScrollTrigger config on the **timeline itself** (or a top-level
tween) — never on a child tween inside the timeline.

## Fake horizontal scroll (containerAnimation)

Pin a section, then move its content horizontally as the page scrolls
vertically. The horizontal tween **must** use `ease: "none"` or scroll
position and horizontal position drift out of sync — the single most
common mistake with this pattern.

```javascript
const scrollTween = gsap.to(".horizontal-el", {
  x: () => Math.min(0, window.innerWidth - el.scrollWidth),
  ease: "none",
  scrollTrigger: {
    trigger: ".horizontal-el",
    pin: el.parentNode,
    start: "top top",
    end: () => `+=${Math.max(0, el.scrollWidth - window.innerWidth)}`,
    scrub: true,
    invalidateOnRefresh: true,
  },
});

// Nested triggers reacting to the horizontal move reference containerAnimation:
gsap.to(".nested", {
  y: 100,
  scrollTrigger: { containerAnimation: scrollTween, trigger: ".nested-wrap", start: "left center" },
});
```

Pinning/snapping aren't available on ScrollTriggers that use
`containerAnimation`.

## Refresh and cleanup

- Call `ScrollTrigger.refresh()` after DOM/layout changes (new content,
  images, fonts) that affect trigger positions — viewport resize is
  handled automatically (debounced ~200ms).
- Kill instances that shouldn't outlive their elements:
  `ScrollTrigger.getAll().forEach(t => t.kill())`, or by id.
- In a component framework, do this inside the cleanup path — see
  `frameworks.md`.

## Do not

- Put `scrollTrigger` on a child tween inside a timeline.
- Forget `gsap.registerPlugin(ScrollTrigger)` before first use.
- Combine `scrub` and `toggleActions` on the same trigger.
- Use any ease other than `"none"` on the horizontal tween in a
  `containerAnimation` setup.
- Ship `markers: true` to production.
- Create ScrollTriggers out of page order without setting
  `refreshPriority` so they still refresh top-to-bottom.
