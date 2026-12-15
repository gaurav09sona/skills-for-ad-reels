# Code Snippets Reference

## Table of Contents
1. CSS Reset and Base
2. Utility Classes
3. Component Patterns
4. Background and Texture Effects
5. Complete Page Templates

---

## 1. CSS Reset and Base

### Modern CSS Reset
```css
/* Box sizing */
*, *::before, *::after {
  box-sizing: border-box;
}

/* Remove default margins */
* {
  margin: 0;
}

/* Improve text rendering */
body {
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}

/* Improve media defaults */
img, picture, video, canvas, svg {
  display: block;
  max-width: 100%;
}

/* Inherit fonts for form elements */
input, button, textarea, select {
  font: inherit;
}

/* Avoid text overflows */
p, h1, h2, h3, h4, h5, h6 {
  overflow-wrap: break-word;
}

/* Improve heading wrapping */
h1, h2, h3, h4, h5, h6 {
  text-wrap: balance;
}

/* Paragraph wrapping */
p {
  text-wrap: pretty;
}

/* Root stacking context */
#root, #__next {
  isolation: isolate;
}

/* Smooth scrolling (respects user preference) */
@media (prefers-reduced-motion: no-preference) {
  html {
    scroll-behavior: smooth;
  }
}
```

### Base Document Setup
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="Your description here">
  <meta name="theme-color" content="#1a1a1a">

  <!-- Open Graph -->
  <meta property="og:title" content="Title">
  <meta property="og:description" content="Description">
  <meta property="og:image" content="/og-image.jpg">
  <meta property="og:url" content="https://example.com">
  <meta property="og:type" content="website">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">

  <!-- Favicon -->
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">

  <title>Page Title</title>
</head>
<body>
  <a href="#main" class="skip-link">Skip to content</a>
  <header><!-- nav --></header>
  <main id="main"><!-- content --></main>
  <footer><!-- footer --></footer>
</body>
</html>
```

---

## 2. Utility Classes

### Layout Utilities
```css
.container {
  max-width: var(--max-width);
  margin-inline: auto;
  padding-inline: var(--space-6);
}

.flex { display: flex; }
.flex-col { flex-direction: column; }
.items-center { align-items: center; }
.justify-between { justify-content: space-between; }
.justify-center { justify-content: center; }
.gap-2 { gap: var(--space-2); }
.gap-4 { gap: var(--space-4); }
.gap-6 { gap: var(--space-6); }
.gap-8 { gap: var(--space-8); }

.grid { display: grid; }
.grid-2 { grid-template-columns: repeat(2, 1fr); }
.grid-3 { grid-template-columns: repeat(3, 1fr); }
.grid-auto { grid-template-columns: repeat(auto-fill, minmax(min(300px, 100%), 1fr)); }

.mx-auto { margin-inline: auto; }
.text-center { text-align: center; }
.relative { position: relative; }
```

### Typography Utilities
```css
.text-xs { font-size: var(--text-xs); }
.text-sm { font-size: var(--text-sm); }
.text-base { font-size: var(--text-base); }
.text-lg { font-size: var(--text-lg); }
.text-xl { font-size: var(--text-xl); }
.text-2xl { font-size: var(--text-2xl); }
.text-3xl { font-size: var(--text-3xl); }
.text-4xl { font-size: var(--text-4xl); }
.text-5xl { font-size: var(--text-5xl); }

.font-display { font-family: var(--font-display); }
.font-body { font-family: var(--font-body); }
.font-mono { font-family: var(--font-mono); }

.font-normal { font-weight: 400; }
.font-medium { font-weight: 500; }
.font-semibold { font-weight: 600; }
.font-bold { font-weight: 700; }

.text-muted { color: var(--color-text-muted); }
.text-secondary { color: var(--color-text-secondary); }
.text-accent { color: var(--color-accent); }

.leading-tight { line-height: var(--leading-tight); }
.leading-normal { line-height: var(--leading-normal); }
.leading-relaxed { line-height: var(--leading-relaxed); }

.tracking-tight { letter-spacing: var(--tracking-tight); }
.tracking-wide { letter-spacing: var(--tracking-wide); }

.max-prose { max-width: 65ch; }
```

### Visual Utilities
```css
.rounded-sm { border-radius: var(--radius-sm); }
.rounded-md { border-radius: var(--radius-md); }
.rounded-lg { border-radius: var(--radius-lg); }
.rounded-xl { border-radius: var(--radius-xl); }
.rounded-full { border-radius: var(--radius-full); }

.shadow-sm { box-shadow: var(--shadow-sm); }
.shadow-md { box-shadow: var(--shadow-md); }
.shadow-lg { box-shadow: var(--shadow-lg); }

.border { border: 1px solid var(--color-border); }
.border-strong { border: 1px solid var(--color-border-strong); }

.sr-only {
  position: absolute;
  width: 1px; height: 1px;
  padding: 0; margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}
```

---

## 3. Component Patterns

### Button System
```css
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-5);
  font-size: var(--text-sm);
  font-weight: 500;
  line-height: 1;
  border-radius: var(--radius-md);
  border: none;
  cursor: pointer;
  text-decoration: none;
  white-space: nowrap;
  transition: all var(--duration-fast) var(--ease-out);
}

.btn:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
}

/* Primary */
.btn-primary {
  background: var(--color-accent);
  color: white;
}
.btn-primary:hover {
  background: var(--color-accent-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}
.btn-primary:active {
  transform: translateY(0);
}

/* Secondary / Outline */
.btn-secondary {
  background: transparent;
  color: var(--color-text);
  border: 1px solid var(--color-border-strong);
}
.btn-secondary:hover {
  background: var(--color-surface-raised);
  border-color: var(--color-text-muted);
}

/* Ghost */
.btn-ghost {
  background: transparent;
  color: var(--color-text-secondary);
}
.btn-ghost:hover {
  background: var(--color-surface-raised);
  color: var(--color-text);
}

/* Sizes */
.btn-sm { padding: var(--space-1) var(--space-3); font-size: var(--text-xs); }
.btn-lg { padding: var(--space-3) var(--space-8); font-size: var(--text-base); }
```

### Input / Form Fields
```css
.input {
  width: 100%;
  padding: var(--space-2) var(--space-3);
  font-size: var(--text-base);
  line-height: 1.5;
  color: var(--color-text);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  transition: border-color var(--duration-fast),
              box-shadow var(--duration-fast);
}

.input:hover {
  border-color: var(--color-border-strong);
}

.input:focus {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--color-accent) 20%, transparent);
}

.input::placeholder {
  color: var(--color-text-muted);
}

/* Label */
.label {
  display: block;
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text);
  margin-bottom: var(--space-1);
}

/* Form group */
.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}
```

### Badge / Tag
```css
.badge {
  display: inline-flex;
  align-items: center;
  padding: var(--space-1) var(--space-2);
  font-size: var(--text-xs);
  font-weight: 500;
  line-height: 1;
  border-radius: var(--radius-full);
  background: var(--color-accent-subtle);
  color: var(--color-accent);
}

.badge-success { background: oklch(0.9 0.08 145); color: oklch(0.35 0.15 145); }
.badge-warning { background: oklch(0.92 0.08 80); color: oklch(0.4 0.15 80); }
.badge-error { background: oklch(0.9 0.08 25); color: oklch(0.4 0.15 25); }
```

### Testimonial / Quote Card
```css
.testimonial {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  padding: var(--space-8);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  position: relative;
}

.testimonial::before {
  content: '"';
  font-family: var(--font-display);
  font-size: 4rem;
  line-height: 1;
  color: var(--color-accent);
  opacity: 0.3;
  position: absolute;
  top: var(--space-4);
  left: var(--space-6);
}

.testimonial-text {
  font-size: var(--text-lg);
  font-style: italic;
  color: var(--color-text-secondary);
  line-height: var(--leading-relaxed);
}

.testimonial-author {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.testimonial-avatar {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-full);
  object-fit: cover;
}
```

### Pricing Table
```css
.pricing-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--space-6);
  align-items: start;
}

.pricing-card {
  display: flex;
  flex-direction: column;
  padding: var(--space-8);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  gap: var(--space-6);
}

.pricing-card.featured {
  border-color: var(--color-accent);
  box-shadow: 0 0 0 1px var(--color-accent);
  position: relative;
}

.pricing-card.featured::before {
  content: 'Most Popular';
  position: absolute;
  top: 0;
  left: 50%;
  transform: translate(-50%, -50%);
  padding: var(--space-1) var(--space-4);
  background: var(--color-accent);
  color: white;
  font-size: var(--text-xs);
  font-weight: 600;
  border-radius: var(--radius-full);
}

.pricing-price {
  font-family: var(--font-display);
  font-size: var(--text-4xl);
  font-weight: 700;
  letter-spacing: var(--tracking-tight);
}

.pricing-price span {
  font-size: var(--text-base);
  font-weight: 400;
  color: var(--color-text-muted);
}

.pricing-features {
  list-style: none;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.pricing-features li {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}

.pricing-features li::before {
  content: '✓';
  color: var(--color-accent);
  font-weight: 700;
}
```

---

## 4. Background and Texture Effects

### Gradient Mesh Background
```css
.bg-mesh {
  background-color: #0a0a0a;
  background-image:
    radial-gradient(at 20% 30%, hsla(220, 80%, 50%, 0.3) 0px, transparent 50%),
    radial-gradient(at 80% 20%, hsla(280, 80%, 50%, 0.2) 0px, transparent 50%),
    radial-gradient(at 50% 80%, hsla(340, 80%, 50%, 0.2) 0px, transparent 50%);
}
```

### Noise Texture Overlay
```css
.bg-noise::after {
  content: '';
  position: absolute;
  inset: 0;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.04'/%3E%3C/svg%3E");
  pointer-events: none;
  z-index: 1;
}
```

### Dot Grid Pattern
```css
.bg-dots {
  background-image: radial-gradient(
    circle,
    var(--color-border) 1px,
    transparent 1px
  );
  background-size: 24px 24px;
}
```

### Subtle Grid Lines
```css
.bg-grid {
  background-image:
    linear-gradient(var(--color-border) 1px, transparent 1px),
    linear-gradient(90deg, var(--color-border) 1px, transparent 1px);
  background-size: 60px 60px;
}
```

### Glass Morphism Card
```css
.glass {
  background: color-mix(in srgb, var(--color-surface) 70%, transparent);
  backdrop-filter: blur(16px) saturate(1.2);
  border: 1px solid color-mix(in srgb, var(--color-border) 50%, transparent);
  border-radius: var(--radius-lg);
}
```

### Gradient Border
```css
.gradient-border {
  position: relative;
  border-radius: var(--radius-lg);
  padding: 1px; /* border width */
  background: linear-gradient(135deg, var(--color-accent), #a855f7, #ec4899);
}

.gradient-border-inner {
  background: var(--color-surface);
  border-radius: calc(var(--radius-lg) - 1px);
  padding: var(--space-6);
}
```

### Spotlight / Glow Effect
```css
.spotlight {
  position: relative;
  overflow: hidden;
}

.spotlight::before {
  content: '';
  position: absolute;
  width: 300px;
  height: 300px;
  background: radial-gradient(circle, var(--color-accent) 0%, transparent 70%);
  opacity: 0.08;
  border-radius: 50%;
  pointer-events: none;
  /* Position with JS on mousemove */
  transform: translate(var(--mouse-x, 50%), var(--mouse-y, 50%));
}
```

```javascript
// Spotlight follow cursor
document.querySelector('.spotlight').addEventListener('mousemove', (e) => {
  const rect = e.currentTarget.getBoundingClientRect();
  e.currentTarget.style.setProperty('--mouse-x', `${e.clientX - rect.left - 150}px`);
  e.currentTarget.style.setProperty('--mouse-y', `${e.clientY - rect.top - 150}px`);
});
```

---

## 5. Complete Page Templates

### Minimal Landing Page Structure
```html
<body>
  <header class="nav-wrapper">
    <nav class="nav container">
      <a href="/" class="logo">Brand</a>
      <ul class="nav-links">
        <li><a href="#features">Features</a></li>
        <li><a href="#pricing">Pricing</a></li>
        <li><a href="#faq">FAQ</a></li>
      </ul>
      <a href="#cta" class="btn btn-primary btn-sm">Get Started</a>
    </nav>
  </header>

  <main id="main">
    <section class="hero section">
      <div class="hero-content">
        <span class="badge">Now in Beta</span>
        <h1>One bold headline that explains your value</h1>
        <p>A supporting line that adds context without repeating the headline.</p>
        <div class="hero-actions flex gap-4">
          <a href="#" class="btn btn-primary btn-lg">Primary CTA</a>
          <a href="#" class="btn btn-secondary btn-lg">Secondary CTA</a>
        </div>
      </div>
    </section>

    <section id="features" class="section" data-animate>
      <div class="section-inner container">
        <h2>Features heading</h2>
        <div class="features grid-auto gap-8" data-animate="stagger">
          <!-- Feature cards -->
        </div>
      </div>
    </section>

    <section id="pricing" class="section" data-animate>
      <div class="section-inner container">
        <h2>Pricing</h2>
        <div class="pricing-grid">
          <!-- Pricing cards -->
        </div>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="footer-grid container">
      <!-- Footer columns -->
    </div>
  </footer>
</body>
```

This structure works for any framework — adapt the HTML to JSX/Vue/Svelte syntax as needed. The class names map to the utility and component patterns defined above.
