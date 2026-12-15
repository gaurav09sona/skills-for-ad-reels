# SVG Styling

Read this when styling or animating inline SVGs with CSS: `currentColor` theming, stroke-draw animations, per-path targeting, drop-shadow on vector shapes.

Targeting SVG segments via classes gives you hover states, drawn stroke animations, and filter effects — all without JavaScript.

```css
/* currentColor — makes icons theme-aware by inheriting the text color */
.icon {
  fill: currentColor;
  width: 1.5em;
  height: 1.5em;
}

/* Target individual SVG paths/shapes by class */
.logo-mark .primary-path {
  fill: var(--color-primary);
  transition: fill 0.3s ease;
}

.logo-mark:hover .primary-path {
  fill: var(--color-primary-dark);
}

/* Stroke draw animation — set pathLength="1" in HTML to normalize distances */
@keyframes drawStroke {
  from { stroke-dashoffset: 1; }
  to   { stroke-dashoffset: 0; }
}

.animated-path {
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  vector-effect: non-scaling-stroke; /* consistent stroke width at any scale */
  animation: drawStroke 1s var(--ease-out) forwards;
}

/* drop-shadow respects SVG alpha channel — box-shadow does not */
.icon:hover {
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.3));
}

/* Interactive SVG button — CSS nesting + custom property for timing */
.btn {
  --icon-speed: 0.3s;
  display: flex;
  align-items: center;
  gap: 0.5rem;

  & svg {
    transition: transform var(--icon-speed) ease;
    fill: currentColor;
  }

  &:hover svg {
    transform: rotate(15deg) scale(1.1);
  }
}
```

**Key patterns:**
- Use `currentColor` for fills that automatically follow the element's `color` — no extra variables needed
- Avoid inline `fill` attributes on SVG shapes — CSS can't override them without `!important`
- Use `vector-effect: non-scaling-stroke` to keep stroke widths consistent when the SVG scales
- Use `filter: drop-shadow()` rather than `box-shadow` on SVGs — it follows the shape's alpha channel
- Set `pathLength="1"` on SVG `<path>` elements to normalize `stroke-dasharray` distances to 0–1
