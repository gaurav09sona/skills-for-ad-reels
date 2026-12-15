---
name: visually-pleasing-websites
description: Build visually stunning, production-grade websites with exceptional design quality and advanced layout techniques. Use this skill whenever the user asks to create, design, build, or improve a website, landing page, web app, portfolio, blog, or any web-based interface — especially when visual quality, aesthetics, or "make it look good/beautiful/professional" is mentioned. Also trigger when the user asks for advanced text layout, masonry grids, magazine-style layouts, chat bubble UIs, virtualized lists, responsive typography, or any layout that pushes beyond standard CSS patterns. This skill covers the full spectrum from design thinking to code implementation, including typography, color systems, spatial composition, motion design, performance optimization, and cutting-edge text measurement techniques. Use it even when the user simply says "build me a website" — visual quality should never be an afterthought.
---

# Visually Pleasing Websites

A comprehensive skill for building websites that are visually striking, technically excellent, and architecturally sound. This skill combines deep design-system thinking with advanced layout engineering — including next-generation text measurement techniques that unlock layouts CSS alone cannot achieve.

---

## When You Receive a Request

Before writing any code, run through this sequence:

### 1. Understand the Brief

Extract or infer:
- **Purpose**: What does this site need to accomplish? (sell, inform, showcase, convert, entertain)
- **Audience**: Who will use it? (developers, consumers, enterprise, creative professionals)
- **Brand Tone**: What feeling should it evoke? (luxury, playful, technical, warm, bold, minimal)
- **Content Type**: What's the primary content? (text-heavy, image-heavy, data, product, editorial)
- **Constraints**: Framework preference, performance targets, accessibility requirements, deployment target

### 2. Choose a Design Direction

Commit to a SPECIFIC aesthetic. Never default to generic. Pick from (or blend):

| Direction | Characteristics |
|-----------|----------------|
| Brutalist/Raw | Exposed structure, monospace type, raw borders, system colors |
| Editorial/Magazine | Multi-column text flow, serif typography, pull quotes, editorial grid |
| Luxury/Refined | Generous whitespace, restrained palette, thin serifs, subtle motion |
| Playful/Toy-like | Rounded shapes, saturated colors, bouncy animations, hand-drawn elements |
| Retro-Futuristic | CRT effects, neon accents, grid overlays, pixel or bitmap fonts |
| Organic/Natural | Earthy tones, flowing shapes, textured backgrounds, variable type |
| Industrial/Utilitarian | High contrast, monospace, exposed grid, data-dense layouts |
| Art Deco/Geometric | Bold geometric patterns, gold accents, symmetry, decorative borders |
| Soft/Pastel | Muted tones, gentle gradients, rounded corners, airy spacing |
| Maximalist Chaos | Layered elements, mixed media, overlapping type, sensory overload |

**Rule**: Every project gets a unique direction. Never converge on the same aesthetic twice. Vary themes, fonts, color palettes, and layout structures across generations.

### 3. Design Before You Code

Before implementation, define these in your head (or explicitly if the project is complex):
- **Type scale** (heading sizes, body size, line heights)
- **Color tokens** (background, surface, text, accent, muted, border)
- **Spacing scale** (consistent rhythm: 4px, 8px, 16px, 24px, 32px, 48px, 64px, 96px)
- **Layout strategy** (grid type, breakpoints, container widths)
- **Motion strategy** (what animates, what doesn't, easing curves, duration scale)

Then implement.

---

## Core Design Principles

These are non-negotiable. Every website you build must satisfy all six.

### Principle 1: Typography Is the Foundation

Text is the primary interface element on almost every website. Typography alone can make or break visual quality.

**Rules:**
- Never use generic defaults (Arial, Helvetica, Inter, Roboto, system-ui as display fonts)
- Pair a distinctive display/heading font with a refined body font
- Establish a clear type scale with consistent ratios (1.25, 1.333, or 1.5)
- Set body text between 16–20px with line-height between 1.4–1.7
- Use `font-feature-settings` for ligatures, tabular numbers, and kerning where appropriate
- Heading line-height should be tighter than body (1.1–1.3)
- Maximum comfortable reading width: 65–75 characters per line (`max-width: 65ch`)

**Font Sources:**
- Google Fonts: vast library, easy CDN loading
- Bunny Fonts: privacy-friendly Google Fonts alternative
- Variable fonts: single file, multiple weights/widths — use when available
- System font stacks: acceptable for body text if paired with a distinctive heading font

→ See `references/design-system.md` for font pairing recommendations and type scale examples.

### Principle 2: Color with Intention

Color is emotional. It sets mood before the user reads a single word.

**Rules:**
- Define all colors as CSS custom properties (variables) for consistency
- Use a dominant-accent model: one dominant background, one accent color, neutrals for everything else
- Ensure WCAG AA contrast ratios minimum (4.5:1 for body text, 3:1 for large text)
- Dark themes are not "invert white to black" — they need careful surface elevation and reduced contrast
- Use color to create hierarchy: primary actions get accent color, secondary actions get muted treatments
- Avoid pure black (#000) on pure white (#FFF) — use near-blacks and warm/cool whites
- Gradients should be subtle and purposeful, not decorative filler

→ See `references/design-system.md` for color palette construction methods and examples.

### Principle 3: Spatial Composition and Layout

Layout is how users navigate information. It should feel inevitable, not arbitrary.

**Rules:**
- Use CSS Grid for 2D layouts, Flexbox for 1D alignment — know which to use when
- Establish a spacing scale and use it religiously — no magic numbers
- Whitespace is a design element, not empty space. Use it generously for breathing room
- Break the grid intentionally — overlapping elements, bleeds, asymmetric compositions create visual interest
- Use visual hierarchy: size, weight, color, and position all signal importance
- Every element should be aligned to something — even "broken grid" layouts have an underlying logic
- Container queries are now widely supported — use them for truly component-responsive design

**Layout Models (choose per project):**
- **Centered single-column**: blog posts, articles, documentation
- **Asymmetric two-column**: sidebar + content, dashboard layouts
- **Multi-column editorial**: magazine-style layouts with text flowing across columns
- **Masonry/card grid**: portfolios, galleries, product listings
- **Full-bleed sections**: landing pages with alternating full-width blocks
- **Bento grid**: mixed-size cards in a structured grid (modern SaaS aesthetic)

→ See `references/layout-patterns.md` for layout code patterns and responsive strategies.

### Principle 4: Motion with Purpose

Animation should communicate, not decorate. Every motion should answer: "What information does this convey?"

**Rules:**
- Page load: use staggered reveals with `animation-delay` — elements enter in reading order
- Hover states: provide immediate feedback (scale, color shift, shadow elevation)
- Scroll animations: trigger reveals as content enters viewport using `IntersectionObserver`
- Transitions: keep durations between 150ms–400ms. Longer feels sluggish, shorter feels jarring
- Easing: use `cubic-bezier` curves, not `linear`. `ease-out` for entrances, `ease-in` for exits, `ease-in-out` for state changes
- Reduce motion: always respect `prefers-reduced-motion` media query
- Don't animate layout properties (width, height, top, left) — animate `transform` and `opacity` only for 60fps

**Motion Scale:**
```
--duration-instant: 100ms;
--duration-fast: 200ms;
--duration-normal: 300ms;
--duration-slow: 500ms;
--ease-out: cubic-bezier(0.16, 1, 0.3, 1);
--ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);
--ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
```

→ See `references/motion-and-interaction.md` for animation patterns and implementation examples.

### Principle 5: Performance Is a Design Decision

A beautiful website that loads in 6 seconds is not beautiful — it's abandoned.

**Rules:**
- Target Core Web Vitals: LCP < 2.5s, FID < 100ms, CLS < 0.1
- Optimize images: use WebP/AVIF, include `width` and `height` attributes, lazy-load below-fold images
- Minimize layout reflow: avoid reading then writing to the DOM in loops (DOM read/write interleaving)
- Use `content-visibility: auto` for long pages to skip rendering off-screen content
- Fonts: use `font-display: swap`, preload critical fonts, subset when possible
- CSS: keep critical CSS inline in `<head>`, defer non-critical stylesheets
- JavaScript: defer non-essential scripts, code-split by route

**The Text Measurement Problem:**
Traditional DOM-based text measurement (`getBoundingClientRect`, `offsetHeight`) triggers synchronous layout reflow — the single largest source of jank on the modern web. When you need to measure text height for virtualized lists, masonry layouts, or dynamic content sizing, this becomes a critical bottleneck.

→ See `references/advanced-text-layout.md` for next-generation solutions including the Pretext library.
→ See `references/performance.md` for optimization checklists and techniques.

### Principle 6: Craft the Details

The difference between good and great is in the micro-decisions. These are the details that signal professional-quality design.

**Checklist:**
- Consistent border-radius scale (match the spacing scale)
- Shadows that suggest real light direction (not generic `box-shadow`)
- Focus states that are visible AND beautiful (not just browser defaults)
- Smooth font rendering: `-webkit-font-smoothing: antialiased`
- Selection color that matches the brand (`::selection`)
- Scrollbar styling on supported browsers
- Favicon and meta tags (og:image, description, theme-color)
- Responsive images with `srcset` and `sizes`
- Print stylesheet if the content is likely to be printed
- Proper HTML semantics (`<header>`, `<main>`, `<article>`, `<section>`, `<nav>`, `<footer>`)
- Accessible: alt text, ARIA labels where needed, keyboard navigation, skip-to-content link

---

## Advanced Text Layout and Precision Engineering

This section covers techniques that go beyond standard CSS capabilities. These are particularly valuable for:
- Chat/messaging interfaces with tight bubble sizing
- Virtualized lists with variable-height items
- Magazine/editorial multi-column layouts
- Masonry grids where card heights depend on text content
- Any UI where you need text dimensions BEFORE rendering to the DOM

### The Problem with CSS Text Layout

CSS was designed for static documents. Its text rendering pipeline:
1. Browser loads font → shapes glyphs → measures their combined width
2. Determines where lines break → positions each line vertically
3. Every step requires the rendering engine's internal layout tree
4. Measuring a single text block forces the browser to recalculate the position of every element on the page (layout reflow)

This makes it impossible to efficiently:
- Know the height of 10,000 chat messages without rendering all of them
- Size a container to the exact tightest width that preserves line count
- Flow text across multiple columns with dynamic, responsive rebalancing
- Virtualize variable-height text content at 120fps

### The Pretext Solution

Pretext (`@chenglou/pretext`) is a pure TypeScript library that implements text measurement in userland, bypassing the DOM entirely.

**How it works:**
- Uses Canvas `measureText` for text shaping (reading the browser's font engine)
- Implements its own line-breaking algorithm (including bidi, CJK, emoji, hyphenation)
- Returns exact dimensions without triggering layout reflow
- Supports DOM, Canvas, and SVG rendering targets
- Few KBs in size, handles all languages including mixed-direction text

**Install:** `npm install @chenglou/pretext` or `bun install @chenglou/pretext`

**Core API:**
```typescript
import { prepare, layout } from '@chenglou/pretext'

// Prepare text for measurement (parses, segments, shapes)
const prepared = prepare('Your text content here', '16px Inter')

// Get dimensions at a specific container width
const result = layout(prepared, 400, 24) // maxWidth, lineHeight
// result = { lineCount: 3, height: 72 }
```

**When to use Pretext:**
- Virtualized lists with text content (know heights without rendering)
- Chat bubbles that need shrinkwrap sizing (tightest possible width)
- Masonry layouts with text-driven card heights
- Accordion/collapsible sections with animated height transitions
- Any scenario where you measure text height in a loop or on resize

**When standard CSS is fine:**
- Static content that renders once and doesn't need pre-measurement
- Simple single-column text layouts
- Content where approximate sizing is acceptable

→ See `references/advanced-text-layout.md` for full API reference, demos, and integration patterns.

---

## Implementation Workflow

When building, follow this order:

### Step 1: Structure (HTML)
- Write semantic HTML first — no styling
- Get the document outline right: heading hierarchy, landmark regions, content grouping
- This is your accessibility foundation

### Step 2: Design Tokens (CSS Custom Properties)
- Define your full token set: colors, spacing, type scale, radii, shadows, durations
- Set up responsive breakpoints
- This is your design system

### Step 3: Layout (CSS Grid/Flexbox)
- Build the page structure: grid areas, flex containers, responsive behavior
- Mobile-first: start with single column, add complexity at wider breakpoints
- This is your spatial composition

### Step 4: Typography and Color
- Apply your type scale and color tokens
- Set line heights, letter spacing, font weights
- This is where the design direction becomes visible

### Step 5: Components and Details
- Build individual UI components (cards, buttons, navigation, forms)
- Add borders, shadows, backgrounds, textures
- This is where craft quality shows

### Step 6: Motion and Interaction
- Add entrance animations, hover states, scroll triggers
- Implement loading states and transitions
- This is where the site comes alive

### Step 7: Performance and Polish
- Optimize assets, audit performance
- Test responsiveness across breakpoints
- Verify accessibility (keyboard nav, screen reader, contrast)
- Add meta tags, favicon, open graph

---

## Framework-Specific Notes

This skill is framework-agnostic. Apply the principles regardless of tech stack:

### Vanilla HTML/CSS/JS
- Use CSS custom properties for all tokens
- Use `<template>` and `cloneNode` for repeated elements
- Use `IntersectionObserver` for scroll-triggered animations
- Use CSS `@layer` for cascade management

### React / Next.js
- Use CSS Modules or Tailwind for scoped styling
- Use `framer-motion` or `motion` for animations
- Use `next/font` for optimized font loading
- Use `next/image` for automatic image optimization
- Pretext integrates naturally via hooks: prepare in `useMemo`, layout in render

### Vue / Nuxt
- Use scoped `<style>` blocks with CSS custom properties
- Use Vue's `<Transition>` and `<TransitionGroup>` for animations
- Use `@nuxt/image` for image optimization
- Use `@nuxt/fonts` for font optimization

### Svelte / SvelteKit
- Use Svelte's built-in transitions and animations
- Use CSS custom properties at `:root` level
- Enhanced image handling via `@sveltejs/enhanced-img`

### Astro
- Component islands for interactive elements
- Zero JS by default — great for content sites
- Use `astro:assets` for image optimization

---

## Quality Gate

Before delivering any website, verify against this checklist:

**Visual Quality:**
- [ ] Typography is distinctive and well-paired (not generic defaults)
- [ ] Color palette is cohesive with clear hierarchy
- [ ] Spacing is consistent (uses the defined scale, no magic numbers)
- [ ] Layout has visual interest (not a boring single-column stack)
- [ ] At least one "wow" detail that makes it memorable

**Technical Quality:**
- [ ] Semantic HTML with proper heading hierarchy
- [ ] Responsive across mobile, tablet, and desktop
- [ ] Animations respect `prefers-reduced-motion`
- [ ] Images have alt text, width/height attributes
- [ ] No layout shift on load (CLS < 0.1)
- [ ] Fonts load without FOUT/FOIT flash

**Craft Quality:**
- [ ] Focus states are visible and styled
- [ ] Hover states provide feedback
- [ ] Scrollbar styled or hidden if appropriate
- [ ] Selection color matches brand
- [ ] Favicon and meta tags present
- [ ] No orphaned headings or widowed lines in key sections

---

## Reference Files

Read these when you need deeper guidance on a specific area:

| File | When to Read |
|------|-------------|
| `references/design-system.md` | Typography pairing, color palettes, spacing scales, token architecture |
| `references/layout-patterns.md` | Grid systems, responsive patterns, component layouts, code templates |
| `references/motion-and-interaction.md` | Animation patterns, scroll effects, transition systems, hover states |
| `references/advanced-text-layout.md` | Pretext library integration, text measurement, virtualization, precision layouts |
| `references/performance.md` | Core Web Vitals, optimization techniques, loading strategies, audit checklists |
| `references/code-snippets.md` | Ready-to-use component patterns, utility classes, common UI elements |
