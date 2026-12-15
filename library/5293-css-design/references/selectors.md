# Modern Selectors, Pseudo-classes & Pseudo-elements

Read this when the task needs advanced selection (`:has()`, `:is()`, `:where()`, `nth-child` logic, form states) or decorative pseudo-elements.

## Modern Selectors

```css
/* :is() for grouping (no specificity increase) */
:is(h1, h2, h3) {
  font-weight: 700;
  line-height: 1.2;
}

/* :where() for zero specificity */
:where(.card, .panel) > :where(h2, h3) {
  margin-top: 0;
}

/* :has() for parent selection */
.card:has(img) {
  display: grid;
  grid-template-columns: 200px 1fr;
}

.form:has(:invalid) .submit-button {
  opacity: 0.5;
  pointer-events: none;
}

/* Logical properties for internationalization */
.element {
  margin-inline-start: 1rem; /* Instead of margin-left */
  padding-block: 2rem; /* Instead of padding-top and padding-bottom */
  border-inline-end: 1px solid; /* Instead of border-right */
}
```

## Structural Pseudo-classes

```css
/* Select items without class-based overrides */
.list > li {
  border-bottom: 1px solid var(--color-border);

  &:last-child {
    border-bottom: none;
  }

  /* Alternating backgrounds */
  &:nth-child(even) {
    background: var(--color-surface-alt);
  }

  /* First N items (e.g., top 3 results) */
  &:nth-child(-n + 3) {
    font-weight: 600;
  }

  /* Every 3rd item starting at 2nd */
  &:nth-child(3n + 2) {
    accent-color: var(--color-accent);
  }

  /* Only child — no siblings */
  &:only-child {
    text-align: center;
    border-bottom: none;
  }

  /* Empty elements */
  &:empty {
    display: none;
  }
}
```

## Functional Pseudo-classes

```css
/* :is() — matches any in the list, takes highest specificity of the list */
:is(h1, h2, h3, h4) {
  font-family: var(--font-display);
  line-height: var(--leading-tight);
  text-wrap: balance;
}

/* :where() — same as :is() but zero specificity (easy to override) */
:where(article, section, aside) > :where(h2, h3) {
  margin-top: 0;
}

/* :has() — parent selector (the most powerful modern pseudo-class) */
.card:has(img) {
  display: grid;
  grid-template-columns: 200px 1fr;
}

.form-group:has(:invalid) {
  --border-color: var(--color-error);

  & .form-group__message {
    color: var(--color-error);
    display: block;
  }
}

/* :has() for layout control — sidebar detection */
main:has(+ aside) {
  grid-template-columns: 1fr 300px;
}

main:not(:has(+ aside)) {
  grid-template-columns: 1fr;
}

/* :not() — exclusion selectors */
.nav-link:not([aria-current="page"]) {
  opacity: 0.8;
}

button:not(:disabled):hover {
  background: var(--color-primary-dark);
}
```

## Form Pseudo-classes

```css
.input {
  border: 2px solid var(--color-border);
  border-radius: var(--radius-sm);
  padding: var(--space-3);
  transition: border-color 0.2s ease;

  &:focus-visible {
    outline: 3px solid var(--color-focus);
    outline-offset: 2px;
    border-color: var(--color-primary);
  }

  &:valid {
    border-color: var(--color-success);
  }

  &:invalid:not(:placeholder-shown) {
    /* Only show error after user interaction */
    border-color: var(--color-error);
  }

  &::placeholder {
    color: var(--color-text-muted);
    opacity: 1; /* Firefox fix */
  }

  &:required::after {
    content: " *";
    color: var(--color-error);
  }

  &:read-only {
    background: var(--color-surface-alt);
    cursor: default;
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
}
```

## Pseudo-elements for Visual Decoration

```css
/* Decorative line accent */
.section-title {
  position: relative;
  display: inline-block;

  &::after {
    content: "";
    position: absolute;
    bottom: -4px;
    left: 0;
    width: 60%;
    height: 3px;
    background: var(--color-accent);
    border-radius: 2px;
  }
}

/* Custom bullet points */
.features li {
  list-style: none;
  padding-left: var(--space-6);
  position: relative;

  &::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0.5em;
    width: 8px;
    height: 8px;
    background: var(--color-accent);
    border-radius: 50%;
  }
}

/* Overlay for hover effects */
.media-card {
  position: relative;

  &::before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(to top, rgba(0,0,0,0.7) 0%, transparent 50%);
    opacity: 0;
    transition: opacity 0.3s ease;
    z-index: 1;
  }

  &:hover::before {
    opacity: 1;
  }
}
```
