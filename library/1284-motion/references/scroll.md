# Scroll Choreography — /motion

Read this before implementing any scroll-driven animation.

---

## Table of Contents
1. Philosophy — scroll as narrative
2. Scroll-timeline API (modern)
3. IntersectionObserver patterns (universal)
4. GSAP ScrollTrigger patterns
5. Parallax — when and how
6. Performance
7. Reduced motion

---

## 1. Philosophy — Scroll as Narrative

Scrolling is the user's pace. Scroll-driven animation should **match** that pace, not fight it.

**Good scroll animation:**
- Reveals content at the moment of relevance
- Creates a sense of progression ("I'm moving through a story")
- Uses the scroll position as a timeline the user controls

**Bad scroll animation:**
- Hijacks scroll (scroll-jacking) — the page moves at a speed the user didn't choose
- Triggers animations that play to completion regardless of scroll position — the user scrolls past before the animation finishes
- Creates so many scroll effects that the page feels like a theme park ride instead of content

**The rule**: The user is the director. Scroll animations are the choreography they're conducting. If the choreography ignores the conductor, it fails.

---

## 2. Scroll-Timeline API (Modern)

The CSS scroll-timeline API binds animations directly to scroll progress. It runs on the compositor thread — no JavaScript, no jank.

```css
/* Define a scroll timeline */
@keyframes reveal {
  from { opacity: 0; transform: translateY(30px); }
  to { opacity: 1; transform: translateY(0); }
}

.scroll-reveal {
  animation: reveal linear both;
  animation-timeline: view();
  animation-range: entry 0% entry 100%;
}
```

**Browser support**: Chrome 115+, Edge 115+, Firefox 110+ (with flag). Safari support is arriving. Always provide a fallback.

**Fallback pattern:**
```css
/* Base state — works everywhere */
.scroll-reveal {
  opacity: 1;
  transform: none;
}

/* Enhanced state — only when scroll-timeline is supported */
@supports (animation-timeline: view()) {
  .scroll-reveal {
    animation: reveal linear both;
    animation-timeline: view();
    animation-range: entry 0% entry 100%;
  }
}
```

---

## 3. IntersectionObserver Patterns (Universal)

For broader support, IntersectionObserver triggers CSS classes when elements enter the viewport.

```javascript
const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('in-view');
      observer.unobserve(entry.target); // Animate once
    }
  });
}, {
  threshold: 0.15,  // Trigger when 15% visible
  rootMargin: '0px 0px -50px 0px' // Trigger slightly before full entry
});

document.querySelectorAll('.scroll-reveal').forEach(el => observer.observe(el));
```

```css
.scroll-reveal {
  opacity: 0;
  transform: translateY(30px);
  transition: opacity 0.5s ease-out, transform 0.5s ease-out;
}

.scroll-reveal.in-view {
  opacity: 1;
  transform: translateY(0);
}

/* Stagger siblings */
.scroll-reveal:nth-child(2) { transition-delay: 60ms; }
.scroll-reveal:nth-child(3) { transition-delay: 120ms; }
.scroll-reveal:nth-child(4) { transition-delay: 180ms; }
```

### Stagger utility

```javascript
function staggerReveal(parentSelector, childSelector, baseDelay = 60) {
  const parent = document.querySelector(parentSelector);
  const children = parent.querySelectorAll(childSelector);
  
  const observer = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting) {
      children.forEach((child, i) => {
        child.style.transitionDelay = `${i * baseDelay}ms`;
        child.classList.add('in-view');
      });
      observer.unobserve(parent);
    }
  }, { threshold: 0.1 });
  
  observer.observe(parent);
}
```

---

## 4. GSAP ScrollTrigger Patterns

When you need scroll-position-linked animation (not just entry triggers), GSAP's ScrollTrigger provides fine control. Note: GSAP is a third-party library with specific licensing — confirm it's appropriate for the project.

```javascript
// Pin a section and animate within it
gsap.to('.hero-title', {
  y: -100,
  opacity: 0,
  scrollTrigger: {
    trigger: '.hero',
    start: 'top top',
    end: 'bottom top',
    scrub: true, // Animation progress = scroll progress
  }
});
```

**Scrub vs. toggle:**
- `scrub: true` — animation follows scroll position exactly (parallax, progress-linked)
- `scrub: false` — animation plays to completion on trigger (entrance reveals)

Use scrub for spatial effects. Use toggle for narrative reveals.

---

## 5. Parallax — When and How

Parallax creates depth by moving layers at different speeds relative to scroll. It's one of the most overused and misused scroll effects.

**When parallax works:**
- The content has distinct visual layers (foreground text over background imagery)
- The depth effect reinforces the content's spatial metaphor
- The movement is subtle (10–30% speed differential, not 50%+)

**When parallax fails:**
- Text moves at a different speed than its container — breaks readability
- Every section has parallax — the depth effect loses meaning
- The parallax speed is too high — feels nauseating on mobile

**Implementation — CSS only (preferred):**
```css
.parallax-container {
  perspective: 1px;
  height: 100vh;
  overflow-x: hidden;
  overflow-y: auto;
}

.parallax-background {
  transform: translateZ(-1px) scale(2);
  /* The further back (more negative Z), the slower it scrolls */
}
```

**Implementation — transform on scroll (when CSS perspective won't work):**
```javascript
// Use transform only — never top/left/margin
// Batch in rAF to avoid layout thrashing
let ticking = false;
window.addEventListener('scroll', () => {
  if (!ticking) {
    requestAnimationFrame(() => {
      const scrollY = window.scrollY;
      element.style.transform = `translateY(${scrollY * 0.3}px)`;
      ticking = false;
    });
    ticking = true;
  }
});
```

---

## 6. Performance

**Compositor-friendly properties only:**
Scroll animations should use only `transform` and `opacity`. These run on the GPU compositor thread and don't trigger layout or paint.

Never animate on scroll: `width`, `height`, `top`, `left`, `margin`, `padding`, `font-size`, `border-radius` (with some exceptions), `box-shadow` (expensive paint).

**will-change:**
```css
.scroll-animated {
  will-change: transform, opacity;
}
```
Use sparingly — `will-change` promotes elements to their own compositor layer, which uses GPU memory. Don't apply it to 50 elements.

**Passive listeners:**
```javascript
window.addEventListener('scroll', handler, { passive: true });
// Passive means you promise not to call preventDefault() — browser can optimize
```

---

## 7. Reduced Motion

Scroll-triggered reveals are generally fine with `prefers-reduced-motion` — the element simply appears without the animation.

Parallax and scroll-position-linked animations should be disabled entirely:

```css
@media (prefers-reduced-motion: reduce) {
  .parallax-background {
    transform: none !important;
  }
  
  .scroll-reveal {
    opacity: 1 !important;
    transform: none !important;
    transition: none !important;
  }
}
```

```javascript
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (!reducedMotion) {
  initScrollAnimations();
}
```
