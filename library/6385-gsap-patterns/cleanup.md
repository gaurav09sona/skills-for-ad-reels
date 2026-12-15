# Animation Lifecycle Management

Proper cleanup prevents memory leaks, ghost animations, and layout corruption on navigation.

## 1. `useGSAP()` hook (preferred)

The `useGSAP` hook from `@gsap/react` is the standard way to manage GSAP in React.

```tsx
"use client";
import { useRef } from "react";
import { useGSAP } from "@gsap/react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

export function Section() {
  const containerRef = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    // All animations created here are auto-cleaned on unmount
    gsap.from(".element", {
      y: 40,
      opacity: 0,
      scrollTrigger: {
        trigger: ".element",
        start: "top 80%",
        invalidateOnRefresh: true,
      },
    });
  }, {
    scope: containerRef,  // scopes all selectors to this container
    dependencies: [],     // re-run when deps change (like useEffect)
  });

  return <div ref={containerRef}>...</div>;
}
```

**Key:** `scope` limits all string selectors (`.element`) to descendants of the container. This prevents cross-component selector collisions.

## 2. `gsap.context()` for manual cleanup

When not using `useGSAP` (vanilla JS, Astro, SvelteKit):

```tsx
useEffect(() => {
  const ctx = gsap.context(() => {
    // animations here
    gsap.from(".item", { y: 30, opacity: 0 });
  }, containerRef.current);

  return () => ctx.revert(); // kills all animations and ScrollTriggers
}, []);
```

## 3. Handling Next.js route changes

Next.js App Router preserves layout components across routes. Animations in page-level components get cleaned by `useGSAP`, but layout-level animations need care:

```tsx
// In a layout component
const pathname = usePathname();

useGSAP(() => {
  // Layout-level animations that should refresh on route change
  ScrollTrigger.refresh();
}, { dependencies: [pathname] });
```

## 4. ScrollTrigger refresh on resize

ScrollTrigger caches element positions. Window resize can invalidate them:

```tsx
useGSAP(() => {
  // Your animations...

  // Debounced refresh on resize
  let resizeTimer: NodeJS.Timeout;
  const handleResize = () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => ScrollTrigger.refresh(), 200);
  };
  window.addEventListener("resize", handleResize);
  return () => window.removeEventListener("resize", handleResize);
}, { scope: containerRef });
```

**Note:** `invalidateOnRefresh: true` on individual ScrollTriggers handles most cases. Manual refresh is for edge cases (dynamic content, font loading, images loading).

## 5. Lenis integration

When using Lenis for smooth scrolling with GSAP:

```tsx
useEffect(() => {
  const lenis = new Lenis();

  // Connect Lenis to GSAP's ticker for synchronized updates
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((time) => lenis.raf(time * 1000));
  gsap.ticker.lagSmoothing(0);

  return () => {
    lenis.destroy();
    gsap.ticker.remove(lenis.raf);
  };
}, []);
```

**Pause Lenis during modals/overlays:**
```tsx
// When modal opens
lenis.stop();
// When modal closes
lenis.start();
```

## 6. Reduced motion detection

```tsx
useGSAP(() => {
  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (prefersReducedMotion) {
    // Set elements to final state without animation
    gsap.set(".animated-element", { opacity: 1, y: 0 });
    return; // Skip all animations
  }

  // Normal animations here...
}, { scope: containerRef });
```

## Common mistakes to avoid

- **Creating animations outside `useGSAP`** — causes memory leaks on re-renders
- **Using `gsap.killTweensOf()` instead of context cleanup** — misses ScrollTriggers
- **Forgetting `invalidateOnRefresh: true`** — animations break on resize
- **Setting `will-change` permanently** — wastes GPU memory; only set during active animation
- **Animating before fonts/images load** — positions are wrong; use `ScrollTrigger.refresh()` after load
- **Multiple ScrollTrigger instances on the same element** — use a single timeline with one ScrollTrigger instead
