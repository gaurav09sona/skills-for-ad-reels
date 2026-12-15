# ScrollTrigger Patterns

## 1. Basic scroll-triggered reveal

Fade+slide elements as they enter the viewport.

```tsx
useGSAP(() => {
  gsap.from(".reveal", {
    y: 40,
    opacity: 0,
    duration: 0.6,
    stagger: 0.1,
    ease: "power3.out",
    scrollTrigger: {
      trigger: sectionRef.current,
      start: "top 80%",
      invalidateOnRefresh: true,
    },
  });
}, { scope: sectionRef });
```

**Mobile:** Same but reduce `y` to 20px, simplify stagger.
**Reduced motion:** Skip animation, set elements to final state immediately.

## 2. Pinned section with scrubbed timeline

Pin a section in place while content animates based on scroll progress.

```tsx
useGSAP(() => {
  const tl = gsap.timeline({
    scrollTrigger: {
      trigger: sectionRef.current,
      start: "top top",
      end: `+=${panelCount * 100}vh`,
      pin: true,
      scrub: 0.5,
      invalidateOnRefresh: true,
    },
  });

  panels.forEach((_, i) => {
    if (i > 0) {
      tl.fromTo(`.panel-${i}`,
        { opacity: 0, y: 60 },
        { opacity: 1, y: 0, duration: 1 }
      );
    }
    if (i < panels.length - 1) {
      tl.to(`.panel-${i}`,
        { opacity: 0, y: -60, duration: 1 },
        "+=0.5"
      );
    }
  });
}, { scope: sectionRef });
```

**Mobile:** Remove pinning. Convert to stacked sections with simple fade reveals on scroll enter.
**Reduced motion:** Static stacked layout, all panels visible.

## 3. Staggered batch reveals

Efficient reveal for many elements using `ScrollTrigger.batch()`.

```tsx
useGSAP(() => {
  ScrollTrigger.batch(".batch-item", {
    onEnter: (elements) => {
      gsap.from(elements, {
        y: 30,
        opacity: 0,
        duration: 0.5,
        stagger: 0.08,
        ease: "power2.out",
      });
    },
    start: "top 85%",
  });
}, { scope: containerRef });
```

**Mobile:** Reduce stagger to 0.04s, reduce `y` to 15px.
**Reduced motion:** All elements visible immediately.

## 4. Horizontal scroll section

Pin a container, translate content horizontally mapped to vertical scroll.

```tsx
useGSAP(() => {
  const scrollContainer = scrollRef.current;
  const totalWidth = scrollContainer.scrollWidth - window.innerWidth;

  gsap.to(scrollContainer, {
    x: -totalWidth,
    ease: "none",
    scrollTrigger: {
      trigger: wrapperRef.current,
      start: "top top",
      end: `+=${totalWidth}`,
      pin: true,
      scrub: 0.5,
      invalidateOnRefresh: true,
    },
  });
}, { scope: wrapperRef });
```

**DOM structure:**
```html
<div ref={wrapperRef}> <!-- pinned container -->
  <div ref={scrollRef} class="flex"> <!-- horizontal track -->
    <div class="w-screen shrink-0">Panel 1</div>
    <div class="w-screen shrink-0">Panel 2</div>
    <div class="w-screen shrink-0">Panel 3</div>
  </div>
</div>
```

**Mobile:** Convert to vertical stacked layout or swipeable carousel.
**Reduced motion:** Static horizontal layout with overflow scroll.

## 5. Progress-based animation

Map scroll position 0-1 to animation progress for custom effects.

```tsx
useGSAP(() => {
  ScrollTrigger.create({
    trigger: sectionRef.current,
    start: "top bottom",
    end: "bottom top",
    invalidateOnRefresh: true,
    onUpdate: (self) => {
      const progress = self.progress; // 0 to 1
      // Use progress for custom effects
      gsap.set(".progress-element", {
        scale: 1 + progress * 0.2,
        opacity: 1 - progress * 0.5,
      });
    },
  });
}, { scope: sectionRef });
```

**Mobile:** Same approach but simplify the effect.
**Reduced motion:** Set element to final state, no scroll tracking.
