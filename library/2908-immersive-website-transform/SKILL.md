---
name: immersive-website-transform
description: Turn an existing website into a premium, cinematic, scroll-driven immersive experience (GSAP ScrollTrigger, pinned scenes, parallax, scroll-scrubbed animation) while preserving the site's real brand, content, and SEO. Use this skill whenever the user wants to redesign, "make cinematic," "make scroll-driven," "make it feel like an interactive film," or transform a website (given as a URL, pasted HTML, or description) into an immersive/animated experience — even if they don't use the word "immersive" explicitly, e.g. "make my site feel alive when you scroll," "add parallax and scroll animations," or "rebuild this site like [an award-winning cinematic site]." Also use when the user asks to draft, hand off, or paste a "master prompt" for an AI coding agent (Cursor, Claude Code, Lovable, Bolt, v0, Replit) to do this transformation.
---

# Immersive Website Transformation

Converts a conventional website into a scroll-driven cinematic experience:
scroll acts as a timeline, the viewport as a camera, and each section becomes
a scene with scrubbed transitions (GSAP ScrollTrigger, pinned scenes,
parallax depth, object-based transitions) — without inventing fake content,
breaking SEO, or ignoring accessibility/performance.

There are two ways this skill gets used:

1. **Produce the master prompt** — the user wants a copy of the reusable
   prompt (e.g. to paste into Cursor, Lovable, Bolt, v0, Replit) for a
   target URL. Read `references/master-prompt.md`, fill in the
   `INPUT WEBSITE` section with their URL, and hand it back — as a `.md`
   file if they want it downloadable, inline if they just want to copy it.
2. **Do the transformation directly** — the user wants Claude itself (via
   its own coding tools) to rebuild a site this way. In that case, follow
   the workflow below, using `references/master-prompt.md` as the
   authoritative spec for every phase, technique, and constraint.

## Workflow when building the transformation directly

### 1. Analyze before touching anything
Fetch/inspect the existing site (or the content the user pasted). Catalog:
brand identity, business type, pages, nav, content, images/video,
products/services, CTAs, forms, contact info, colors, typography, SEO
metadata, and existing functionality. Never delete real content because
the design is changing — only drop what's clearly outdated, duplicated,
or broken. If an asset is missing, mark it with a placeholder
(`[IMAGE REQUIRED]`, `[PRICE REQUIRED]`, etc.) rather than inventing it.

### 2. Find the business's story, not a generic template
Don't force every site into the same section structure. Pick (or adapt) a
narrative arc appropriate to the business — see `references/master-prompt.md`
Phase 2 for example arcs (restaurant, hotel, real estate, portfolio,
product, education, travel). State the chosen arc before building.

### 3. Build a scene map
List the scenes (opening/hero → ... → final CTA), each with a clear
purpose. The number of scenes should fit the content — don't pad to a
fixed count.

### 4. Implement scroll-as-timeline, not fade-in sections
Reject the "section → fade in → section → fade in" pattern. Each scene
should transform continuously as the user scrolls (GSAP ScrollTrigger with
`scrub`), reverse naturally on scroll-up, and use pinned sections only for
genuinely cinematic moments (not everywhere). Prefer object-based
transitions (e.g. a product zooms and becomes the doorway into the next
scene) over arbitrary cuts. Treat headline typography as a motion element;
keep body text calm.

### 5. Respect the non-negotiable constraints
These apply regardless of how flashy the rest gets:
- **Accessibility**: honor `prefers-reduced-motion` with a simple-fade
  fallback; keep semantic HTML, keyboard nav, focus states, alt text, ARIA.
- **Performance**: animate `transform`/`opacity`, not layout properties;
  lazy-load, compress/responsive images (WebP/AVIF), target Lighhouse
  90+/90+/95+ (perf/a11y/SEO).
- **Mobile**: a dedicated (simplified) mobile strategy — not a scaled-down
  desktop build. Drop heavy WebGL/particles/mouse-parallax on mobile;
  ≥44px touch targets.
- **SEO**: preserve title, meta description, canonical URL, OG tags,
  headings, and structured data; don't fabricate schema or reviews/ratings.
- **Content honesty**: never invent prices, addresses, testimonials,
  awards, or business claims that weren't in the source.
- **Fallback**: the site must render meaningful content if GSAP/WebGL/video
  fail or JS is disabled — never a blank screen.

### 6. Before calling it done
Mentally (or actually) run the quality checklist in
`references/master-prompt.md`'s "FINAL QUALITY TEST" — slow/fast/reverse
scroll, resize, mobile/tablet, reduced motion, keyboard nav, slow network,
major browsers. No animation should jump, flicker, trap the user, or cause
horizontal overflow.

### 7. Output shape
When producing an implementation, first give: existing-site analysis,
brand/content analysis, storytelling concept, scene-by-scene scroll map,
animation strategy, required assets, technical architecture, and mobile
strategy — then build the actual working site (don't stop at a design
description).

## Reference

`references/master-prompt.md` — the full, verbatim master prompt (all 30
phases) suitable for pasting into any AI coding agent as-is, with a
`[PASTE WEBSITE URL HERE]` placeholder to fill in. Read this file whenever
you need exact wording, the full phase list, or want to reproduce the
prompt for the user rather than execute it yourself.
