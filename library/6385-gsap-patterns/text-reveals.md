# Text Reveal Patterns

## 1. Character-by-character reveal

Split text into individual characters and stagger their reveal.

```tsx
useGSAP(() => {
  // Manual span wrapping (or use GSAP SplitText plugin)
  const heading = headingRef.current;
  const text = heading.textContent;
  heading.innerHTML = text.split("").map(char =>
    char === " "
      ? " "
      : `<span class="inline-block overflow-hidden"><span class="char-inner inline-block">${char}</span></span>`
  ).join("");

  gsap.from(".char-inner", {
    y: "100%",
    duration: 0.5,
    stagger: 0.03,
    ease: "power4.out",
    scrollTrigger: {
      trigger: heading,
      start: "top 80%",
      invalidateOnRefresh: true,
    },
  });
}, { scope: containerRef });
```

**When to use:** Large display headings, hero titles, section headers.
**When NOT to use:** Body text, small text, frequently changing content.
**Mobile:** Use word-level instead (character is too busy on small screens).
**Reduced motion:** Text appears immediately, no animation.

## 2. Line-by-line slide-up

Each line slides up from below with a clip-path mask.

```tsx
useGSAP(() => {
  gsap.from(".line-reveal", {
    y: "100%",
    duration: 0.6,
    stagger: 0.1,
    ease: "power3.out",
    scrollTrigger: {
      trigger: containerRef.current,
      start: "top 75%",
      invalidateOnRefresh: true,
    },
  });
}, { scope: containerRef });
```

**CSS for clip-path approach:**
```css
.line-wrapper {
  overflow: hidden;
  /* or use clip-path: inset(0 0 0 0) for smoother sub-pixel rendering */
}
```

**When to use:** Subheadings, pull quotes, section intros.
**Mobile:** Same pattern, works well at all sizes.
**Reduced motion:** Fade in only (no translateY).

## 3. Word fade-in

Words fade in sequentially with staggered opacity.

```tsx
useGSAP(() => {
  const words = textRef.current.querySelectorAll(".word");
  gsap.from(words, {
    opacity: 0,
    y: 10,
    duration: 0.4,
    stagger: 0.06,
    ease: "power2.out",
    scrollTrigger: {
      trigger: textRef.current,
      start: "top 80%",
      invalidateOnRefresh: true,
    },
  });
}, { scope: containerRef });
```

**When to use:** Body text blocks, descriptions, supporting copy.
**Mobile:** Same pattern, slightly faster stagger (0.04s).
**Reduced motion:** All words visible immediately.

## 4. Scale + blur reveal

Large text scales down from oversized with blur clearing.

```tsx
useGSAP(() => {
  gsap.from(".scale-reveal", {
    scale: 1.3,
    opacity: 0,
    filter: "blur(10px)",
    duration: 0.8,
    ease: "power3.out",
    scrollTrigger: {
      trigger: containerRef.current,
      start: "top 70%",
      invalidateOnRefresh: true,
    },
  });
}, { scope: containerRef });
```

**When to use:** Hero headlines, dramatic section titles, single impactful words.
**When NOT to use:** Multiple elements (one at a time only), body text.
**Mobile:** Reduce scale to 1.1, remove blur (performance).
**Reduced motion:** Element appears at final state immediately.

**Performance note:** `filter: blur()` can be expensive. Use sparingly and only for single large elements. Remove on mobile.
