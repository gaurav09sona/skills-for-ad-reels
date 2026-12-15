# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-08-23

### Breaking Changes
- `suggest_design_system` now returns `{ candidates, customColorsApplied }` instead of a single design system object
- `inject_animations` now accepts an `AnimationConfig` parameter for animation type, duration, ease, and other options
- Data files moved from `src/knowledge/` to `data/` directory
- Build script changed to copy from `data/` instead of `src/knowledge/`

### Added
- **Real BM25 search engine** (`src/search/engine.ts`) with IDF weighting, synonym expansion (70+ pairs), prefix matching, and category boosting
- `search_palettes` MCP tool using the real BM25 engine
- **Parametric SVG icon generation** (`src/tools/generateIcon.ts`) with 114 shape-composed icons and 4 animation types (spin, bounce, draw, pulse)
- **WCAG contrast metadata** — every palette includes `wcagAA` and `wcagAAA` booleans (172 palettes, 168 pass AA)
- **GSAP + ScrollTrigger integration** in `inject_animations`: scroll-reveal, stagger, pin-scrub, hover-lift, and combination modes
- **Custom color override** in `suggest_design_system` — `customColors` parameter that is honored instead of suggested palettes
- **Multiple design system candidates** — `suggest_design_system` returns 3 candidates instead of 1
- **In-memory data cache** — avoids re-reading disk on every MCP tool call
- **Agent Skill scaffolding**: `SKILL.md` with YAML frontmatter, elicitation protocol, activation rules, query contract, anti-patterns, and example workflow
- `references/quick-reference.md` — 114-line design rules card (contrast, type, spacing, animation, icons, layout, accessibility, states)
- `references/pro-rules.md` — 348-line production rules (performance budgets, CSS architecture, dark mode, GSAP best practices)
- `.claude-plugin/` — Claude Code plugin marketplace installation
- `skill.json` — Skill manifest with triggers, version, MCP server config
- Brutalist and Minimal Animated CSS templates for `transform_component`
- `.github/workflows/ci.yml` — CI pipeline running build + tests on Node 18/20/22
- **103 vitest tests** across 9 test files with real assertions
- `CONTRIBUTING.md` — Contribution guidelines
- `CODE_OF_CONDUCT.md` — Community standards
- CLI search tool (`npm run search`)

### Changed
- Version bumped to 1.0.0 (breaking changes from 0.1.0)
- Removed unused `postcss` dependency
- Fixed cheerio `xmlMode: true` to default HTML parser for correct parsing
- All code comments in English throughout `src/`

### Fixed
- Resolved git merge conflict in `README.md`
- Resolved git merge conflict in `.gitignore`
- Fixed placeholder clone URL in README

## [0.1.0] - 2026-01-01

### Added
- Initial release
- `suggest_design_system` tool
- `transform_component` tool (glassmorphism, neumorphism)
- `generate_logo` tool (minimal, geometric, abstract)
- `inject_animations` tool (scroll-reveal, hover-lift)
- Knowledge base with 10 font pairs, 10 palettes, 6 icon mappings
