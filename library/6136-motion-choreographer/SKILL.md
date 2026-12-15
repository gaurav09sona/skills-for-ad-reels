---
name: motion-choreographer
description: >-
  Choreograph scroll-driven storytelling, GSAP ScrollTrigger timelines, Lenis
  smooth scrolling, camera rigs, pointer parallax, and reduced-motion fallbacks
  for 3D web experiences. Use when designing or implementing camera motion,
  transitions, or scroll-linked animation.
license: MIT
---

# Motion Choreographer

> Adapted from [skinnye/3d-web-pack](https://github.com/skinnye/3d-web-pack) (MIT License).

Make 3D scenes and DOM typography move as one cohesive, cinematic experience.

## Operating Rules

- Pick **ONE** scroll source of truth (`lenis` driving `ScrollTrigger.update`, or Drei `<ScrollControls>`). Remove CSS `scroll-behavior: smooth`.
- Always implement a `prefers-reduced-motion: reduce` fallback (disable smooth scroll hijacking and scrub; snap or gently crossfade).
- Animate mutable refs/store values via GSAP and interpolate in `useFrame` — never `setState` on scroll or per frame.
- Clean up all GSAP contexts/timelines (`useGSAP` from `@gsap/react`) and `Lenis` instances on unmount.

## Toolkit & Patterns

- **GSAP + ScrollTrigger + `@gsap/react`**: Scrubbed timelines, pinned sections, staggered DOM/3D reveals, `useGSAP()` scoped cleanup.
- **Lenis (`lenis`)**: Synchronized with `gsap.ticker` (`gsap.ticker.lagSmoothing(0)`).
- **Camera Choreography**: Keyframed `CatmullRomCurve3` splines + damped lookAt targets (`1 - Math.pow(1 - ease, delta * 60)`).
- **Pointer Parallax**: Subtle damped camera/rig offset on pointer move; zero out gracefully on touch devices.
- **Reference Patterns**: Consult `r3f-scroll-rig` concepts for DOM-to-WebGL proxy tracking (`useTracker` / `ScrollScene`) when aligning 3D meshes to HTML layout rects.
