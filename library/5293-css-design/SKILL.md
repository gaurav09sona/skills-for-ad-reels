---
name: css-design
description: Expert-level CSS development covering modern layout (flexbox, grid, subgrid, container queries), CSS nesting, pseudo-classes and pseudo-elements, transforms, translations, keyframe animations, complex animation sequencing, WCAG-compliant accessible styling, design tokens, modern color functions, and striking visual design strategies. Use when asked to (1) write, debug, or architect CSS, (2) implement layouts with flexbox, grid, subgrid, or container queries, (3) create animations, transitions, transforms, or animation sequences, (4) apply CSS nesting or modern selectors, (5) ensure WCAG-compliant styling and accessible visual design, (6) implement responsive or fluid design, (7) create visual effects like gradients, glassmorphism, textures, or layered compositions, or when phrases like "style", "CSS", "stylesheet", "design", "layout", "animation", "transform", "keyframe", "nesting", "pseudo", "accessible", "WCAG" appear.
---

# Expert CSS Development

Write modern, performant, maintainable, and accessible CSS following current best practices with deep knowledge of the CSS specification, browser compatibility, WCAG guidelines, and visual design craft.

## Documentation Lookup

When unsure about exact syntax, property values, browser support, or cutting-edge features, query MDN / Can I Use via the context7 MCP tool (e.g. `context7 "CSS :has() selector compatibility"`).

## Core Principles

1. **Accessible by default** — Every visual decision must meet WCAG AA. Contrast, focus, motion, and readability are not afterthoughts — they are constraints that shape the design.
2. **Mobile-first responsive design** — Start with mobile layout with fluid scaling, enhance for larger viewports.
3. **Progressive enhancement** — Core functionality works everywhere; layer modern features with `@supports`.
4. **Cascade and specificity mastery** — Understand and leverage `@layer`, `:where()`, `:is()`, and nesting — don't fight the cascade.
5. **Performance-driven** — Only animate composite properties (`transform`, `opacity`). Use `contain`, `content-visibility`, and `will-change` deliberately.
6. **Intentional visual craft** — Every value has a reason. No default-looking output. Design tokens, cohesive color systems, and purposeful typography.

## Reference Library

Open the file matching the task's domain — each holds verbatim patterns for that domain:

| When the task involves… | Read |
|---|---|
| Flexbox, grid, subgrid, container queries | `references/layout.md` |
| Component-scoped nesting (`&`, nested states/media/container queries) | `references/nesting.md` |
| `:has()`, `:is()`, `:where()`, structural/form pseudo-classes, decorative pseudo-elements | `references/selectors.md` |
| Transforms, transitions, easing, keyframes, choreography, scroll-driven, view transitions | `references/animations.md` |
| Gradients, glassmorphism, shadows, textures, clip-path, display typography, aspect-ratio/truncation/scroll-snap | `references/visual-effects.md` |
| Contrast pairings, focus indicators, motion safety, touch targets, sr-only, forced-colors | `references/accessibility.md` |
| oklch/color-mix, `@supports`, CSS reset, BEM/utility naming, file organization, loading strategies | `references/architecture.md` |
| Styling/animating inline SVG (currentColor, stroke-draw, drop-shadow) | `references/svg-styling.md` |

## Design Tokens (Custom Properties)

Use a token system on every project — it is the foundation of intentional visual craft:

```css
:root {
  /* Color system */
  --color-primary: #0066cc;
  --color-primary-dark: #004499;
  --color-surface: #ffffff;
  --color-text: #1a1a1a;
  
  /* Spacing scale */
  --space-xs: 0.25rem;
  --space-sm: 0.5rem;
  --space-md: 1rem;
  --space-lg: 2rem;
  --space-xl: 4rem;
  
  /* Typography */
  --font-sans: system-ui, -apple-system, sans-serif;
  --font-mono: 'Fira Code', monospace;
}

[data-theme="dark"] {
  --color-surface: #1a1a1a;
  --color-text: #e5e5e5;
}
```

For `oklch()`, `color-mix()`, and relative color syntax, read `references/architecture.md`.

## Cascade Layers (@layer)

Define explicit priority groups instead of escalating specificity:

```css
@layer reset, base, components, utilities;

@layer utilities {
  /* Anything here always wins, regardless of selector specificity */
  .hidden { display: none; }
}
```

## Responsive Essentials

Mobile-first breakpoints; gate all motion behind `prefers-reduced-motion`:

```css
.component {
  padding: 1rem; /* Base mobile styles */
}

@media (min-width: 768px) {
  .component { padding: 2rem; }
}

@media (min-width: 1024px) {
  .component { padding: 3rem; }
}

/* Fluid typography */
h1 {
  font-size: clamp(2rem, 4vw + 1rem, 4rem);
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #1a1a1a;
    --fg: #e5e5e5;
  }
}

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

## Animation Performance Rules

1. **Only animate `transform` and `opacity`** — these are compositor-only properties (no layout/paint)
2. **Use `will-change` sparingly** — only on elements about to animate, remove after
3. **Prefer `animation-fill-mode: both`** — holds initial and final states
4. **Use `contain: layout style paint`** on animated containers to limit browser work
5. **Always wrap in `prefers-reduced-motion: no-preference`** — animations are enhancement, not content

## Performance & Loading

- `filter` and `backdrop-filter` are expensive — use sparingly, especially over large mobile areas.
- `content-visibility: auto` skips rendering offscreen elements.
- Prefer single-class selectors (`.button`) over deep descendant or attribute-substring selectors (`div.container ul li a`, `[class*="btn-"]`) — faster matching, looser coupling.
- Inline critical CSS in `<head>`; load non-critical sheets with the `media="print" onload="this.media='all'"` trick.

## Accessibility Hard Constraints

- **Contrast:** normal text ≥ 4.5:1, large text ≥ 3:1, non-text UI ≥ 3:1 (WCAG 1.4.3 / 1.4.11). Annotate token pairings with their ratios.
- **Focus:** style `:focus-visible` with a ≥ 2px solid outline; never remove focus outlines globally.
- **Motion:** every animation has a reduced-motion alternative; nothing flashes faster than 3Hz.
- **Touch targets:** ≥ 24×24px minimum, prefer 44×44px.
- **Never rely on color alone** to convey state — pair with icon, shape, or text.

Implementation patterns for each: `references/accessibility.md`.

## Problem Solving & Debugging

Three techniques that resolve the most common CSS headaches:

**Stacking context confusion** — instead of hacking `z-index`, create an isolated stacking context:
```css
.modal-wrapper {
  isolation: isolate; /* New stacking context — z-index battles stay contained inside */
}
```

**Specificity wars** — use `@layer` to define explicit priority groups rather than escalating specificity (see above).

**Layout overflow** — when something is breaking the viewport width, find it fast:
```css
* { outline: 1px solid red; }
```
This outlines every element without affecting layout (unlike `border`). Scan visually for the element that bleeds past the edge, then remove the rule.

## Safety & Anti-Patterns

Avoid these patterns — they cause bugs, maintainability problems, or performance issues:

| Anti-pattern | Problem | Do instead |
|---|---|---|
| `!important` on arbitrary rules | Breaks the cascade; creates escalating specificity debt | Use `@layer` to control priority |
| Fixed heights on containers with text (`height: 200px`) | Text overflows at larger font sizes or zoom levels | Use `min-height` or let content define height |
| `:focus { outline: none; }` globally | Removes keyboard navigation visibility; WCAG failure | Style `:focus-visible` instead |
| Heavy `filter: blur()` or `backdrop-filter` over large mobile areas | Triggers expensive repaint on every frame; kills 60fps on mid-range devices | Limit blurred area size; test on actual mobile hardware |
| Relying on `:visited` for sensitive state | Browsers restrict `:visited` styles to color-only (prevents history sniffing) | Only use color changes; never change layout or content |
| Animating `width`, `height`, `top`, `left`, `margin` | Triggers layout recalculation on every frame | Animate `transform` and `opacity` instead |
| Deep descendant selectors (`div.container ul li a.link`) | Slow matching; tightly coupled to HTML structure | Use single class selectors |

## Workflow

1. **Accessibility first** — Define focus styles, contrast ratios, and motion preferences before visual polish
2. **Mobile-first** — Design and code for mobile, enhance for larger screens
3. **Use native nesting** — Scope styles to components; avoid flat class hierarchies
4. **Animate deliberately** — Only `transform` and `opacity`; respect `prefers-reduced-motion`
5. **Use feature queries** — Progressive enhancement with `@supports`
6. **Validate** — Check WCAG contrast, keyboard navigation, and screen reader output

## Related Skills

- **animation-specialist** — animation theory, choreography, and motion design beyond CSS mechanics
- **frontend-design** — design systems, visual hierarchy, and token architecture
- **web-accessibility** — deeper WCAG patterns beyond styling
- **svg-graphics** / **gsap** / **smil** — vector markup and imperative/scroll-linked animation when CSS falls short
