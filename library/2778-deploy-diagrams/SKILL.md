---
name: deploy-diagrams
description: >-
  Build Deploy-style animated "system diagrams" — light, mono-labelled viewport
  cards with SVG flows that draw on, pulses that travel along paths, a glowing
  agent core, count-up stats, and state-cycling selections (e.g. an agent
  picking LONG / SHORT / CLOSE). Use this skill WHENEVER the user wants to
  create, reproduce, edit, or embed one of these animated diagrams: a signal-bus,
  agent-loop, decision, risk, or performance visual, an "agentic AI" schematic, a
  hero product animation, or a looping GIF of one — especially when the target is
  a Webflow HTML Code Embed or a self-contained animated HTML block. Trigger it
  even if the user only says "make that animated diagram", "another one of those
  flow animations", "recreate the signal bus", or "turn this into a gif". It
  carries the exact design tokens, SVG/CSS animation recipes, quote-safe embed
  authoring rules, local Playwright verification, the Webflow push flow, and GIF
  export needed to reproduce the same quality every time.
---

# Deploy Animated Diagrams

This skill reproduces a specific, recognizable class of animated diagram: a
**light "viewport" card** with a monospace status header, an SVG scene built and
animated in JavaScript (paths that draw themselves, pulses that flow along the
paths, a pulsing "agent core", count-up numbers, and elements that light up as
the system "decides"), and a mono caption footer. They read as *a live agentic
system thinking*, not a static illustration.

The look is deliberately restrained: flat surfaces, one indigo accent, greys for
everything else, motion that is smooth and purposeful rather than flashy. Getting
that restraint right is most of the quality. Read `references/design-system.md`
before choosing a single color or font — matching the palette and the "no
gradient / no green-red / subtle-not-glowy" rules is what makes a new diagram
look like it belongs with the others.

## What you produce

A **single self-contained block**: one `<div>` wrapper containing an inline
`<style>`, the SVG mount points, and an inline `<script>` that builds and
animates everything. No external JS/CSS, no build step. The same block works
three ways:

- dropped into a Webflow **HTML Code Embed** (the primary target),
- opened as a standalone `.html` file, and
- recorded into a **GIF/MP4** for decks and social.

## The workflow (follow in order)

1. **Understand the idea before drawing it.** Every good diagram in this family
   *shows one concept literally*: a signal bus = many inputs converging to one
   core to one decision; an agent loop = four phases on a rail that repeats;
   risk = a price line pulling a trailing stop up but never down. Name the single
   idea first, then pick the layout that makes it obvious at a glance. Don't
   start with decoration.

2. **Author the block** from the template. Copy `assets/viewport-template.html`
   to your working dir and rename the namespace (see rule below). Build the
   scene with the JS `el()` helper and animate it with the recipes in
   `references/animation-cookbook.md`. Keep every class/id prefixed with a short
   token unique to this diagram (`sigx-`, `lpx-`, `pf-`, …). This is not
   cosmetic: the block will live next to unknown page CSS, and namespacing is
   what guarantees it can't collide or be collided with.

3. **Author quote-safe from the first keystroke** if this will become a Webflow
   embed. Single quotes only, zero double-quotes, zero backslashes anywhere in
   the file. This lets the whole thing drop into a JSON tool-call value with no
   escaping. The rules and the reasons are in `references/webflow-embed.md` —
   read it *before* writing, because retrofitting quote-safety later is painful.

4. **Verify locally with Playwright.** The sandbox cannot reach `webflow.io`, so
   you cannot screenshot the live site — you verify the *identical* block
   locally instead. Run `scripts/screenshot.js` to render the block and capture
   it at several timestamps (animations look different at t=1s vs t=3s; you want
   to confirm draw-on, pulses, and any state-cycling all land). Actually look at
   the images and fix spacing, overlaps, timing, and contrast before pushing.

5. **Minify** with `scripts/minify_embed.js`. It trims and joins lines to one
   line and asserts there are no double-quotes or backslashes. If the assert
   fails, the source violated quote-safety — fix the source, don't hand-patch
   the minified output.

6. **Push to Webflow** (only if the user wants it live): find the target
   `HtmlEmbed` element, set its `code` setting to the minified string, then
   **publish to the staging subdomain only**. Full steps, including how to
   disambiguate which embed is which, are in `references/webflow-embed.md`.
   Never publish to production custom domains unless the user explicitly says so.

7. **Export a GIF** if asked, with `scripts/record_gif.js` (Playwright frames →
   `ffmpeg`, both preinstalled).

## Design system — the short version

Full tokens, fonts, and the viewport shell CSS are in
`references/design-system.md`. The essentials you must not get wrong:

- **One accent, indigo.** The brand primary is `#474DEF`. The diagram family
  also uses a cohesive indigo set (`#5B61E0`, `#4B4FB0`, `#8487D6`, `#A6ABFF`,
  `#33367A`). Everything non-accent is grey. Do **not** invent a second hue.
- **No gradients on fills/buttons/section backgrounds.** Flat solids. (Subtle
  chart area-shading inside an SVG is the only allowed exception, and even that
  is optional.) A gradient background is the single fastest way to make one of
  these look off-brand — the whole family was deliberately de-gradiented.
- **No green/red for long/short.** Direction is shown with the accent (active)
  vs grey (inactive) plus the label, never traffic-light colors.
- **Fonts:** `Geistmono` for labels/UI/numbers-in-tables, `Seasonserif` for big
  serif numerals and verdict words, `Inter` for body. Reference them by these
  family names; the Webflow site already has them.
- **Light "viewport" surface:** white card, `1px #E8E8F1` border, `24px` radius,
  soft *shadow* (not glow): `0 40px 90px -64px rgba(70,70,130,.4)`.
- Motion is **smooth and slow**: draws ~1.2–1.6s, cycles ~2s, easing
  `cubic-bezier(.3,.7,.2,1)`. Honor `prefers-reduced-motion`.

## Animation toolbox — the short version

Copy-paste recipes with full code are in `references/animation-cookbook.md`.
The core techniques, each of which appears in the reference:

- **Build-in-JS** with an `el(tag, attrs)` SVG helper, gated by an
  **IntersectionObserver** so it only animates when scrolled into view.
- **Draw-on** paths via `stroke-dasharray = length; strokeDashoffset: len → 0`.
- **Flowing pulses** with `animateMotion` + `mpath` along a path id, staggered
  `begin` times, softened by a `feGaussianBlur` glow filter.
- **CSS keyframes** for the pulsing dot/ring, dashed-line march, needle spring,
  clock-hand sweep, and arc fill.
- **State cycling / active selection**: a `setInterval` advances an index and
  toggles attributes; CSS transitions on the attributes make the change fade
  smoothly instead of snapping.
- **Count-up numbers** with `requestAnimationFrame` + easeOutCubic.

## Naming & gotchas

- Prefix everything with a 3–4 char namespace token unique to the diagram. Two
  embeds on one page with the same class names *will* fight.
- `animateMotion`'s `mpath` needs both `setAttributeNS(xlink,'href',...)` and
  `setAttribute('href',...)` to work across browsers.
- Set the SVG `viewBox` once and lay everything out in its coordinate space;
  don't mix pixel and viewBox units.
- If you change copy that contains a middle dot or ellipsis, keep using HTML
  entities (`&middot;`, `&#8230;`) in markup and `\uXXXX` in JS strings so the
  file stays quote-safe and ASCII.
- Verify at **multiple** timestamps. A single screenshot can miss a broken pulse
  or a selection state that only appears mid-cycle.

Read the three reference files as needed; they contain the real detail. This
page is the map.
