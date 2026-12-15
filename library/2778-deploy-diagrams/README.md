# deploy-diagrams

A portable **agent skill** for producing "Deploy-style" animated system diagrams:
light, monospace-labelled viewport cards with SVG flows that draw themselves,
pulses that travel along paths, a glowing "agent core", count-up stats, and
state-cycling selections (e.g. an agent picking **LONG / SHORT / CLOSE**). Built
as self-contained animated HTML — drop into a Webflow HTML Code Embed, open as a
standalone file, or record as a looping GIF/MP4.

## What it generates

Three examples exported straight from the skill — self-contained animated HTML,
captured here as looping GIFs. They draw themselves on, pulse along the paths, and
loop.

**Signal bus** — 18 inputs across 6 groups converge on a glowing agent core that
weighs them into a single decision (LONG / SHORT / CLOSE).

![Signal bus animated diagram](docs/signal-bus.gif)

**Agent loop** — a four-phase loop (Review → Decide → Protect → Wait) that draws on
and repeats every cycle.

![Agent loop animated diagram](docs/agent-loop.gif)

**Reasoning console** — a dark terminal variant that streams the agent's log line
by line.

![Agent reasoning console animation](docs/agent-console.gif)

> The skill is written as plain Markdown + Node scripts, so it works in any
> LLM/agent harness — not just Claude. See **[Using this in any harness](#using-this-in-any-harness)**.

## What's in here

```
deploy-diagrams/
├── SKILL.md                      # entry point: workflow + when-to-use + the map
├── AGENTS.md                     # harness-agnostic loader (mirrors SKILL.md guidance)
├── references/
│   ├── design-system.md          # color tokens, fonts, viewport shell, motion timing, a11y
│   ├── animation-cookbook.md     # 12 copy-paste SVG/CSS/JS animation recipes
│   └── webflow-embed.md          # quote-safe authoring, minify, find/push embed, publish
├── scripts/
│   ├── minify_embed.js           # flatten source → one line, assert quote-safety
│   ├── screenshot.js             # render locally + capture multiple animation timestamps
│   └── record_gif.js             # frames → GIF/MP4 via ffmpeg
├── assets/
│   └── viewport-template.html    # working, namespaced, quote-safe starter diagram
├── package.json                  # npm scripts + node engine
└── LICENSE
```

## Quick start

```bash
# 1. install the only runtime deps (for local verify + gif export)
npm install            # installs playwright; ffmpeg must be on PATH for gifs
npx playwright install chromium

# 2. render + screenshot the template at several animation timestamps
npm run shot -- assets/viewport-template.html /tmp/vpx 1600,3600

# 3. flatten to a single quote-safe line for a Webflow embed
npm run minify -- assets/viewport-template.html /tmp/vpx.min.txt

# 4. (optional) export a looping gif + mp4
npm run gif -- assets/viewport-template.html /tmp/vpx 6 25
```

The template renders identically to the production "signal bus" diagram, so you
always start from a known-good baseline rather than a blank page.

## The method (why the output looks consistent)

1. **Name the single idea** the diagram must show literally (inputs → one core →
   one decision; a 4-phase loop that repeats; a price line dragging a trailing
   stop up but never down). Layout serves that idea; decoration comes last.
2. **Author from the template**, renaming the namespace token so it can't collide
   with page CSS.
3. **Stay quote-safe** (single quotes, no double-quotes, no backslashes) if it's
   destined for a Webflow embed — so the whole block drops into a JSON value with
   zero escaping.
4. **Verify locally** with Playwright at multiple timestamps (draw-on, pulses, and
   selection states each look different at t=1s vs t=3s).
5. **Minify**, **push** to the target embed, **publish to staging only**.
6. **Export a GIF** when you need it for decks/social.

Full detail lives in `SKILL.md` and the three `references/` files. Read
`references/design-system.md` before choosing any color or font — matching the
palette and the "no gradients / no green-red / subtle-not-glowy" rules is most of
the quality.

## Using this in any harness

The skill is deliberately just Markdown + Node, so it's portable:

- **Claude Code / Claude Cowork (native skills):** drop the folder in your skills
  directory (or install the `.skill` package). `SKILL.md`'s YAML frontmatter is
  read automatically and the skill triggers on matching requests.
- **Any LLM via system prompt / context:** paste `SKILL.md` into the system prompt
  (or `AGENTS.md`, which carries the same guidance without Claude-specific
  frontmatter). The model reads the `references/*` files as needed. Everything is
  self-contained instructions + runnable scripts.
- **Cursor / Windsurf / other "rules" systems:** copy `AGENTS.md` into your rules
  file (e.g. `.cursor/rules/deploy-diagrams.md`). Point the tool at `references/`
  and `scripts/`.
- **OpenAI/other function-calling agents:** expose the three scripts as tools (or
  let the agent run them via a shell tool), and include `SKILL.md` in the system
  prompt. The scripts are dependency-light (Node + Playwright + ffmpeg).

The only external tools the workflow needs are **Node**, **Playwright** (Chromium)
for local verification, and **ffmpeg** for GIF export. The Webflow-push steps are
optional and only apply if your target is a Webflow site.

## Requirements

- Node 18+
- Playwright (Chromium) — `npx playwright install chromium`
- ffmpeg on PATH (only for `record_gif.js`)

## License

MIT — see [LICENSE](LICENSE).

---

Originally built for Deploy.Finance's "Super Perps" landing page. The palette and
copy in the template reference that product; swap the tokens in
`references/design-system.md` to reskin the whole family for your own brand.
