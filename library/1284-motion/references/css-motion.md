# CSS Motion — /motion

Read this before implementing CSS-based animations and transitions.

---

## Table of Contents
1. When CSS is the right tool
2. Transitions vs. animations
3. Easing — the vocabulary of movement
4. Performant properties
5. Choreography with delays and stagger
6. Hover, focus, and interaction states
7. Page entry choreography
8. Reduced motion

---

## 1. When CSS Is the Right Tool

CSS handles most motion in product interfaces. Reach for CSS first and JavaScript only when CSS can't do it.

**CSS is right for:**
- Hover/focus/active state changes
- Element entrances on page load (with `@keyframes`)
- Simple scroll-triggered reveals (with IntersectionObserver adding a class)
- Layout transitions (grid/flex changes with `transition`)
- Loading/skeleton animations
- Toggling visibility with spatial animation

**CSS is wrong for:**
- Complex orchestrated sequences with dependencies between elements
- Physics-based motion (spring, momentum, friction)
- Animations that need to pause, reverse, or seek to a specific point
- Anything that needs to respond to real-time data per frame

---

## 2. Transitions vs. Animations

**Transitions**: Between two states. Triggered by a property change (class toggle, pseudo-class, media query).

```css
.card {
  transform: translateY(0);
  transition: transform 250ms ease-out;
}

.card:hover {
  transform: translateY(-4px);
}
```

**Animations**: Multi-step or auto-playing. Defined with `@keyframes`, triggered by class or on load.

```css
@keyframes fadeSlideIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.hero-title {
  animation: fadeSlideIn 500ms ease-out both;
}
```

**Rule of thumb**: If it has two states, use a transition. If it has more than two states or plays on its own, use an animation.

---

## 3. Easing — The Vocabulary of Movement

Easing determines character. The same duration with different easing feels completely different.

**Built-in curves:**
- `ease-out` (deceleration) — arriving, entering, landing. The most common curve for entrances.
- `ease-in` (acceleration) — leaving, exiting, departing. Use for exits.
- `ease-in-out` — symmetrical movement. Use for elements that move from one position to another without entering or leaving.
- `linear` — mechanical, constant. Use for progress bars, loading spinners, or atmospheric loops. Almost never for UI transitions.

**Custom cubic-bezier curves:**
```css
/* Confident entrance — fast start, gentle settle */
--ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);

/* Quick exit — slow start, fast departure */
--ease-in-expo: cubic-bezier(0.7, 0, 0.84, 0);

/* Smooth position change */
--ease-in-out-quad: cubic-bezier(0.45, 0, 0.55, 1);

/* Slight overshoot — playful, bouncy feel */
--ease-out-back: cubic-bezier(0.34, 1.56, 0.64, 1);
```

**Define your easing as CSS custom properties** at the project level. This creates consistency:

```css
:root {
  --ease-enter: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-exit: cubic-bezier(0.7, 0, 0.84, 0);
  --ease-move: cubic-bezier(0.45, 0, 0.55, 1);
  --ease-bounce: cubic-bezier(0.34, 1.56, 0.64, 1);
}
```

---

## 4. Performant Properties

Only two CSS properties are consistently composited on the GPU without triggering layout or paint:

- **`transform`** — translate, scale, rotate, skew
- **`opacity`** — fade in/out

Everything else triggers either layout (reflow) or paint (repaint), which are expensive.

**Composited (fast):**
```css
/* These run on the GPU compositor */
transform: translateX(100px);
transform: scale(1.1);
transform: rotate(45deg);
opacity: 0.5;
```

**Layout-triggering (slow — avoid animating):**
```css
/* These cause reflow */
width, height, padding, margin, top, left, right, bottom,
font-size, line-height, border-width
```

**Paint-triggering (medium — avoid if possible):**
```css
/* These cause repaint but not reflow */
background-color, color, box-shadow, border-radius,
outline, background-image
```

**Practical example — animating a card lift:**
```css
/* WRONG — animates box-shadow (paint) and margin (layout) */
.card:hover {
  box-shadow: 0 8px 24px rgba(0,0,0,0.15);
  margin-top: -4px;
}

/* RIGHT — uses transform for position, pseudo-element for shadow */
.card {
  transition: transform 200ms var(--ease-enter);
}
.card::after {
  content: '';
  position: absolute;
  inset: 0;
  box-shadow: 0 8px 24px rgba(0,0,0,0.15);
  opacity: 0;
  transition: opacity 200ms var(--ease-enter);
  border-radius: inherit;
  pointer-events: none;
}
.card:hover {
  transform: translateY(-4px);
}
.card:hover::after {
  opacity: 1;
}
```

---

## 5. Choreography with Delays and Stagger

### Stagger pattern — sibling elements entering in sequence

```css
.list-item {
  opacity: 0;
  transform: translateY(16px);
  transition: opacity 400ms ease-out, transform 400ms ease-out;
}

.list-item.in-view {
  opacity: 1;
  transform: translateY(0);
}

/* Stagger with nth-child */
.list-item:nth-child(1) { transition-delay: 0ms; }
.list-item:nth-child(2) { transition-delay: 60ms; }
.list-item:nth-child(3) { transition-delay: 120ms; }
.list-item:nth-child(4) { transition-delay: 180ms; }
```

For dynamic lists, use CSS custom properties set via JS:

```javascript
items.forEach((item, i) => {
  item.style.setProperty('--delay', `${i * 60}ms`);
});
```

```css
.list-item {
  transition-delay: var(--delay, 0ms);
}
```

### Choreography pattern — different elements, coordinated timing

```css
.hero-title {
  animation: fadeSlideIn 500ms var(--ease-enter) both;
  animation-delay: 0ms;
}

.hero-subtitle {
  animation: fadeSlideIn 500ms var(--ease-enter) both;
  animation-delay: 150ms;
}

.hero-cta {
  animation: fadeSlideIn 400ms var(--ease-enter) both;
  animation-delay: 300ms;
}
```

The delays should follow content hierarchy: title first (most important), then subtitle, then call to action.

---

## 6. Hover, Focus, and Interaction States

Every interactive element should respond to interaction. The response should feel physical.

```css
/* Button — press feels like pushing */
.button {
  transition: transform 100ms ease-out;
}
.button:hover {
  transform: translateY(-1px);
}
.button:active {
  transform: translateY(1px) scale(0.98);
  transition-duration: 50ms;
}

/* Link — underline draws in */
.link {
  text-decoration: none;
  background-image: linear-gradient(currentColor, currentColor);
  background-size: 0% 1px;
  background-position: left bottom;
  background-repeat: no-repeat;
  transition: background-size 300ms ease-out;
}
.link:hover {
  background-size: 100% 1px;
}
```

**Focus states must be visible and designed:**
```css
.interactive:focus-visible {
  outline: 2px solid var(--focus-color);
  outline-offset: 3px;
  border-radius: 2px;
  transition: outline-offset 100ms ease-out;
}
```

---

## 7. Page Entry Choreography

The first impression. Elements should appear in reading order with rhythmic stagger.

```css
/* Define the animation once */
@keyframes pageEnter {
  from {
    opacity: 0;
    transform: translateY(24px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Apply with stagger — top to bottom, primary to secondary */
.page-enter {
  animation: pageEnter 600ms var(--ease-enter) both;
}

/* Assign delays by content priority */
[data-enter="1"] { animation-delay: 0ms; }
[data-enter="2"] { animation-delay: 100ms; }
[data-enter="3"] { animation-delay: 200ms; }
[data-enter="4"] { animation-delay: 300ms; }
```

**Total choreography time**: Keep the full entrance sequence under 800ms. After 800ms, the user is waiting, not watching.

---

## 8. Reduced Motion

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

This is the nuclear option. For more nuance, disable specific animations while keeping instantaneous state changes:

```css
@media (prefers-reduced-motion: reduce) {
  .scroll-reveal {
    opacity: 1;
    transform: none;
    transition: none;
  }
  
  /* Keep instant feedback for interactions */
  .button:hover {
    /* Color change is fine — no motion */
    background-color: var(--hover-bg);
  }
  .button:active {
    transform: none; /* Remove the press animation */
  }
}
```
