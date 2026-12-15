# Contributing to GSAP Skill for Claude

Thank you for helping keep this skill accurate and up to date! Here's everything you need to know.

---

## What to Contribute

### High-value contributions

- **API changes** — GSAP releases updates; if a new property/method is added or changed, update the relevant section
- **New plugin coverage** — if GSAP adds a new plugin, add it to the Plugin Selector table and create a section in `references/plugins-deep.md`
- **Bug fixes** — wrong syntax, incorrect property name, broken doc link
- **Missing patterns** — common animation patterns not yet documented
- **Framework patterns** — Nuxt, Vue, Angular, Svelte, Astro patterns
- **Better examples** — cleaner, more realistic code examples

### Things to avoid
- Vague or untestable changes ("make it better")
- Changes not backed by official GSAP documentation
- Duplicate content that's already covered elsewhere in the skill

---

## How to Contribute

### 1. Check existing issues first

Before starting, [search existing issues](../../issues) to make sure someone isn't already working on it.

### 2. Fork and clone

```bash
git clone https://github.com/YOUR_USERNAME/gsap-skill.git
cd gsap-skill
git checkout -b feature/your-feature-name
```

### 3. Make your changes

The skill has two main files:

- **`gsap-skill/SKILL.md`** — Main skill file. Claude reads this for every GSAP task.
  - Organized by category (Core, ScrollTrigger, SplitText, etc.)
  - Should stay under ~1,200 lines for performance
  - Always include the official doc link for any new section

- **`gsap-skill/references/plugins-deep.md`** — Deep plugin reference. Claude fetches this when it needs detailed API info.
  - More exhaustive — all config options, all static methods
  - No line limit

### 4. Follow the style guide

**Doc links are mandatory** — every section must have its official GSAP doc link at the top:
```md
## ScrollTrigger
Docs: https://gsap.com/docs/v3/Plugins/ScrollTrigger/
```

**Code examples must be correct** — test against https://gsap.com/docs/v3/ before submitting.

**Comments in code blocks** — use inline comments to explain what each property does:
```js
gsap.to(".box", {
  scrub: 1,       // seconds the animation takes to "catch up" to the scrollbar
  pin: true,      // lock element in place while ScrollTrigger is active
  markers: true,  // DEV ONLY — shows visual start/end markers
});
```

**Warnings for gotchas** — use the `⚠️` emoji and bold text for important warnings:
```md
**⚠️ CRITICAL**: Always `gsap.registerPlugin()` before using any plugin.
```

### 5. Test your changes

Before submitting, verify your changes work by asking Claude:

1. Open Claude.ai with the skill installed (or reference your SKILL.md in the system prompt)
2. Ask GSAP questions related to what you changed
3. Verify Claude produces correct, up-to-date code
4. Check that doc links in your changes actually go to the right pages

### 6. Update CHANGELOG.md

Add your changes under a new version or "Unreleased" section:

```md
## [Unreleased]

### Added
- Coverage for the new `someProperty` option in ScrollTrigger (v3.15+)

### Fixed  
- Corrected `SplitText.create()` syntax for the `deepSlice` option

### Changed
- Updated ExpoScaleEase example to use non-zero start value
```

### 7. Open a Pull Request

- **Title**: Short, descriptive (`feat: add ScrollSmoother effectsPrefix option`)
- **Body**: What changed, why, which doc/version backs it up
- **Link**: Include the official GSAP doc URL that validates your change

---

## Reporting Issues

Found a bug? Missing something? [Open an issue](../../issues/new) with:

1. **What's wrong** — e.g., "The `mask` option for SplitText is listed as v3.12+ but it was added in v3.13"
2. **Evidence** — link to the official GSAP docs page
3. **Suggested fix** — what the correct text/code should be (optional but appreciated)

---

## Keeping the Skill Up-to-Date

GSAP releases updates regularly. To check for changes:

1. Watch the [GSAP changelog](https://gsap.com/blog/) and GitHub releases
2. Compare against our [Plugin Selector table](gsap-skill/SKILL.md#-plugin-selector--read-this-first)
3. Check the GSAP [cheatsheet](https://gsap.com/cheatsheet) for new additions

When GSAP releases a new version:
1. Update the version number in `SKILL.md` frontmatter and first paragraph
2. Add new features/plugins/options
3. Mark deprecated items with `⚠️ DEPRECATED` and provide the recommended alternative
4. Update `CHANGELOG.md`

---

## Code of Conduct

- Be respectful and constructive
- Back changes with documentation links
- Focus on accuracy over completeness (correct is better than comprehensive)
- Help each other understand GSAP — this skill serves developers of all levels

---

## Questions?

Open a [GitHub Discussion](../../discussions) or [file an issue](../../issues) and tag it `question`.
