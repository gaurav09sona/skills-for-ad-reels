# Native CSS Nesting

Read this when structuring component-scoped styles with native nesting (`&`, nested media/container queries, nested pseudo-elements and states).

Nesting reduces repetition and makes the cascade explicit.

## Basic Nesting with `&`

```css
.card {
  background: var(--color-surface);
  border-radius: var(--radius-md);
  overflow: hidden;

  /* Nested element — compiles to .card .card__header */
  & .card__header {
    padding: var(--space-4) var(--space-6);
    border-bottom: 1px solid var(--color-border);
  }

  & .card__body {
    padding: var(--space-6);
  }

  /* Modifier — compiles to .card.card--featured */
  &.card--featured {
    border: 2px solid var(--color-accent);
    box-shadow: var(--shadow-lg);
  }

  /* State — compiles to .card:hover */
  &:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-2px);
  }

  /* Media query nesting */
  @media (min-width: 768px) {
    display: grid;
    grid-template-columns: 240px 1fr;

    & .card__header {
      grid-column: 1 / -1;
    }
  }
}
```

## Nesting Pseudo-elements and States

```css
.button {
  position: relative;
  padding: var(--space-3) var(--space-6);
  background: var(--color-primary);
  color: var(--color-on-primary);
  border: none;
  border-radius: var(--radius-sm);
  cursor: pointer;
  overflow: hidden;

  /* Hover */
  &:hover {
    background: var(--color-primary-dark);
  }

  /* Focus — WCAG 2.4.12 compliant */
  &:focus-visible {
    outline: 3px solid var(--color-focus);
    outline-offset: 2px;
  }

  /* Active press effect */
  &:active {
    transform: scale(0.97);
  }

  /* Disabled state */
  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    pointer-events: none;
  }

  /* Ripple pseudo-element */
  &::after {
    content: "";
    position: absolute;
    inset: 0;
    background: radial-gradient(circle, rgba(255,255,255,0.3) 10%, transparent 10%);
    background-size: 200% 200%;
    background-position: center;
    opacity: 0;
    transition: opacity 0.3s;
  }

  &:active::after {
    opacity: 1;
    background-size: 100% 100%;
  }
}
```

## Deep Nesting with Container Queries

```css
.product-card {
  container-type: inline-size;
  container-name: product;

  & .product-card__image {
    aspect-ratio: 1;
    object-fit: cover;
  }

  & .product-card__details {
    padding: var(--space-4);

    & h3 {
      font-size: var(--text-lg);
      margin-bottom: var(--space-2);
    }

    & .price {
      font-weight: 700;
      color: var(--color-accent);
    }
  }

  @container product (min-width: 400px) {
    display: grid;
    grid-template-columns: 180px 1fr;

    & .product-card__image {
      aspect-ratio: 3 / 4;
    }
  }
}
```
