# Design System Reference

## Table of Contents
1. Typography System
2. Color System
3. Spacing System
4. Design Token Architecture

---

## 1. Typography System

### Type Scale Construction

Use a consistent ratio to generate heading sizes from the base body size.

**Recommended Ratios:**
- 1.200 (Minor Third) — compact, good for data-heavy UIs
- 1.250 (Major Third) — balanced, most versatile
- 1.333 (Perfect Fourth) — editorial, generous hierarchy
- 1.500 (Perfect Fifth) — dramatic, hero-heavy landing pages

**Example Scale (base 18px, ratio 1.25):**
```css
:root {
  --text-xs: 0.72rem;    /* 11.52px */
  --text-sm: 0.875rem;   /* 14px */
  --text-base: 1.125rem; /* 18px */
  --text-lg: 1.406rem;   /* 22.5px */
  --text-xl: 1.758rem;   /* 28.13px */
  --text-2xl: 2.197rem;  /* 35.16px */
  --text-3xl: 2.747rem;  /* 43.95px */
  --text-4xl: 3.433rem;  /* 54.93px */
  --text-5xl: 4.292rem;  /* 68.67px */
}
```

**Line Height Rules:**
```css
:root {
  --leading-tight: 1.1;    /* headings, display text */
  --leading-snug: 1.3;     /* subheadings, large text */
  --leading-normal: 1.5;   /* body text default */
  --leading-relaxed: 1.65; /* small text, long-form reading */
  --leading-loose: 1.8;    /* captions, footnotes */
}
```

### Font Pairing Strategies

**Strategy 1: Contrast Pairing (serif heading + sans body)**
Best for: editorial, luxury, professional sites
```css
/* Classic editorial */
--font-display: 'Playfair Display', Georgia, serif;
--font-body: 'Source Sans 3', sans-serif;

/* Modern luxury */
--font-display: 'Cormorant Garamond', Garamond, serif;
--font-body: 'Outfit', sans-serif;

/* Bold editorial */
--font-display: 'Fraunces', serif;
--font-body: 'Commissioner', sans-serif;
```

**Strategy 2: Harmony Pairing (same family or similar classification)**
Best for: tech, SaaS, minimalist sites
```css
/* Geometric harmony */
--font-display: 'Space Grotesk', sans-serif; /* Use sparingly, popular */
--font-body: 'General Sans', sans-serif;

/* Humanist harmony */
--font-display: 'Cabinet Grotesk', sans-serif;
--font-body: 'Satoshi', sans-serif;

/* Monospace tech */
--font-display: 'JetBrains Mono', monospace;
--font-body: 'IBM Plex Sans', sans-serif;
```

**Strategy 3: Expressive Pairing (distinctive display + neutral body)**
Best for: creative, portfolio, brand-heavy sites
```css
/* Playful */
--font-display: 'Bricolage Grotesque', sans-serif;
--font-body: 'Plus Jakarta Sans', sans-serif;

/* Geometric bold */
--font-display: 'Clash Display', sans-serif;
--font-body: 'Switzer', sans-serif;

/* Retro modern */
--font-display: 'Syne', sans-serif;
--font-body: 'DM Sans', sans-serif;
```

**Avoid Overused Combinations:**
- Inter + anything (overused in AI-generated sites)
- Poppins + Roboto (generic startup look)
- Montserrat + Open Sans (dated)

### Font Loading Best Practices

```html
<!-- Preload critical fonts -->
<link rel="preload" href="/fonts/display.woff2" as="font" type="font/woff2" crossorigin>

<!-- Google Fonts with display=swap -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,100..900;1,9..144,100..900&family=Commissioner:wght@100..900&display=swap" rel="stylesheet">
```

```css
/* Font-display strategy */
@font-face {
  font-family: 'Display Font';
  src: url('/fonts/display.woff2') format('woff2');
  font-weight: 100 900;
  font-display: swap;
}
```

### Typography Enhancement

```css
/* Base typography reset and enhancement */
body {
  font-family: var(--font-body);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-rendering: optimizeLegibility;
  font-feature-settings: 'kern' 1, 'liga' 1;
}

/* Headings */
h1, h2, h3, h4, h5, h6 {
  font-family: var(--font-display);
  line-height: var(--leading-tight);
  text-wrap: balance; /* Prevents orphans in headings */
}

/* Body text */
p {
  max-width: 65ch; /* Comfortable reading width */
  text-wrap: pretty; /* Better line breaking */
}

/* Tabular numbers for data */
.tabular-nums {
  font-variant-numeric: tabular-nums;
}
```

---

## 2. Color System

### Palette Construction Methods

**Method 1: HSL-Based System**
Pick one hue, then derive the full palette through saturation and lightness shifts.
```css
:root {
  /* Primary — single hue, varying lightness */
  --primary-50: hsl(220, 60%, 97%);
  --primary-100: hsl(220, 55%, 93%);
  --primary-200: hsl(220, 55%, 85%);
  --primary-300: hsl(220, 55%, 72%);
  --primary-400: hsl(220, 55%, 60%);
  --primary-500: hsl(220, 55%, 50%); /* Base */
  --primary-600: hsl(220, 55%, 42%);
  --primary-700: hsl(220, 55%, 34%);
  --primary-800: hsl(220, 55%, 26%);
  --primary-900: hsl(220, 55%, 18%);
  --primary-950: hsl(220, 55%, 10%);
}
```

**Method 2: OKLCH-Based System (Modern)**
Perceptually uniform — colors at the same lightness actually LOOK the same brightness.
```css
:root {
  --primary-50: oklch(0.97 0.02 250);
  --primary-100: oklch(0.93 0.04 250);
  --primary-200: oklch(0.85 0.08 250);
  --primary-300: oklch(0.75 0.12 250);
  --primary-400: oklch(0.65 0.16 250);
  --primary-500: oklch(0.55 0.18 250); /* Base */
  --primary-600: oklch(0.48 0.16 250);
  --primary-700: oklch(0.40 0.14 250);
  --primary-800: oklch(0.32 0.10 250);
  --primary-900: oklch(0.24 0.08 250);
}
```

### Semantic Color Tokens

Always map raw palette values to semantic tokens:
```css
:root {
  /* Surfaces */
  --color-bg: var(--neutral-50);
  --color-surface: white;
  --color-surface-raised: var(--neutral-100);
  --color-surface-overlay: var(--neutral-900 / 0.6);

  /* Text */
  --color-text: var(--neutral-900);
  --color-text-secondary: var(--neutral-600);
  --color-text-muted: var(--neutral-400);
  --color-text-inverse: white;

  /* Interactive */
  --color-accent: var(--primary-500);
  --color-accent-hover: var(--primary-600);
  --color-accent-subtle: var(--primary-100);

  /* Feedback */
  --color-success: oklch(0.55 0.15 145);
  --color-warning: oklch(0.70 0.15 80);
  --color-error: oklch(0.55 0.18 25);
  --color-info: oklch(0.55 0.15 250);

  /* Borders */
  --color-border: var(--neutral-200);
  --color-border-strong: var(--neutral-400);
}
```

### Dark Theme Token Swap

Don't invert — remap:
```css
@media (prefers-color-scheme: dark) {
  :root {
    --color-bg: var(--neutral-950);
    --color-surface: var(--neutral-900);
    --color-surface-raised: var(--neutral-800);
    --color-text: var(--neutral-100);
    --color-text-secondary: var(--neutral-300);
    --color-text-muted: var(--neutral-500);
    --color-border: var(--neutral-800);
    --color-border-strong: var(--neutral-600);

    /* Reduce accent intensity in dark mode */
    --color-accent: var(--primary-400);
    --color-accent-hover: var(--primary-300);
  }
}
```

### Pre-Built Palettes (Curated Starting Points)

**Warm Minimal:**
```css
--bg: #FAF8F5; --surface: #FFFFFF; --text: #2D2A26;
--accent: #C7522A; --muted: #9B9590; --border: #E8E4DF;
```

**Cool Professional:**
```css
--bg: #F4F7FA; --surface: #FFFFFF; --text: #1A2332;
--accent: #2563EB; --muted: #8492A6; --border: #DDE3EB;
```

**Dark Luxury:**
```css
--bg: #0A0A0A; --surface: #161616; --text: #EDEDED;
--accent: #D4A853; --muted: #6B6B6B; --border: #2A2A2A;
```

**Earthy Organic:**
```css
--bg: #F5F0E8; --surface: #FFFDF7; --text: #3D3428;
--accent: #5E7A52; --muted: #A39882; --border: #DDD5C7;
```

**Vibrant Bold:**
```css
--bg: #0D0D0D; --surface: #1A1A1A; --text: #FFFFFF;
--accent: #FF4D4D; --muted: #888888; --border: #333333;
```

---

## 3. Spacing System

### Scale Construction

Use a base unit (typically 4px or 8px) and multiply:
```css
:root {
  --space-0: 0;
  --space-1: 0.25rem;  /* 4px */
  --space-2: 0.5rem;   /* 8px */
  --space-3: 0.75rem;  /* 12px */
  --space-4: 1rem;     /* 16px */
  --space-5: 1.25rem;  /* 20px */
  --space-6: 1.5rem;   /* 24px */
  --space-8: 2rem;     /* 32px */
  --space-10: 2.5rem;  /* 40px */
  --space-12: 3rem;    /* 48px */
  --space-16: 4rem;    /* 64px */
  --space-20: 5rem;    /* 80px */
  --space-24: 6rem;    /* 96px */
  --space-32: 8rem;    /* 128px */
}
```

### Spacing Application Rules

- **Section padding**: `--space-16` to `--space-24` (generous vertical breathing room)
- **Card padding**: `--space-6` to `--space-8`
- **Inline element gaps**: `--space-2` to `--space-4`
- **Form field spacing**: `--space-4` to `--space-6`
- **Between text blocks**: `--space-4` (paragraphs), `--space-8` (between sections)
- **Page max-width**: 1200px–1400px for marketing sites, 900px–1000px for content/blog

### Border Radius Scale

Match the spatial rhythm:
```css
:root {
  --radius-sm: 0.25rem;   /* 4px — buttons, inputs */
  --radius-md: 0.5rem;    /* 8px — cards, containers */
  --radius-lg: 0.75rem;   /* 12px — modals, larger cards */
  --radius-xl: 1rem;      /* 16px — hero elements */
  --radius-2xl: 1.5rem;   /* 24px — feature cards */
  --radius-full: 9999px;  /* pills, avatars */
}
```

### Shadow Scale

```css
:root {
  --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
  --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.07), 0 2px 4px -2px rgb(0 0 0 / 0.05);
  --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.08), 0 4px 6px -4px rgb(0 0 0 / 0.04);
  --shadow-xl: 0 20px 25px -5px rgb(0 0 0 / 0.08), 0 8px 10px -6px rgb(0 0 0 / 0.04);
  --shadow-2xl: 0 25px 50px -12px rgb(0 0 0 / 0.15);
  --shadow-inner: inset 0 2px 4px 0 rgb(0 0 0 / 0.05);
}
```

---

## 4. Design Token Architecture

### Complete Token Template

Copy this as a starting point for any project:
```css
:root {
  /* ── Typography ── */
  --font-display: 'Your Display Font', serif;
  --font-body: 'Your Body Font', sans-serif;
  --font-mono: 'Your Mono Font', monospace;

  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-lg: 1.125rem;
  --text-xl: 1.25rem;
  --text-2xl: 1.5rem;
  --text-3xl: 1.875rem;
  --text-4xl: 2.25rem;
  --text-5xl: 3rem;

  --leading-tight: 1.15;
  --leading-normal: 1.5;
  --leading-relaxed: 1.65;

  --tracking-tight: -0.02em;
  --tracking-normal: 0;
  --tracking-wide: 0.05em;

  /* ── Colors ── */
  --color-bg: #FAFAF9;
  --color-surface: #FFFFFF;
  --color-text: #1C1917;
  --color-text-secondary: #57534E;
  --color-text-muted: #A8A29E;
  --color-accent: #2563EB;
  --color-accent-hover: #1D4ED8;
  --color-border: #E7E5E4;

  /* ── Spacing ── */
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-6: 1.5rem;
  --space-8: 2rem;
  --space-12: 3rem;
  --space-16: 4rem;
  --space-24: 6rem;

  /* ── Radius ── */
  --radius-sm: 0.25rem;
  --radius-md: 0.5rem;
  --radius-lg: 0.75rem;
  --radius-xl: 1rem;
  --radius-full: 9999px;

  /* ── Shadows ── */
  --shadow-sm: 0 1px 2px rgb(0 0 0 / 0.05);
  --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.07);
  --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.08);

  /* ── Motion ── */
  --duration-fast: 150ms;
  --duration-normal: 250ms;
  --duration-slow: 400ms;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);

  /* ── Layout ── */
  --max-width: 1200px;
  --content-width: 720px;
  --sidebar-width: 280px;
}
```
