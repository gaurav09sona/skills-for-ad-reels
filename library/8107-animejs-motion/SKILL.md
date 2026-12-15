---
name: animejs-motion
description: Build polished TypeScript-first frontend motion with Anime.js. Use when the user asks for anime.js, advanced or crazy web animations, kinetic UI, timeline choreography, staggered effects, scroll-triggered motion, SVG morphing/drawing/motion paths, draggable/spring interactions, loaders, page transitions, or animation-heavy React/Next.js/TypeScript/JavaScript work.
---

# Anime.js Motion

Use Anime.js for choreographed, multi-element, SVG, scroll-linked, draggable, and timeline-based web animation. Use CSS transitions for simple hover/focus states unless Anime.js is already coordinating the surrounding sequence.

## Workflow

1. Inspect the app stack and existing animation patterns before adding dependencies.
2. If Anime.js is missing and the project uses npm, install `animejs`.
3. Prefer TypeScript and `.tsx` examples in React/Next.js projects. Match the repo's existing type strictness.
4. Scope selectors to component refs or local roots. Avoid broad global selectors.
5. Prefer transforms and opacity. Avoid animating layout-heavy properties unless the visual effect needs it.
6. Respect `prefers-reduced-motion`; shorten, simplify, or disable nonessential motion.
7. Clean up animations on unmount with `revert()`, `cancel()`, or scoped cleanup.
8. Verify in the browser when practical, especially for scroll, canvas/SVG, and responsive motion.

## Choosing Features

- Use `animate()` for focused element, CSS property, transform, attribute, and object-value animation.
- Use `createTimeline()` when multiple animations need precise ordering, overlap, callbacks, or shared playback.
- Use `stagger()` for grids, lists, text, repeated cards, nav items, and reveal waves.
- Use scroll observers for scroll-triggered or scroll-synchronized motion.
- Use SVG utilities for line drawing, shape morphing, and motion paths.
- Use draggable and springs for direct manipulation, snap, flick, throw, and playful UI controls.
- Use scopes/media queries for responsive animation behavior.

## React And Next.js

- Put Anime.js code in client components.
- Initialize inside `useEffect` or `useLayoutEffect` after refs exist.
- Type DOM refs precisely, such as `useRef<HTMLDivElement | null>(null)`.
- Store root refs and target refs instead of querying the whole document.
- Return cleanup from the effect.
- Use the package's exported types when available. If a returned Anime.js handle lacks a convenient exported type, infer it locally with `ReturnType<typeof fn>` instead of using `any`.
- Avoid animation state fighting React state; let React own semantic state and Anime.js own transient visual interpolation.

## Motion Taste

Aim for motion that feels bold but intentional: layered timing, crisp easing, responsive interruption, and readable hierarchy. For "crazy" animations, combine two or three techniques rather than everything at once, such as stagger + SVG draw + spring release.

Keep interaction usable: animations should clarify state, reveal structure, or add delight without blocking primary tasks.

## References

Read `references/patterns.md` when implementing concrete Anime.js code, especially for React setup, timelines, stagger, scroll, SVG, draggable, cleanup, and reduced-motion patterns.
