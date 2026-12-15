# Transforms, Animations & Motion Design

Read this when the task involves motion: transforms, transitions, easing, keyframes, choreographed sequences, scroll-driven animations, or view transitions. The performance rules in SKILL.md always apply; this file holds the mechanics.

For comprehensive animation theory, sequencing strategies, and advanced techniques, see the animation-specialist skill.

## CSS Transforms — The Foundation

Transforms are GPU-accelerated and don't trigger layout or paint. They are the primary tool for performant visual motion.

```css
/* 2D Transforms — translate, rotate, scale, skew */
.element {
  /* Individual transform properties (modern — easier to animate independently) */
  translate: 0 -8px;
  rotate: 3deg;
  scale: 1.05;
}

/* Combined transform function (wide support) */
.element-classic {
  transform: translateY(-8px) rotate(3deg) scale(1.05);
}

/* Transform origin controls the pivot point */
.door {
  transform-origin: left center;
  transition: transform 0.6s cubic-bezier(0.4, 0, 0.2, 1);

  &:hover {
    transform: perspective(800px) rotateY(-25deg);
  }
}

/* 3D Transforms */
.scene {
  perspective: 1000px;           /* Creates depth for child elements */
  perspective-origin: center;
}

.card-3d {
  transform-style: preserve-3d;  /* Children exist in 3D space */
  transition: transform 0.6s ease;

  &:hover {
    transform: rotateY(15deg) rotateX(-5deg);
  }

  /* Card back face */
  & .back {
    transform: rotateY(180deg);
    backface-visibility: hidden;
    position: absolute;
    inset: 0;
  }
}
```

## Transitions — State-to-State Motion

```css
/* Transition only compositor-friendly properties for 60fps */
.button {
  background: var(--color-primary);
  color: var(--color-on-primary);
  border-radius: var(--radius-sm);
  
  /* ✅ Only transform + opacity — GPU optimized */
  transition:
    transform 0.2s cubic-bezier(0.4, 0, 0.2, 1),
    opacity 0.2s ease,
    box-shadow 0.2s ease;

  &:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
  }

  &:active {
    transform: translateY(0) scale(0.97);
    transition-duration: 0.1s;  /* Faster snap on press */
  }
}

/* Staggered transitions on child elements */
.nav-list > li {
  opacity: 0;
  transform: translateX(-12px);
  transition:
    opacity 0.3s ease,
    transform 0.3s ease;

  /* Each item delays slightly more than the last */
  &:nth-child(1) { transition-delay: 0.05s; }
  &:nth-child(2) { transition-delay: 0.10s; }
  &:nth-child(3) { transition-delay: 0.15s; }
  &:nth-child(4) { transition-delay: 0.20s; }
  &:nth-child(5) { transition-delay: 0.25s; }
}

.nav-list.is-open > li {
  opacity: 1;
  transform: translateX(0);
}
```

## Easing Functions — The Key to Natural Motion

```css
:root {
  /* Named easings for consistent motion language */
  --ease-out: cubic-bezier(0.0, 0.0, 0.2, 1);        /* Decelerating — entering */
  --ease-in: cubic-bezier(0.4, 0.0, 1, 1);            /* Accelerating — exiting */
  --ease-in-out: cubic-bezier(0.4, 0.0, 0.2, 1);      /* Standard — moving */
  --ease-bounce: cubic-bezier(0.34, 1.56, 0.64, 1);   /* Overshoot — playful */
  --ease-spring: cubic-bezier(0.175, 0.885, 0.32, 1.275); /* Spring — elastic snap */
  --ease-smooth: cubic-bezier(0.45, 0, 0.55, 1);      /* Smooth sine — subtle */

  /* Duration scale */
  --duration-instant: 100ms;
  --duration-fast: 200ms;
  --duration-normal: 300ms;
  --duration-slow: 500ms;
  --duration-slower: 800ms;
}

/* Use ease-out for enter, ease-in for exit */
.modal {
  &.entering {
    animation: fadeScaleIn 0.3s var(--ease-out) both;
  }

  &.exiting {
    animation: fadeScaleOut 0.2s var(--ease-in) both;
  }
}

/* Spring easing for interactive feedback */
.toggle {
  transition: transform 0.4s var(--ease-spring);

  &:active {
    transform: scale(0.9);
  }
}
```

## Keyframe Animations — Complex Motion

```css
/* Multi-step entrance with personality */
@keyframes slideUpFadeIn {
  0% {
    opacity: 0;
    transform: translateY(30px) scale(0.96);
    filter: blur(4px);
  }
  60% {
    opacity: 1;
    filter: blur(0px);
  }
  100% {
    opacity: 1;
    transform: translateY(0) scale(1);
    filter: blur(0px);
  }
}

/* Breathing glow — subtle ambient motion */
@keyframes breathe {
  0%, 100% {
    box-shadow: 0 0 20px rgba(59, 91, 219, 0.15);
  }
  50% {
    box-shadow: 0 0 40px rgba(59, 91, 219, 0.35);
  }
}

/* Typewriter cursor blink */
@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.cursor {
  animation: blink 1s step-end infinite;
}

/* Skeleton loading shimmer */
@keyframes shimmer {
  0% {
    background-position: -200% 0;
  }
  100% {
    background-position: 200% 0;
  }
}

.skeleton {
  background: linear-gradient(
    90deg,
    var(--color-surface-alt) 25%,
    var(--color-surface) 37%,
    var(--color-surface-alt) 63%
  );
  background-size: 200% 100%;
  animation: shimmer 1.5s ease-in-out infinite;
  border-radius: var(--radius-sm);
}

/* Elastic bounce entrance */
@keyframes bounceIn {
  0% {
    opacity: 0;
    transform: scale(0.3);
  }
  50% {
    opacity: 1;
    transform: scale(1.05);
  }
  70% {
    transform: scale(0.95);
  }
  100% {
    opacity: 1;
    transform: scale(1);
  }
}
```

## Complex Animation Sequences — Orchestration

Coordinate multiple animations to create choreographed motion:

```css
/* Staggered card entrance — each card enters in sequence */
.card-grid > .card {
  opacity: 0;
  animation: slideUpFadeIn 0.5s var(--ease-out) both;

  /* CSS custom properties for dynamic stagger */
  animation-delay: calc(var(--i, 0) * 80ms);
}

/* Set stagger index via inline style: style="--i: 0", style="--i: 1", etc. */
/* Or with nth-child for static grids: */
.card-grid > .card:nth-child(1) { --i: 0; }
.card-grid > .card:nth-child(2) { --i: 1; }
.card-grid > .card:nth-child(3) { --i: 2; }
.card-grid > .card:nth-child(4) { --i: 3; }
.card-grid > .card:nth-child(5) { --i: 4; }
.card-grid > .card:nth-child(6) { --i: 5; }

/* Hero section — sequenced entrance of multiple elements */
@keyframes heroTitle {
  from { opacity: 0; transform: translateY(40px); }
  to   { opacity: 1; transform: translateY(0); }
}

@keyframes heroSubtitle {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}

@keyframes heroCTA {
  from { opacity: 0; transform: translateY(16px) scale(0.95); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes heroDivider {
  from { transform: scaleX(0); }
  to   { transform: scaleX(1); }
}

.hero {
  & h1 {
    opacity: 0;
    animation: heroTitle 0.7s var(--ease-out) 0.1s both;
  }

  & .divider {
    transform-origin: left;
    animation: heroDivider 0.5s var(--ease-out) 0.4s both;
  }

  & p {
    opacity: 0;
    animation: heroSubtitle 0.5s var(--ease-out) 0.6s both;
  }

  & .cta {
    opacity: 0;
    animation: heroCTA 0.5s var(--ease-spring) 0.9s both;
  }
}

/* Sequenced list reveal with stagger */
@keyframes listItemIn {
  from {
    opacity: 0;
    transform: translateX(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.feature-list > li {
  animation: listItemIn 0.4s var(--ease-out) both;
  animation-delay: calc(0.15s + var(--i, 0) * 0.08s);
}
```

## Scroll-Driven Animations

```css
/* Scroll progress indicator */
@keyframes scrollProgress {
  from { transform: scaleX(0); }
  to   { transform: scaleX(1); }
}

.progress-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--color-accent);
  transform-origin: left;
  animation: scrollProgress linear;
  animation-timeline: scroll(root);
}

/* Fade in as element enters viewport */
@keyframes scrollFadeIn {
  from {
    opacity: 0;
    transform: translateY(40px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.scroll-reveal {
  animation: scrollFadeIn ease-out both;
  animation-timeline: view();
  animation-range: entry 10% cover 40%;
}

/* Parallax effect via scroll timeline */
@keyframes parallax {
  from { transform: translateY(-50px); }
  to   { transform: translateY(50px); }
}

.parallax-bg {
  animation: parallax linear;
  animation-timeline: scroll();
}
```

## View Transitions API

```css
/* Smooth page transitions */
::view-transition-old(root),
::view-transition-new(root) {
  animation-duration: 0.3s;
}

/* Named element transitions — shared element animation */
.hero-image {
  view-transition-name: hero;
}

::view-transition-old(hero) {
  animation: fadeOut 0.3s var(--ease-in) both;
}

::view-transition-new(hero) {
  animation: fadeIn 0.3s var(--ease-out) both;
}
```
