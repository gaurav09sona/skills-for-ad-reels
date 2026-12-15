# AGENTS.md — deploy-diagrams (harness-agnostic loader)

This file lets any LLM/agent harness use the skill without Claude-specific skill
frontmatter. Include it (or `SKILL.md`) in your system prompt / rules. The model
then follows the workflow below and opens the `references/*` files as needed.

## When to use

Use this whenever the task is to create, reproduce, edit, or embed a "Deploy-style"
animated system diagram: a signal-bus / agent-loop / decision / risk / performance
visual, an "agentic AI" schematic, a hero product animation, or a looping GIF of
one — especially when the target is a Webflow HTML Code Embed or a self-contained
animated HTML block. Also triggers on vaguer asks like "make that animated
diagram", "another one of those flow animations", "recreate the signal bus", or
"turn this into a gif".

## What you produce

A single self-contained block: one `<div>` wrapper with an inline `<style>`, SVG
mount points, and an inline `<script>` that builds and animates the scene. No
build step, no external assets. It works dropped into a Webflow embed, opened as
a standalone `.html`, or recorded to GIF/MP4.

## Workflow (in order)

1. **Name the one idea** the diagram must show literally; pick the layout that
   makes it obvious at a glance. Decoration last.
2. **Author from `assets/viewport-template.html`.** Rename the `vpx` namespace to
   a token unique to this diagram so it can't collide with page CSS.
3. **Stay quote-safe** if it targets a Webflow embed: single quotes only, zero
   double-quotes, zero backslashes. See `references/webflow-embed.md`.
4. **Verify locally** with `scripts/screenshot.js` at multiple timestamps; look at
   the images and fix spacing/overlap/timing/contrast before shipping.
5. **Minify** with `scripts/minify_embed.js` (asserts quote-safety).
6. **Push** to the target embed and **publish to staging only** (Webflow steps in
   `references/webflow-embed.md`). Never publish production without explicit OK.
7. **Export a GIF** with `scripts/record_gif.js` when asked.

## The rules that make it look right (read the reference before coloring anything)

- One indigo accent (`#474DEF` brand; diagram accent `#5B61E0`), everything else
  grey. No second hue.
- No gradient backgrounds on fills/buttons/sections. Flat solids.
- No green/red for long/short — accent (active) vs grey (inactive) + label.
- Fonts: `Geistmono` (labels/UI/numbers), `Seasonserif` (big numerals/verdicts),
  `Inter` (body).
- Light viewport surface: white card, `1px #E8E8F1` border, `24px` radius, soft
  shadow (not glow).
- Motion smooth/slow: draws ~1.2–1.6s, cycles ~2s, easing `cubic-bezier(.3,.7,.2,1)`.

Full detail: `references/design-system.md`, `references/animation-cookbook.md`,
`references/webflow-embed.md`.

## Tooling the scripts need

Node 18+, Playwright (Chromium) for local verify, ffmpeg for GIF export. The
Webflow-push steps are optional and only relevant for Webflow targets.
