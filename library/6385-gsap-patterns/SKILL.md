---
name: gsap-patterns
description: GSAP animation patterns for artistic websites. House rules for ScrollTrigger, useGSAP hook, proper cleanup, scroll-linked animations, text reveals, and parallax. Use when implementing scroll animations, page transitions, or any GSAP-related work.
---

# GSAP Patterns — House Rules

GSAP is the primary animation library for scroll-driven, timeline-sequenced, and editorial web animations. These rules ensure correct, performant, and maintainable GSAP usage.

## House rules

1. **Always use `useGSAP()` hook** in React/Next.js client components — it handles cleanup automatically
2. **Always register plugins** at the component level: `gsap.registerPlugin(ScrollTrigger)`
3. **Never use `gsap.to()` / `gsap.from()` outside `useGSAP` context** in React — causes memory leaks
4. **Use `gsap.context()`** for grouping animations that share lifecycle when not using `useGSAP`
5. **Every ScrollTrigger must specify `invalidateOnRefresh: true`** for responsive behavior
6. **Use `scrub: true` or `scrub: 0.5`** for scroll-linked animations (not `scrub: false`)
7. **Prefer `pin: true` on ScrollTrigger** over CSS `position: sticky` for pinned scroll sections (avoids conflicts with GSAP's transform-based positioning). Use `sticky` for simple non-GSAP sticky headers/nav.
8. **Only animate `transform` and `opacity`** — never animate layout properties (margin, width, height, top, left)
9. **Always add reduced-motion fallback** — check `prefers-reduced-motion` and skip animations
10. **Always add mobile fallback** — simplify or disable complex scroll animations on small screens

## GSAP is free

GSAP and all plugins (ScrollTrigger, SplitText, Flip, etc.) are 100% free for commercial use since the Webflow acquisition in 2026.

## Quick reference

```tsx
"use client";
import { useRef } from "react";
import { useGSAP } from "@gsap/react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

export function AnimatedSection() {
  const container = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    gsap.from(".reveal-element", {
      y: 40,
      opacity: 0,
      duration: 0.6,
      stagger: 0.1,
      ease: "power3.out",
      scrollTrigger: {
        trigger: container.current,
        start: "top 80%",
        invalidateOnRefresh: true,
      },
    });
  }, { scope: container });

  return <div ref={container}>...</div>;
}
```

## Reference files

- [scrolltrigger.md](scrolltrigger.md) — ScrollTrigger implementation patterns
- [text-reveals.md](text-reveals.md) — Typography animation patterns
- [parallax.md](parallax.md) — Depth and parallax patterns
- [cleanup.md](cleanup.md) — Animation lifecycle management
