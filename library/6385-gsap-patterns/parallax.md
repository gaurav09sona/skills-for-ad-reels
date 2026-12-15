# Parallax Depth Patterns

Code-only parallax techniques. No image sequences or external assets required.

## 1. CSS transform parallax on scroll

Different `translateY` speeds per element as the user scrolls.

```tsx
useGSAP(() => {
  // Slow element: moves less than scroll
  gsap.to(".parallax-slow", {
    y: -100,
    ease: "none",
    scrollTrigger: {
      trigger: sectionRef.current,
      start: "top bottom",
      end: "bottom top",
      scrub: true,
      invalidateOnRefresh: true,
    },
  });

  // Fast element: moves more than scroll
  gsap.to(".parallax-fast", {
    y: -250,
    ease: "none",
    scrollTrigger: {
      trigger: sectionRef.current,
      start: "top bottom",
      end: "bottom top",
      scrub: true,
      invalidateOnRefresh: true,
    },
  });
}, { scope: sectionRef });
```

**Mobile:** Reduce parallax offsets by 50% or disable entirely.
**Reduced motion:** No parallax, static layout.

## 2. Mouse-tracking parallax

Elements shift based on cursor position, creating depth.

```tsx
useGSAP(() => {
  const layers = [
    { selector: ".depth-0", multiplier: 0.02 },  // farthest, moves least
    { selector: ".depth-1", multiplier: 0.05 },
    { selector: ".depth-2", multiplier: 0.1 },
    { selector: ".depth-3", multiplier: 0.2 },    // closest, moves most
  ];

  // Create quickTo for smooth lerped movement
  const quickTos = layers.map(layer => ({
    x: gsap.quickTo(layer.selector, "x", { duration: 0.6, ease: "power3.out" }),
    y: gsap.quickTo(layer.selector, "y", { duration: 0.6, ease: "power3.out" }),
    multiplier: layer.multiplier,
  }));

  const handleMouseMove = (e: MouseEvent) => {
    const centerX = window.innerWidth / 2;
    const centerY = window.innerHeight / 2;
    const offsetX = (e.clientX - centerX);
    const offsetY = (e.clientY - centerY);

    quickTos.forEach(({ x, y, multiplier }) => {
      x(offsetX * multiplier);
      y(offsetY * multiplier);
    });
  };

  window.addEventListener("mousemove", handleMouseMove);
  return () => window.removeEventListener("mousemove", handleMouseMove);
}, { scope: containerRef });
```

**Key:** Use `gsap.quickTo()` for lerped (smoothed) movement. Never apply raw cursor position directly — it feels jittery.

**Mobile:** Disable entirely (no hover on touch devices). Check with `@media (hover: hover)`.
**Reduced motion:** Disable parallax.

## 3. Background parallax

GPU-accelerated alternative to `background-attachment: fixed`.

```tsx
useGSAP(() => {
  gsap.to(".parallax-bg", {
    y: "-20%",
    ease: "none",
    scrollTrigger: {
      trigger: sectionRef.current,
      start: "top bottom",
      end: "bottom top",
      scrub: true,
      invalidateOnRefresh: true,
    },
  });
}, { scope: sectionRef });
```

**CSS setup:**
```css
.parallax-bg-wrapper {
  overflow: hidden;
  position: relative;
}
.parallax-bg {
  position: absolute;
  inset: -20% 0; /* Extra height for parallax range */
  background-image: url(...);
  background-size: cover;
  background-position: center;
  will-change: transform;
}
```

**Mobile:** Reduce parallax range to `-10%` or disable.
**Reduced motion:** Static background, no movement.

## 4. Layered depth composition

Stack multiple positioned elements at different scroll speeds for depth.

```tsx
useGSAP(() => {
  const layers = containerRef.current.querySelectorAll("[data-speed]");

  layers.forEach((layer) => {
    const speed = parseFloat(layer.getAttribute("data-speed") || "1");
    gsap.to(layer, {
      y: (1 - speed) * 200,
      ease: "none",
      scrollTrigger: {
        trigger: sectionRef.current,
        start: "top bottom",
        end: "bottom top",
        scrub: true,
        invalidateOnRefresh: true,
      },
    });
  });
}, { scope: sectionRef });
```

**Usage:**
```html
<div class="relative">
  <div data-speed="0.5" class="absolute ...">Background element</div>
  <div data-speed="0.8" class="absolute ...">Midground element</div>
  <div data-speed="1.0" class="relative ...">Foreground content</div>
  <div data-speed="1.3" class="absolute ...">Floating decorative element</div>
</div>
```

**`data-speed` values:** `< 1` = moves slower (appears farther). `1` = normal. `> 1` = moves faster (appears closer).

**Mobile:** Flatten all layers to `data-speed="1"` (no parallax).
**Reduced motion:** Static layout, no scroll-linked movement.

## Performance notes

- Use `will-change: transform` only during active animation, not permanently
- Prefer `translate3d()` for GPU compositing (GSAP does this by default)
- Avoid parallax on more than 5-6 elements per section (performance degrades)
- Test on low-end devices — parallax is often the first thing to cause jank
- Consider using `requestAnimationFrame` throttling for mouse-tracking on complex scenes
