# motion-scroll

A [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills) for building scroll-driven animations in React with the [Motion](https://motion.dev) library (formerly Framer Motion).

Activates whenever you ask Claude for any React scroll effect — fade-on-enter, parallax, progress bars, horizontal scroll, sticky headers, scrub-linked animations, SVG path drawing, split-text reveals, scroll-scrubbed video, and more. Also converts hand-rolled scroll code (IntersectionObserver, rAF loops, scroll listeners) to Motion.

## What's inside

- **`SKILL.md`** — The skill entrypoint. Covers the scroll-triggered vs. scroll-linked distinction, setup, decision lookup table, five canonical patterns inline, and Next.js/accessibility/performance notes.
- **`references/use-cases.md`** — Catalog of 27 real-world scroll effects, each with recommendation, code, variants, and trade-offs.
- **`references/conversion-guide.md`** — Before/after playbook for converting vanilla JS scroll code to Motion.
- **`references/api-cheatsheet.md`** — Concise syntax reference for every scroll-related Motion hook.

## Use cases covered

**Scroll-triggered** (fires on enter/leave)
1. Fade / slide in on scroll
2. Staggered list reveal
3. One-shot hero reveal
4. Lazy-load content when visible
5. Auto-play / auto-pause video
6. Counter that starts when visible
7. Section-active navigation highlight

**Scroll-linked** (continuously bound to scroll)
8. Top-of-page progress bar
9. Per-article reading progress
10. Parallax (background slower than foreground)
11. Hero image zoom on scroll
12. Horizontal scroll section
13. Pinned section with scroll-scrubbed animation
14. Image reveal via clip-path
15. Scroll-linked color / filter transitions
16. Sticky header that hides on scroll-down
17. Scroll-driven number or text morph
18. Springy smooth-scroll feel
19. Scroll progress inside a carousel or scrollable div
20. Stacking cards (deck-of-cards effect)
21. Marquee that speeds up on scroll
22. 3D tilt / rotate driven by scroll
23. SVG path drawing on scroll
24. Split-text reveal (word or character by character)
25. Scroll-scrubbed video playback
26. Scroll-driven theme transition (light → dark)
27. Multi-section orchestrated pinning

## Install

Download the packaged `.skill` file from the [releases page](../../releases) (or package it yourself from source — see below) and install it via Claude Code's skills panel.

## Build from source

```bash
# From the repo root, using the skill-creator packaging script from Anthropic's skills repo:
python -m scripts.package_skill . ./dist
```

## Scope

- **React only** (imports from `motion/react`). Vanilla JS and Vue not covered.
- **Free-tier APIs only.** Motion+ paid components (Ticker, AnimateNumber, Carousel, Cursor) are referenced as alternatives but not taught.

## License

MIT — see [LICENSE](./LICENSE).
