# Motion and Interaction Reference

## Table of Contents
1. Animation Principles
2. Page Load Animations
3. Scroll-Triggered Animations
4. Hover and Interaction States
5. Page Transitions
6. Accessibility

---

## 1. Animation Principles

### Timing Scale
```css
:root {
  --duration-instant: 100ms;  /* Hover color changes, toggles */
  --duration-fast: 200ms;     /* Button presses, small UI changes */
  --duration-normal: 300ms;   /* Card transitions, panel slides */
  --duration-slow: 500ms;     /* Page-level transitions, modals */
  --duration-slower: 800ms;   /* Entrance animations, hero reveals */
}
```

### Easing Curves
```css
:root {
  /* Standard easings */
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);       /* Entrances — fast start, gentle stop */
  --ease-in: cubic-bezier(0.7, 0, 0.84, 0);         /* Exits — gentle start, fast end */
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);    /* State changes — symmetrical */

  /* Expressive easings */
  --ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1); /* Bouncy overshoot — playful UIs */
  --ease-snap: cubic-bezier(0.68, -0.55, 0.27, 1.55); /* Snap with bounce */
  --ease-smooth: cubic-bezier(0.45, 0, 0.55, 1);    /* Very smooth, almost linear feel */
}
```

### What to Animate (and What NOT to)

**Good (GPU-composited, 60fps):**
- `transform` (translate, scale, rotate)
- `opacity`
- `filter` (blur, brightness)
- `clip-path`

**Avoid (triggers layout reflow):**
- `width`, `height`
- `top`, `left`, `right`, `bottom`
- `margin`, `padding`
- `font-size`
- `border-width`

**Exception**: For height animations (accordions, collapsibles), use one of:
- `max-height` with overflow hidden (simple but imprecise)
- CSS `calc-size(auto)` (modern browsers)
- `grid-template-rows: 0fr → 1fr` transition
- Pretext to pre-calculate exact height, then animate `transform: scaleY()` or `max-height` with exact value

---

## 2. Page Load Animations

### Staggered Fade-In (CSS Only)
```css
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-in {
  animation: fadeInUp var(--duration-slower) var(--ease-out) both;
}

/* Stagger children */
.stagger > :nth-child(1) { animation-delay: 0ms; }
.stagger > :nth-child(2) { animation-delay: 80ms; }
.stagger > :nth-child(3) { animation-delay: 160ms; }
.stagger > :nth-child(4) { animation-delay: 240ms; }
.stagger > :nth-child(5) { animation-delay: 320ms; }

/* Generic stagger using custom property */
.stagger > * {
  animation: fadeInUp var(--duration-slower) var(--ease-out) both;
  animation-delay: calc(var(--index, 0) * 80ms);
}
```

Set `--index` via HTML:
```html
<div class="stagger">
  <div style="--index: 0">First</div>
  <div style="--index: 1">Second</div>
  <div style="--index: 2">Third</div>
</div>
```

### Hero Text Reveal
```css
@keyframes revealLine {
  from {
    clip-path: inset(0 100% 0 0);
    opacity: 0;
  }
  to {
    clip-path: inset(0 0 0 0);
    opacity: 1;
  }
}

.hero-title {
  animation: revealLine 1s var(--ease-out) 200ms both;
}

.hero-subtitle {
  animation: fadeInUp 800ms var(--ease-out) 500ms both;
}

.hero-cta {
  animation: fadeInUp 600ms var(--ease-out) 800ms both;
}
```

### Skeleton Loading Shimmer
```css
@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

.skeleton {
  background: linear-gradient(
    90deg,
    var(--color-surface-raised) 25%,
    var(--color-border) 50%,
    var(--color-surface-raised) 75%
  );
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: var(--radius-sm);
}
```

---

## 3. Scroll-Triggered Animations

### IntersectionObserver (Vanilla JS)
```javascript
const observerOptions = {
  threshold: 0.15,
  rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target); // Animate once
    }
  });
}, observerOptions);

// Observe all elements with data-animate
document.querySelectorAll('[data-animate]').forEach(el => {
  observer.observe(el);
});
```

```css
/* Start hidden */
[data-animate] {
  opacity: 0;
  transform: translateY(30px);
  transition: opacity var(--duration-slower) var(--ease-out),
              transform var(--duration-slower) var(--ease-out);
}

/* Reveal when visible */
[data-animate].is-visible {
  opacity: 1;
  transform: translateY(0);
}

/* Stagger variant */
[data-animate="stagger"] > * {
  opacity: 0;
  transform: translateY(20px);
  transition: opacity var(--duration-slower) var(--ease-out),
              transform var(--duration-slower) var(--ease-out);
}

[data-animate="stagger"].is-visible > * {
  opacity: 1;
  transform: translateY(0);
}

[data-animate="stagger"].is-visible > :nth-child(1) { transition-delay: 0ms; }
[data-animate="stagger"].is-visible > :nth-child(2) { transition-delay: 100ms; }
[data-animate="stagger"].is-visible > :nth-child(3) { transition-delay: 200ms; }
```

### Scroll-Driven Animations (CSS-Only, Modern Browsers)
```css
/* Parallax effect using scroll timeline */
@keyframes parallax {
  from { transform: translateY(0); }
  to { transform: translateY(-100px); }
}

.parallax-element {
  animation: parallax linear;
  animation-timeline: scroll();
  animation-range: entry 0% exit 100%;
}

/* Progress bar that tracks page scroll */
.scroll-progress {
  position: fixed;
  top: 0;
  left: 0;
  height: 3px;
  background: var(--color-accent);
  transform-origin: left;
  animation: scaleX linear;
  animation-timeline: scroll();
}

@keyframes scaleX {
  from { transform: scaleX(0); }
  to { transform: scaleX(1); }
}
```

### Counter Animation (Numbers Counting Up)
```javascript
function animateCounter(element, target, duration = 2000) {
  let start = 0;
  const startTime = performance.now();

  function update(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);

    // Ease out
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = Math.round(eased * target);

    element.textContent = current.toLocaleString();

    if (progress < 1) {
      requestAnimationFrame(update);
    }
  }

  requestAnimationFrame(update);
}
```

---

## 4. Hover and Interaction States

### Button Hover Patterns
```css
/* Lift effect */
.btn-lift {
  transition: transform var(--duration-fast) var(--ease-out),
              box-shadow var(--duration-fast) var(--ease-out);
}
.btn-lift:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}
.btn-lift:active {
  transform: translateY(0);
  box-shadow: var(--shadow-sm);
}

/* Fill effect */
.btn-fill {
  position: relative;
  overflow: hidden;
  z-index: 0;
}
.btn-fill::before {
  content: '';
  position: absolute;
  inset: 0;
  background: var(--color-accent-hover);
  transform: scaleX(0);
  transform-origin: right;
  transition: transform var(--duration-normal) var(--ease-out);
  z-index: -1;
}
.btn-fill:hover::before {
  transform: scaleX(1);
  transform-origin: left;
}

/* Underline reveal */
.link-underline {
  position: relative;
  text-decoration: none;
}
.link-underline::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 100%;
  height: 2px;
  background: currentColor;
  transform: scaleX(0);
  transform-origin: right;
  transition: transform var(--duration-normal) var(--ease-out);
}
.link-underline:hover::after {
  transform: scaleX(1);
  transform-origin: left;
}
```

### Card Hover Patterns
```css
/* Image zoom on card hover */
.card-zoom .card-image {
  overflow: hidden;
}
.card-zoom .card-image img {
  transition: transform var(--duration-slow) var(--ease-out);
}
.card-zoom:hover .card-image img {
  transform: scale(1.05);
}

/* Border glow */
.card-glow {
  transition: box-shadow var(--duration-normal) var(--ease-out);
}
.card-glow:hover {
  box-shadow: 0 0 0 1px var(--color-accent),
              0 0 20px -5px var(--color-accent);
}
```

### Magnetic Cursor Effect (JS)
```javascript
document.querySelectorAll('.magnetic').forEach(el => {
  el.addEventListener('mousemove', (e) => {
    const rect = el.getBoundingClientRect();
    const x = e.clientX - rect.left - rect.width / 2;
    const y = e.clientY - rect.top - rect.height / 2;
    el.style.transform = `translate(${x * 0.2}px, ${y * 0.2}px)`;
  });
  el.addEventListener('mouseleave', () => {
    el.style.transform = 'translate(0, 0)';
    el.style.transition = 'transform 0.4s cubic-bezier(0.16, 1, 0.3, 1)';
  });
  el.addEventListener('mouseenter', () => {
    el.style.transition = 'none';
  });
});
```

---

## 5. Page Transitions

### View Transitions API (Modern Browsers)
```css
/* Define which elements should transition */
.page-title {
  view-transition-name: title;
}

.hero-image {
  view-transition-name: hero;
}

/* Customize the transition animation */
::view-transition-old(title) {
  animation: fadeOut 200ms var(--ease-in);
}

::view-transition-new(title) {
  animation: fadeIn 300ms var(--ease-out);
}

@keyframes fadeOut {
  to { opacity: 0; transform: translateY(-10px); }
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
}
```

```javascript
// Trigger a view transition
document.startViewTransition(() => {
  // Update the DOM here
  updateContent();
});
```

---

## 6. Accessibility

### Reduced Motion
```css
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

### Focus Styles
```css
/* Custom focus indicator — visible and beautiful */
:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 3px;
  border-radius: var(--radius-sm);
}

/* Remove outline for mouse users */
:focus:not(:focus-visible) {
  outline: none;
}
```

### Skip to Content
```html
<a href="#main" class="skip-link">Skip to content</a>
```
```css
.skip-link {
  position: fixed;
  top: -100%;
  left: var(--space-4);
  padding: var(--space-2) var(--space-4);
  background: var(--color-accent);
  color: white;
  border-radius: var(--radius-sm);
  z-index: 9999;
  transition: top var(--duration-fast);
}

.skip-link:focus {
  top: var(--space-4);
}
```
