# Visual Design Strategies & Common Patterns

Read this when the task calls for visual polish: gradients, glassmorphism, layered shadows, textures, clip-path shapes, display typography — or common patterns (aspect ratio, truncation, scroll snapping).

Modern CSS enables striking visual presentations without images or JavaScript. Use these techniques deliberately — every effect should reinforce the design, not decorate it.

## Gradient Compositions

```css
/* Multi-stop gradient with intentional color stops */
.hero-gradient {
  background:
    linear-gradient(
      135deg,
      oklch(25% 0.05 260) 0%,
      oklch(30% 0.12 280) 35%,
      oklch(20% 0.08 310) 100%
    );
  color: white;
}

/* Mesh-like gradient using radial layers */
.mesh-bg {
  background:
    radial-gradient(ellipse at 20% 50%, oklch(60% 0.2 250 / 0.4), transparent 50%),
    radial-gradient(ellipse at 80% 20%, oklch(65% 0.18 330 / 0.3), transparent 50%),
    radial-gradient(ellipse at 50% 80%, oklch(55% 0.15 150 / 0.3), transparent 50%),
    oklch(15% 0.02 260);
}

/* Gradient text */
.gradient-text {
  background: linear-gradient(135deg, var(--color-primary), var(--color-accent));
  background-clip: text;
  -webkit-background-clip: text;
  color: transparent;
}

/* Animated gradient border */
@property --angle {
  syntax: "<angle>";
  initial-value: 0deg;
  inherits: false;
}

.gradient-border {
  border: 2px solid transparent;
  background:
    linear-gradient(var(--color-surface), var(--color-surface)) padding-box,
    conic-gradient(from var(--angle), var(--color-primary), var(--color-accent), var(--color-primary)) border-box;
  animation: rotateBorder 3s linear infinite;
}

@keyframes rotateBorder {
  to { --angle: 360deg; }
}
```

## Glassmorphism & Frosted Effects

```css
.glass-panel {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(16px) saturate(180%);
  -webkit-backdrop-filter: blur(16px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: var(--radius-lg);
  box-shadow:
    0 8px 32px rgba(0, 0, 0, 0.12),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

/* Dark glassmorphism */
.glass-dark {
  background: rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(20px) saturate(150%);
  border: 1px solid rgba(255, 255, 255, 0.06);
}
```

## Layered Shadows & Depth

```css
:root {
  /* Shadow elevation scale — each level increases perceived depth */
  --shadow-xs: 0 1px 2px rgba(0, 0, 0, 0.05);
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.08), 0 1px 2px rgba(0, 0, 0, 0.06);
  --shadow-md:
    0 4px 6px rgba(0, 0, 0, 0.05),
    0 2px 4px rgba(0, 0, 0, 0.06);
  --shadow-lg:
    0 10px 25px rgba(0, 0, 0, 0.07),
    0 6px 10px rgba(0, 0, 0, 0.05),
    0 2px 4px rgba(0, 0, 0, 0.04);
  --shadow-xl:
    0 20px 50px rgba(0, 0, 0, 0.08),
    0 12px 24px rgba(0, 0, 0, 0.06),
    0 4px 8px rgba(0, 0, 0, 0.04);
}

/* Pop-out effect on hover — layered shadow + transform */
.card {
  box-shadow: var(--shadow-sm);
  transition:
    box-shadow 0.3s ease,
    transform 0.3s var(--ease-out);

  &:hover {
    box-shadow: var(--shadow-lg);
    transform: translateY(-4px);
  }
}
```

## Texture & Surface Treatment

```css
/* Subtle noise texture via SVG data URI */
.textured-surface {
  background-color: var(--color-surface);
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
}

/* Dot grid pattern */
.dot-grid {
  background-image: radial-gradient(circle, var(--color-border) 1px, transparent 1px);
  background-size: 24px 24px;
}

/* Subtle line grid */
.line-grid {
  background-image:
    linear-gradient(to right, var(--color-border) 1px, transparent 1px),
    linear-gradient(to bottom, var(--color-border) 1px, transparent 1px);
  background-size: 48px 48px;
}
```

## Clipping, Masking & Shape Effects

```css
/* Diagonal section divider */
.diagonal-section {
  clip-path: polygon(0 0, 100% 4%, 100% 100%, 0 96%);
  padding-block: 6rem;
}

/* Circular image mask */
.avatar-blob {
  clip-path: polygon(50% 0%, 80% 10%, 100% 40%, 95% 75%, 70% 100%, 30% 100%, 5% 75%, 0% 40%, 20% 10%);
}

/* Reveal on scroll with clip-path animation */
@keyframes clipReveal {
  from { clip-path: inset(0 100% 0 0); }
  to   { clip-path: inset(0 0 0 0); }
}

.reveal-line {
  animation: clipReveal 0.8s var(--ease-out) both;
  animation-timeline: view();
  animation-range: entry 20% cover 50%;
}
```

## Typography as Design

```css
/* Large display type with visual weight */
.display-heading {
  font-family: var(--font-display);
  font-size: clamp(3rem, 8vw + 1rem, 8rem);
  font-weight: 800;
  line-height: 0.95;
  letter-spacing: -0.03em;
  text-wrap: balance;
}

/* Outlined / stroke text */
.outlined-text {
  -webkit-text-stroke: 2px var(--color-text);
  color: transparent;
}

/* Mixed weight for editorial feel */
.editorial-heading {
  font-family: var(--font-display);
  font-weight: 300;

  & strong {
    font-weight: 800;
    font-style: italic;
  }
}
```

## Common Patterns

### Aspect Ratio

```css
/* Modern way */
.video {
  aspect-ratio: 16 / 9;
}

/* For images */
img {
  aspect-ratio: 16 / 9;
  object-fit: cover;
}
```

### Truncation

```css
/* Single line */
.truncate {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Multiple lines */
.line-clamp {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
```

### Smooth Scrolling

```css
html {
  scroll-behavior: smooth;
}

/* Scroll snapping */
.carousel {
  scroll-snap-type: x mandatory;
  overflow-x: auto;
}

.carousel > * {
  scroll-snap-align: start;
}
```
