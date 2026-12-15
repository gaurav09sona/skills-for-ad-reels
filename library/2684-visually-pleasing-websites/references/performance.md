# Performance Reference

## Table of Contents
1. Core Web Vitals Targets
2. Loading Strategy
3. Image Optimization
4. Font Optimization
5. CSS Optimization
6. JavaScript Optimization
7. Layout Performance
8. Audit Checklist

---

## 1. Core Web Vitals Targets

| Metric | Good | Needs Improvement | Poor |
|--------|------|-------------------|------|
| LCP (Largest Contentful Paint) | < 2.5s | 2.5s – 4.0s | > 4.0s |
| INP (Interaction to Next Paint) | < 200ms | 200ms – 500ms | > 500ms |
| CLS (Cumulative Layout Shift) | < 0.1 | 0.1 – 0.25 | > 0.25 |

**LCP** — How fast does the main content appear? Optimize hero images, fonts, and critical CSS.
**INP** — How responsive are interactions? Minimize main thread blocking, defer non-critical JS.
**CLS** — Does content shift around? Set dimensions on images/embeds, avoid late-injected content.

---

## 2. Loading Strategy

### Resource Priority Hints
```html
<head>
  <!-- Preload critical resources -->
  <link rel="preload" href="/fonts/heading.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/hero.webp" as="image" fetchpriority="high">

  <!-- Preconnect to third-party origins -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

  <!-- DNS prefetch for less critical origins -->
  <link rel="dns-prefetch" href="https://analytics.example.com">

  <!-- Critical CSS inline -->
  <style>
    /* Only above-the-fold styles here */
  </style>

  <!-- Non-critical CSS deferred -->
  <link rel="stylesheet" href="/styles.css" media="print" onload="this.media='all'">
</head>
```

### Script Loading Strategies
```html
<!-- Critical interactivity — in head with defer -->
<script src="/app.js" defer></script>

<!-- Non-critical — async (downloads parallel, runs when ready) -->
<script src="/analytics.js" async></script>

<!-- Third-party widgets — lazy load on interaction -->
<script>
  // Load chat widget only when user scrolls near footer
  const observer = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting) {
      const script = document.createElement('script');
      script.src = '/chat-widget.js';
      document.body.appendChild(script);
      observer.disconnect();
    }
  });
  observer.observe(document.querySelector('#footer'));
</script>
```

---

## 3. Image Optimization

### Modern Format with Fallback
```html
<picture>
  <source srcset="/hero.avif" type="image/avif">
  <source srcset="/hero.webp" type="image/webp">
  <img
    src="/hero.jpg"
    alt="Descriptive alt text"
    width="1200"
    height="675"
    loading="lazy"
    decoding="async"
    fetchpriority="high"
  >
</picture>
```

### Responsive Images
```html
<img
  src="/photo-800.webp"
  srcset="
    /photo-400.webp 400w,
    /photo-800.webp 800w,
    /photo-1200.webp 1200w,
    /photo-1600.webp 1600w
  "
  sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
  alt="Description"
  width="800"
  height="600"
  loading="lazy"
  decoding="async"
>
```

### Rules
- Always set `width` and `height` attributes (prevents CLS)
- Use `loading="lazy"` on below-fold images
- Use `fetchpriority="high"` on LCP image only
- Use `decoding="async"` on all images
- Serve WebP or AVIF — 30-50% smaller than JPEG at same quality
- Use `aspect-ratio` in CSS as a fallback for intrinsic sizing

```css
img {
  max-width: 100%;
  height: auto;
  display: block;
}
```

---

## 4. Font Optimization

### Optimal Loading
```css
@font-face {
  font-family: 'Display Font';
  src: url('/fonts/display.woff2') format('woff2');
  font-weight: 100 900;
  font-display: swap; /* Show fallback immediately, swap when loaded */
  unicode-range: U+0000-00FF, U+0131, U+0152-0153; /* Subset to Latin */
}
```

### Font Display Strategies
| Value | Behavior | Best For |
|-------|----------|----------|
| `swap` | Immediate fallback, swap when loaded | Body text |
| `optional` | Fallback if font doesn't load in ~100ms | Non-critical fonts |
| `fallback` | Brief invisible period, then fallback | Heading fonts |

### Reduce Font Payload
- Subset fonts to only needed character ranges
- Use variable fonts (single file for all weights)
- Self-host when possible (avoid extra DNS lookups)
- Preload the most critical font file

```html
<link rel="preload" href="/fonts/body-variable.woff2" as="font" type="font/woff2" crossorigin>
```

---

## 5. CSS Optimization

### Critical CSS Pattern
Extract above-the-fold styles inline, defer the rest:

```html
<head>
  <style>
    /* Critical: reset, layout, hero, nav — only what's visible on first paint */
    *, *::before, *::after { box-sizing: border-box; margin: 0; }
    body { font-family: var(--font-body); line-height: 1.5; }
    .nav { /* nav styles */ }
    .hero { /* hero styles */ }
  </style>
  <link rel="stylesheet" href="/full-styles.css" media="print" onload="this.media='all'">
  <noscript><link rel="stylesheet" href="/full-styles.css"></noscript>
</head>
```

### CSS Containment
```css
/* Tell browser this element's layout is independent */
.card {
  contain: layout style paint;
}

/* Auto-skip rendering for off-screen content */
.below-fold-section {
  content-visibility: auto;
  contain-intrinsic-size: auto 500px; /* Estimated height */
}
```

### Avoid Expensive Selectors
```css
/* Bad — universal selectors, deep nesting */
.page .content .list .item .link span { }
div > div > div > a:hover { }

/* Good — flat, specific selectors */
.card-link { }
.nav-item { }
```

---

## 6. JavaScript Optimization

### Defer Non-Critical Work
```javascript
// Use requestIdleCallback for non-urgent tasks
requestIdleCallback(() => {
  // Analytics initialization
  // Preloading next page
  // Non-visible component hydration
});

// Break up long tasks
function processLargeDataset(items) {
  const CHUNK_SIZE = 100;
  let index = 0;

  function processChunk() {
    const end = Math.min(index + CHUNK_SIZE, items.length);
    for (let i = index; i < end; i++) {
      processItem(items[i]);
    }
    index = end;
    if (index < items.length) {
      // Yield to browser, then continue
      setTimeout(processChunk, 0);
    }
  }
  processChunk();
}
```

### Avoid Layout Thrashing
```javascript
// BAD — interleaved reads and writes
elements.forEach(el => {
  const height = el.offsetHeight; // READ → triggers layout
  el.style.height = height + 10 + 'px'; // WRITE → invalidates layout
  // Next iteration reads again → triggers ANOTHER layout
});

// GOOD — batch reads, then batch writes
const heights = elements.map(el => el.offsetHeight); // All reads
elements.forEach((el, i) => {
  el.style.height = heights[i] + 10 + 'px'; // All writes
});

// BEST — use Pretext to avoid DOM measurement entirely
import { prepare, layout } from '@chenglou/pretext'
elements.forEach((el, i) => {
  const prepared = prepare(el.textContent, '16px Inter');
  const { height } = layout(prepared, 300, 24);
  el.style.height = height + 'px'; // Write only, no read needed
});
```

### Event Handler Optimization
```javascript
// Debounce resize handlers
function debounce(fn, ms = 150) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}

window.addEventListener('resize', debounce(() => {
  // Expensive recalculation
}));

// Throttle scroll handlers
function throttle(fn, ms = 16) {
  let scheduled = false;
  return (...args) => {
    if (!scheduled) {
      scheduled = true;
      requestAnimationFrame(() => {
        fn(...args);
        scheduled = false;
      });
    }
  };
}

container.addEventListener('scroll', throttle(() => {
  // Virtualization update
}));

// Passive listeners for scroll (tells browser you won't preventDefault)
window.addEventListener('scroll', handler, { passive: true });
```

---

## 7. Layout Performance

### Minimize Reflows
Reflow (layout recalculation) is the most expensive browser operation. Triggers include:
- Reading `offsetHeight`, `clientWidth`, `getBoundingClientRect()`, `scrollTop`
- Writing `style.width`, `style.height`, `style.top`, `style.left`
- Adding/removing DOM nodes
- Changing `className` or `style.cssText`
- Resizing the window

**Strategies:**
1. Batch DOM reads before DOM writes
2. Use `transform` instead of `top/left` for positioning
3. Use `will-change` sparingly on elements that will animate
4. Use CSS containment to limit reflow scope
5. Use Pretext for text measurement to eliminate measurement-triggered reflows entirely

### will-change Usage
```css
/* Only on elements about to animate — not as a permanent property */
.card:hover {
  will-change: transform;
}

/* Remove after animation completes */
.card {
  transition: transform 300ms;
}
```

---

## 8. Audit Checklist

### Before Launch
- [ ] All images have `width`/`height` attributes
- [ ] Hero/LCP image has `fetchpriority="high"`
- [ ] Below-fold images have `loading="lazy"`
- [ ] Fonts use `font-display: swap` or `optional`
- [ ] Critical font is preloaded
- [ ] Critical CSS is inlined
- [ ] Non-critical CSS is deferred
- [ ] JavaScript is deferred or async
- [ ] No render-blocking third-party scripts
- [ ] `content-visibility: auto` on long below-fold sections
- [ ] No layout thrashing in scroll/resize handlers
- [ ] Animations use `transform`/`opacity` only
- [ ] `prefers-reduced-motion` respected
- [ ] Lighthouse score > 90 on Performance

### Tools
- Chrome DevTools Performance tab — identify layout thrashing and long tasks
- Lighthouse — automated audit with specific recommendations
- WebPageTest — real-device testing from multiple locations
- Chrome DevTools Coverage tab — find unused CSS/JS
- `performance.mark()` / `performance.measure()` — custom timing
