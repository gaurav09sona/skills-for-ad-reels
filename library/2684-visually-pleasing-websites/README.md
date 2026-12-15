# Visually Pleasing Websites — AI Agent Skill

A comprehensive skill that teaches AI agents to build visually stunning, production-grade websites with exceptional design quality and advanced layout engineering.

## What Is This?

This is an **AI agent skill** — a structured knowledge package that any AI model (Claude, GPT, Gemini, etc.) can read and immediately apply. Point your AI coding agent at this repo, and it gains deep expertise in:

- **Design Systems** — Typography, color theory, spacing scales, design tokens
- **Layout Engineering** — CSS Grid, Flexbox, responsive patterns, bento grids, editorial layouts
- **Motion Design** — Page load animations, scroll-triggered reveals, hover states, transitions
- **Advanced Text Layout** — Precision text measurement with [Pretext](https://github.com/chenglou/pretext) for layouts CSS can't achieve (virtualized lists, shrinkwrap chat bubbles, masonry grids)
- **Performance** — Core Web Vitals optimization, font loading, image optimization, layout thrashing prevention
- **Production Craft** — Accessibility, semantic HTML, focus states, meta tags, print stylesheets

## Quick Start

### Option 1: Point Your AI Agent at the Raw SKILL.md

Give your AI agent this URL as context:

```
https://raw.githubusercontent.com/oladokunpelumi/Design_Skill/main/SKILL.md
```

### Option 2: Clone and Reference Locally

```bash
git clone https://github.com/oladokunpelumi/Design_Skill.git
```

Then point your AI tool at the local `SKILL.md` file.

### Option 3: Use as a Claude Skill

If you're using [Claude Projects](https://claude.ai) or Claude Code, add the `SKILL.md` and `references/` folder to your project knowledge. The skill follows Claude's native skill format with YAML frontmatter.

## Repo Structure

```
Design_Skill/
├── SKILL.md                              # Core skill file — decision framework + principles
└── references/
    ├── design-system.md                  # Typography, color palettes, spacing, tokens
    ├── layout-patterns.md                # Grid systems, responsive strategies, components
    ├── motion-and-interaction.md         # Animations, scroll effects, hover patterns
    ├── advanced-text-layout.md           # Pretext integration, text measurement, virtualization
    ├── performance.md                    # Core Web Vitals, optimization, audit checklists
    └── code-snippets.md                  # Ready-to-use components, utilities, templates
```

### How It Works

The skill uses **progressive disclosure**:

1. **SKILL.md** is the main entry point — covers the full design thinking framework, six core principles, implementation workflow, and quality gate
2. **Reference files** go deep on specific areas — the agent reads only what it needs for the current task

This keeps context efficient while maintaining comprehensive depth.

## What Makes This Different

| Feature | Generic AI Output | With This Skill |
|---------|-------------------|-----------------|
| Typography | Inter, Roboto, system fonts | Curated pairings — Fraunces + Commissioner, Bricolage Grotesque + Plus Jakarta Sans |
| Color | Purple gradient on white | Intentional palettes — HSL/OKLCH systems, semantic tokens, proper dark mode |
| Layout | Single-column stack | Bento grids, editorial multi-column, asymmetric compositions, overlap layouts |
| Animation | None or generic fade | Staggered reveals, scroll-driven animations, magnetic cursor, View Transitions API |
| Text Layout | CSS-only (limited) | Pretext integration for shrinkwrap bubbles, virtualized lists, precision masonry |
| Performance | Afterthought | Built-in — CWV targets, font optimization, no layout thrashing |

## Inspired By

This skill was informed by [Cheng Lou's Pretext announcement](https://github.com/chenglou/pretext) — a pure TypeScript library for DOM-free text measurement that unlocks layouts CSS alone cannot achieve. The advanced text layout section integrates Pretext's capabilities directly into the skill's design workflow.

## Framework Support

The skill is **framework-agnostic**. It covers:

- Vanilla HTML / CSS / JS
- React / Next.js
- Vue / Nuxt
- Svelte / SvelteKit
- Astro

All principles and patterns adapt to any stack.

## Usage Examples

**Simple prompt:**
> "Build me a landing page for a SaaS product"

**The agent will:** choose a distinctive aesthetic direction, select non-generic font pairings, build a proper design token system, implement responsive layout with visual hierarchy, add page-load animations with staggered reveals, optimize for Core Web Vitals, and verify against the quality gate checklist.

**Advanced prompt:**
> "Build a chat interface with perfectly sized message bubbles that handles thousands of messages smoothly"

**The agent will:** reference the advanced-text-layout section, integrate Pretext for shrinkwrap bubble sizing and virtualization, implement binary-search width optimization for zero wasted pixels, and handle resize at 120fps without layout reflow.

## Contributing

This is an evolving skill. To improve it:

1. Fork the repo
2. Edit the relevant `.md` file
3. Submit a pull request with a clear description of what you improved and why

Focus areas for contribution:
- Additional font pairing recommendations
- Framework-specific implementation patterns
- New layout techniques
- Accessibility improvements
- Performance optimization techniques

## License

MIT — use freely, modify freely, share freely.
