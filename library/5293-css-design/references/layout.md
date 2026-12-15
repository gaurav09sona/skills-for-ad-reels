# Layout Patterns

Read this when the task involves page or component layout: flexbox, grid, subgrid, or container queries.

## Flexbox for One-Dimensional Layouts

```css
/* Common flex patterns */
.container {
  display: flex;
  gap: 1rem; /* Prefer gap over margins for spacing */
}

/* Center content */
.centered {
  display: flex;
  justify-content: center;
  align-items: center;
}

/* Responsive flex wrapping */
.flex-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

.flex-wrap > * {
  flex: 1 1 300px; /* Grow, shrink, basis */
}

/* Common flex utilities */
.flex-1 { flex: 1; }
.flex-none { flex: none; }
.flex-auto { flex: auto; }
```

## Grid for Two-Dimensional Layouts

```css
/* Responsive grid with auto-fit */
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
}

/* Named grid areas for semantic layouts */
.layout {
  display: grid;
  grid-template-areas:
    "header header"
    "sidebar main"
    "footer footer";
  grid-template-columns: 250px 1fr;
  grid-template-rows: auto 1fr auto;
  min-height: 100vh;
}

.header { grid-area: header; }
.sidebar { grid-area: sidebar; }
.main { grid-area: main; }
.footer { grid-area: footer; }

/* Dense packing for masonry-like layouts */
.masonry {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  grid-auto-flow: dense;
  gap: 1rem;
}
```

## Subgrid — Inherited Track Sizing

Subgrid lets children align to a parent grid's tracks, solving the "cards with different height content" problem:

```css
/* Parent defines the column tracks */
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 2rem;
}

/* Each card inherits parent row tracks — all titles, bodies, and footers align */
.card {
  display: grid;
  grid-row: span 3;  /* Occupy 3 row tracks */
  grid-template-rows: subgrid;
  gap: 0;
}

/* Subgrid for sidebar + content alignment */
.layout {
  display: grid;
  grid-template-columns: 280px 1fr;
  grid-template-rows: auto 1fr auto;
}

.sidebar {
  grid-row: 1 / -1;
  display: grid;
  grid-template-rows: subgrid; /* Sidebar rows match main rows */
}
```

## Advanced Flexbox Patterns

```css
/* Holy Grail — sticky footer without min-height hacks */
body {
  display: flex;
  flex-direction: column;
  min-height: 100dvh; /* Dynamic viewport height for mobile browsers */
}

main {
  flex: 1; /* Grows to fill available space, footer stays at bottom */
}

/* Intrinsic sizing — let content decide */
.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;

  & > * {
    flex: 0 1 auto; /* Don't grow, shrink if needed, size to content */
  }
}

/* Equal-height columns regardless of content */
.features {
  display: flex;
  gap: 2rem;

  & > * {
    flex: 1;           /* Equal widths */
    display: flex;
    flex-direction: column;
  }

  & > * > :last-child {
    margin-top: auto;  /* Push last element (e.g., CTA) to bottom */
  }
}
```

## Container Queries (Modern Alternative to Media Queries)

```css
/* Container query setup */
.card-container {
  container-type: inline-size;
  container-name: card;
}

/* Query the container, not the viewport */
@container card (min-width: 400px) {
  .card {
    display: grid;
    grid-template-columns: 150px 1fr;
  }
}

@container card (min-width: 600px) {
  .card {
    grid-template-columns: 200px 1fr;
  }
}
```
