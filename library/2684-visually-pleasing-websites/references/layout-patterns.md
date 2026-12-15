# Layout Patterns Reference

## Table of Contents
1. Page-Level Layouts
2. Grid Systems
3. Responsive Strategies
4. Component Layout Patterns
5. Advanced Layout Techniques

---

## 1. Page-Level Layouts

### Centered Single-Column (Blog/Article)
```css
.page {
  --content-width: 720px;
  --wide-width: 1000px;
  display: grid;
  grid-template-columns:
    1fr
    min(var(--content-width), calc(100% - var(--space-8)))
    1fr;
}

.page > * {
  grid-column: 2;
}

/* Allow certain elements to break wider */
.page > .wide {
  grid-column: 1 / -1;
  max-width: var(--wide-width);
  margin-inline: auto;
  padding-inline: var(--space-4);
}

/* Full-bleed elements */
.page > .full-bleed {
  grid-column: 1 / -1;
  width: 100%;
}
```

### Asymmetric Two-Column (Sidebar + Content)
```css
.layout-sidebar {
  display: grid;
  grid-template-columns: var(--sidebar-width) 1fr;
  gap: var(--space-8);
  max-width: var(--max-width);
  margin-inline: auto;
  padding: var(--space-6);
}

/* Stack on mobile */
@media (max-width: 768px) {
  .layout-sidebar {
    grid-template-columns: 1fr;
  }
}
```

### Bento Grid (Mixed-Size Cards)
```css
.bento {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-auto-rows: minmax(200px, auto);
  gap: var(--space-4);
  max-width: var(--max-width);
  margin-inline: auto;
}

.bento-item.wide { grid-column: span 2; }
.bento-item.tall { grid-row: span 2; }
.bento-item.featured { grid-column: span 2; grid-row: span 2; }

@media (max-width: 768px) {
  .bento {
    grid-template-columns: repeat(2, 1fr);
    grid-auto-rows: minmax(150px, auto);
  }
  .bento-item.wide,
  .bento-item.featured { grid-column: span 2; }
  .bento-item.tall { grid-row: span 2; }
}

@media (max-width: 480px) {
  .bento { grid-template-columns: 1fr; }
  .bento-item.wide,
  .bento-item.featured { grid-column: span 1; }
}
```

### Full-Bleed Sections (Landing Page)
```css
.landing {
  display: flex;
  flex-direction: column;
}

.section {
  padding-block: var(--space-24);
  padding-inline: var(--space-6);
}

.section-inner {
  max-width: var(--max-width);
  margin-inline: auto;
  width: 100%;
}

/* Alternating section backgrounds */
.section:nth-child(even) {
  background-color: var(--color-surface-raised);
}

/* Hero section — extra tall */
.section-hero {
  min-height: 80vh;
  display: flex;
  align-items: center;
}
```

### Multi-Column Editorial
```css
.editorial {
  column-count: 3;
  column-gap: var(--space-8);
  column-rule: 1px solid var(--color-border);
  max-width: var(--max-width);
  margin-inline: auto;
  padding: var(--space-6);
}

.editorial h2 {
  column-span: all; /* Headings break across all columns */
  margin-block: var(--space-6);
}

.editorial .pullquote {
  column-span: all;
  font-size: var(--text-2xl);
  font-style: italic;
  border-block: 2px solid var(--color-accent);
  padding-block: var(--space-6);
  margin-block: var(--space-8);
}

@media (max-width: 1024px) { .editorial { column-count: 2; } }
@media (max-width: 640px) { .editorial { column-count: 1; } }
```

---

## 2. Grid Systems

### Auto-Fill Responsive Grid (No Breakpoints Needed)
```css
.auto-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(300px, 100%), 1fr));
  gap: var(--space-6);
}
```

### Fixed Column Grid with Named Areas
```css
.dashboard {
  display: grid;
  grid-template-columns: 250px 1fr 300px;
  grid-template-rows: auto 1fr auto;
  grid-template-areas:
    "sidebar header  aside"
    "sidebar main    aside"
    "sidebar footer  aside";
  min-height: 100vh;
  gap: 0;
}

.dashboard-header  { grid-area: header; }
.dashboard-sidebar { grid-area: sidebar; }
.dashboard-main    { grid-area: main; }
.dashboard-aside   { grid-area: aside; }
.dashboard-footer  { grid-area: footer; }

@media (max-width: 1024px) {
  .dashboard {
    grid-template-columns: 1fr;
    grid-template-areas:
      "header"
      "main"
      "footer";
  }
  .dashboard-sidebar,
  .dashboard-aside { display: none; }
}
```

### Subgrid (for aligned nested grids)
```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-6);
}

.card {
  display: grid;
  grid-template-rows: subgrid;
  grid-row: span 3; /* title, body, footer */
  gap: var(--space-4);
}
```

---

## 3. Responsive Strategies

### Fluid Typography (No Breakpoints)
```css
/* Smoothly scales between viewport widths */
:root {
  /* clamp(min, preferred, max) */
  --text-base: clamp(1rem, 0.5rem + 0.5vw, 1.125rem);
  --text-xl: clamp(1.25rem, 0.5rem + 1.5vw, 2rem);
  --text-3xl: clamp(1.875rem, 1rem + 2.5vw, 3rem);
  --text-5xl: clamp(2.5rem, 1rem + 4vw, 5rem);

  /* Fluid spacing */
  --space-section: clamp(3rem, 2rem + 5vw, 8rem);
}
```

### Container Queries (Component-Responsive)
```css
.card-container {
  container-type: inline-size;
  container-name: card;
}

.card {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

@container card (min-width: 500px) {
  .card {
    flex-direction: row;
    align-items: center;
  }
  .card-image {
    flex: 0 0 40%;
  }
}
```

### Responsive Breakpoint System
```css
/* Mobile-first breakpoints */
/* sm: 640px — large phones */
/* md: 768px — tablets */
/* lg: 1024px — small desktops */
/* xl: 1280px — large desktops */
/* 2xl: 1536px — ultra-wide */

@media (min-width: 640px) { /* sm */ }
@media (min-width: 768px) { /* md */ }
@media (min-width: 1024px) { /* lg */ }
@media (min-width: 1280px) { /* xl */ }
```

---

## 4. Component Layout Patterns

### Navigation Bar
```css
.nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-6);
  max-width: var(--max-width);
  margin-inline: auto;
}

.nav-links {
  display: flex;
  gap: var(--space-6);
  list-style: none;
}

/* Sticky with backdrop blur */
.nav-wrapper {
  position: sticky;
  top: 0;
  z-index: 100;
  background: color-mix(in srgb, var(--color-bg) 85%, transparent);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--color-border);
}
```

### Card Component
```css
.card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  transition: box-shadow var(--duration-normal) var(--ease-out),
              transform var(--duration-normal) var(--ease-out);
}

.card:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-2px);
}

.card-image {
  aspect-ratio: 16 / 9;
  object-fit: cover;
  width: 100%;
}

.card-body {
  padding: var(--space-6);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}
```

### Hero Section
```css
.hero {
  min-height: 80vh;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: var(--space-16) var(--space-6);
  position: relative;
  overflow: hidden;
}

.hero-content {
  max-width: 800px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-6);
}

.hero h1 {
  font-size: var(--text-5xl);
  font-weight: 700;
  letter-spacing: var(--tracking-tight);
  line-height: var(--leading-tight);
  text-wrap: balance;
}

.hero p {
  font-size: var(--text-xl);
  color: var(--color-text-secondary);
  max-width: 60ch;
}
```

### Feature Grid
```css
.features {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(280px, 100%), 1fr));
  gap: var(--space-8);
}

.feature {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.feature-icon {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  background: var(--color-accent-subtle);
  color: var(--color-accent);
  border-radius: var(--radius-md);
}
```

### Footer
```css
.footer {
  border-top: 1px solid var(--color-border);
  padding: var(--space-16) var(--space-6);
}

.footer-grid {
  display: grid;
  grid-template-columns: 2fr repeat(3, 1fr);
  gap: var(--space-8);
  max-width: var(--max-width);
  margin-inline: auto;
}

.footer-column {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.footer-column h3 {
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: var(--tracking-wide);
  color: var(--color-text-muted);
}

@media (max-width: 768px) {
  .footer-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 480px) {
  .footer-grid {
    grid-template-columns: 1fr;
  }
}
```

---

## 5. Advanced Layout Techniques

### CSS Scroll Snap (Horizontal Carousels)
```css
.carousel {
  display: flex;
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  gap: var(--space-4);
  padding: var(--space-4);
  scrollbar-width: none; /* Firefox */
}
.carousel::-webkit-scrollbar { display: none; }

.carousel-item {
  scroll-snap-align: start;
  flex: 0 0 min(350px, 85vw);
}
```

### Sticky Sections (Scroll-Driven Layout)
```css
.sticky-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-8);
}

.sticky-media {
  position: sticky;
  top: var(--space-8);
  align-self: start;
  height: fit-content;
}

.sticky-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-24);
}
```

### Overlap/Layered Composition
```css
.overlap-layout {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  grid-template-rows: auto;
}

.overlap-image {
  grid-column: 1 / 8;
  grid-row: 1;
}

.overlap-text {
  grid-column: 5 / -1;
  grid-row: 1;
  align-self: center;
  z-index: 1;
  background: var(--color-surface);
  padding: var(--space-8);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
}
```

### Masonry Layout (CSS-Only Approximation)
```css
/* CSS columns approach — works today */
.masonry {
  columns: 3;
  column-gap: var(--space-4);
}

.masonry-item {
  break-inside: avoid;
  margin-bottom: var(--space-4);
}

@media (max-width: 768px) { .masonry { columns: 2; } }
@media (max-width: 480px) { .masonry { columns: 1; } }
```

Note: For true masonry with precise height-based positioning, use JavaScript measurement or the Pretext library. See `advanced-text-layout.md` for details.
