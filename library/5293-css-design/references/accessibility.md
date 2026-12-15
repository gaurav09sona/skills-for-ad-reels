# WCAG-Compliant Accessible Styling

Read this when implementing or auditing accessible styling: contrast pairings, focus indicators, motion safety, touch targets, screen-reader utilities, forced-colors/high-contrast support. The hard rules in SKILL.md always apply; this file holds the implementation patterns.

## Color Contrast (WCAG 1.4.3 / 1.4.6 / 1.4.11)

```css
:root {
  /* Annotate every pairing with its contrast ratio */
  --color-text: #1a1a1a;        /* On white: 16.75:1 — AAA ✅ */
  --color-text-muted: #595959;  /* On white: 7.01:1  — AAA ✅ */
  --color-link: #0053a0;        /* On white: 7.21:1  — AAA ✅ */
  --color-error: #c32b2b;       /* On white: 5.64:1  — AA  ✅ */
  --color-border: #767676;      /* On white: 4.54:1  — AA for non-text (1.4.11) ✅ */
}

/* Non-text contrast — UI components and graphical objects need ≥ 3:1 */
.input {
  border: 2px solid var(--color-border); /* 4.54:1 against white background ✅ */
}

.input:focus {
  outline: 3px solid var(--color-link);  /* 7.21:1 ✅ */
  outline-offset: 2px;
}
```

**Contrast rules:**
| Element | WCAG Level | Minimum Ratio |
|---------|-----------|---------------|
| Normal text (< 18pt) | AA | 4.5:1 |
| Large text (≥ 18pt or ≥ 14pt bold) | AA | 3:1 |
| Normal text | AAA | 7:1 |
| Non-text UI (borders, icons, controls) | AA (1.4.11) | 3:1 |

## Focus Indicators (WCAG 2.4.7 / 2.4.11 / 2.4.12)

```css
/* Global focus style — WCAG 2.4.12 requires ≥ 2px solid outline */
:focus-visible {
  outline: 3px solid var(--color-focus, #0053a0);
  outline-offset: 2px;
  border-radius: 2px;
}

/* Never remove focus outlines — style them instead */
/* ❌ NEVER: *:focus { outline: none; } */

/* Dark backgrounds need inverted focus rings */
.dark-section :focus-visible {
  outline-color: #ffffff;
  box-shadow: 0 0 0 2px #000000; /* Double ring for contrast on any bg */
}

/* Enhanced focus for interactive cards */
.card-link:focus-visible {
  outline: 3px solid var(--color-focus);
  outline-offset: 4px;
  box-shadow: 0 0 0 6px rgba(0, 83, 160, 0.15);
}
```

## Motion & Animation Safety (WCAG 2.3.3 / 2.3.1)

```css
/* Always provide a reduced-motion alternative */
@media (prefers-reduced-motion: no-preference) {
  .animate-in {
    animation: slideInFade 0.4s ease-out both;
  }

  .smooth-hover {
    transition: transform 0.3s ease, box-shadow 0.3s ease;
  }
}

/* Reduced motion — instant state changes only */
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

/* WCAG 2.3.1 — no flashing content faster than 3Hz */
/* Never create animations that flash more than 3 times per second */
```

## Don't Rely on Color Alone (WCAG 1.4.1)

```css
/* ❌ Color only — fails WCAG 1.4.1 */
.error { color: red; }
.success { color: green; }

/* ✅ Color + shape/icon/text — passes */
.error {
  color: var(--color-error);
  border-left: 4px solid var(--color-error);
  padding-left: var(--space-4);

  &::before {
    content: "⚠ ";  /* Visual indicator beyond color */
  }
}
```

## Touch Targets (WCAG 2.5.8)

```css
/* Minimum 24×24px (AA), prefer 44×44px for comfortable tapping */
.button,
a,
[role="button"],
input,
select {
  min-height: 44px;
  min-width: 44px;
}

/* Inline links in text — use adequate padding instead */
p a {
  padding-block: 0.25em;
  min-width: unset; /* Let text flow naturally */
}
```

## Screen Reader Utilities

```css
/* Hide visually, keep in accessibility tree */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}

/* Reveal on focus — for skip links and keyboard-only shortcuts */
.sr-only:focus,
.sr-only:focus-within {
  position: static;
  width: auto;
  height: auto;
  margin: 0;
  overflow: visible;
  clip: auto;
  white-space: normal;
}
```

## High Contrast & User Preferences

```css
/* Forced colors mode — Windows High Contrast */
@media (forced-colors: active) {
  .button {
    border: 2px solid ButtonText;
    /* ButtonText, Canvas, CanvasText, LinkText — forced color keywords */
  }

  /* Ensure custom focus styles survive forced colors */
  :focus-visible {
    outline: 3px solid Highlight;
  }
}

/* High contrast preference */
@media (prefers-contrast: more) {
  :root {
    --color-border: #000000;
    --color-text-muted: #1a1a1a; /* Promote to full contrast */
  }

  .button {
    border: 2px solid currentColor;
    font-weight: 700;
  }
}

/* Typography accessibility minimums */
body {
  font-size: clamp(1rem, 0.5vw + 0.875rem, 1.125rem); /* Never below 16px */
  line-height: 1.5;                                     /* WCAG 1.4.12 */
  letter-spacing: 0.012em;                               /* Adequate spacing */
}

p {
  max-width: 75ch; /* ~75 characters per line for readability */
}
```
