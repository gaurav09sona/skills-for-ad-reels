# CSS scroll-driven layers

Zero-JavaScript layered parallax using native CSS scroll-driven animations
(`view-timeline`, `animation-timeline`, `animation-range`). No GSAP, no Lenis,
no libraries.

## When to choose which mode

| Mode | Choose when | Provided by |
|---|---|---|
| **CSS layers** (this template) | Depth/drift effects from stacked images, single hero, no per-frame art | `templates/parallax-css-layers/` |
| **Canvas sequence** | The visual is a rendered video/3D sequence that must scrub frame-by-frame with scroll | `templates/parallax-vanilla/`, `templates/parallax-react/` |
| **Static experience** | Reduced motion, unsupported browsers, very low bandwidth — or the design simply doesn't need motion | Built into all templates as the fallback |

Two distinct animation techniques appear here — don't conflate them:

- **Continuously scrubbed** — the layers track scroll position exactly, in
  both directions (`animation-timeline: --hero` over the full range).
- **Scroll-triggered reveal** — the copy fades in once during a limited range
  (`animation-range: entry 10% entry 60%`) and then stays.

## Rules

1. Animate only `transform` and `opacity`.
2. Do not animate `top`/`left`/`width`/`height` or expensive `filter`s.
3. The static layout is declared outside `@supports` — unsupported browsers
   get the full readable hero with no animation. No user-agent sniffing.
4. `prefers-reduced-motion: reduce` disables all animation.
5. Headline, supporting copy, nav, and CTA are semantic DOM and work without
   any animation.

## Customizing

Replace the three `.layer-*` background gradients with your own transparent
image layers (background / middle / foreground). Farther layers should move
less — adjust the `drift-*` keyframe distances.

Follow the motion-craft rules in `references/parallax-pattern.md` when you
add or change animation: never linear easing, pair 2–3 properties per
animated element, stagger siblings (offset `animation-range` starts by a few
percent), keep depth differential (far layers drift less), and keep colors
and curves in the `:root` custom properties rather than inline.
