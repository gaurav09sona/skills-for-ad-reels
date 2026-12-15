# distill-figure

**Distill-quality interactive figures for any topic — with a build loop that verifies they actually work.**

[中文说明 →](README.zh-CN.md) · [Live gallery →](https://unumbrela.github.io/distill-figure/)

Inspired by the interactive figures of [Distill](https://distill.pub) articles like
[A Gentle Introduction to Graph Neural Networks](https://distill.pub/2021/gnn-intro/),
[Why Momentum Really Works](https://distill.pub/2017/momentum/) and
[A Visual Exploration of Gaussian Processes](https://distill.pub/2019/visual-exploration-gaussian-processes/),
this repo packages that visual + interaction language into three reusable parts:

1. **A zero-build component library** (`lib/`) — d3 v7 ES modules, one `<script type="module">`,
   no bundler, no framework. Linked-highlight views, graphs, matrices, token strips,
   contour fields, credible bands, players, sliders, tabs, tooltips, Vega-Lite chart wrappers.
2. **Design references** (`references/`) — the principles that make a Distill figure feel
   like a Distill figure, 5 composable figure archetypes, and a quality checklist.
3. **A verification loop** (`tools/`) — `render.py` screenshots every figure at 3 widths
   plus a hover state; `probe.py` drives *real* hover/click/drag/keyboard events on real
   marks and reports whether the DOM reacts. A figure that only *looks* right does not pass.

It ships as a [Claude Code](https://claude.com/claude-code) **skill**: the verification
loop exists precisely so an AI agent (which cannot see its own output) can produce
polished, genuinely interactive figures reliably. Humans get the same kit and the same
guarantees.

## Gallery

| | |
|---|---|
| ![Momentum](docs/shots/momentum.png) **Optimization** — contour landscape, GD vs momentum race, click to move the start ([html](examples/repro-momentum.html)) | ![Gaussian process](docs/shots/gp.png) **Gaussian process** — real Cholesky math, click the canvas to add observations ([html](examples/repro-gp.html)) |
| ![SIR network](docs/shots/sir-network.png) **Epidemiology** — SIR on a contact network linked to its curves ([html](examples/sir-network.html)) | ![Bayes test](docs/shots/bayes-test.png) **Probability** — the base-rate fallacy as 1000 clickable people ([html](examples/bayes-test.html)) |
| ![Markov chain](docs/shots/markov-chain.png) **Markov chain** — graph ⇄ transition matrix with linked hover ([html](examples/markov-chain.html)) | ![Text as graph](docs/shots/text-as-graph.png) **Text as graph** — type a sentence, watch its adjacency matrix rebuild ([html](examples/repro-text-as-graph.html)) |

Every figure above is deterministic (seeded), responsive (380 px → 1100 px), and passes
the interaction probe.

## Quick start

Figures are plain HTML + ES modules — they only need a static server:

```bash
git clone https://github.com/unumbrela/distill-figure
cd distill-figure
python3 -m http.server
# open http://localhost:8000/  (gallery) or /examples/<any>.html
```

Build your own: copy `templates/figure.html`, keep `lib/` next to it, and compose
components. A minimal linked graph ⇄ matrix figure is ~30 lines — see the template.

### Verify it (the part most figure kits skip)

```bash
pip install playwright   # uses your system Chrome; no browser download

python3 tools/render.py examples/markov-chain.html --root .   # screenshots ×3 widths + hover
python3 tools/probe.py  examples/markov-chain.html --root .   # drives real events, reports ✓/✗
```

`probe.py` hovers/clicks actual marks (d3 nodes, matrix cells, Vega marks), flips every
control to a *different* value, edits text inputs, clicks inactive tabs — and fails
loudly when a figure has no interactive surface at all.

### Use as a Claude Code skill

```bash
git clone https://github.com/unumbrela/distill-figure ~/.claude/skills/distill-figure
```

Then ask Claude Code for "an interactive Distill-style figure about X". The skill
(`SKILL.md`) tells the agent to build with the component library, screenshot the result,
self-critique against the checklist, and run the interaction probe before claiming done.

## Toolbox

| Module | What it gives you |
|---|---|
| `figure-kit.js` | design tokens & palette, seeded RNG, responsive SVG conventions, d3-jetpack-style ergonomics |
| `linked-highlight.js` | the shared hover/select store behind synced multi-view highlighting |
| `graph-view.js` | node-link diagrams: circular/force layouts, drag, neighbor emphasis, tooltips |
| `matrix-view.js` | adjacency matrices / heatmaps / icon arrays with linked hover + tooltips |
| `token-strip.js` | the "sentence as pills" idiom, linked to matrices |
| `plot-view.js` | continuous math: contour fields, credible bands, trajectories, click-the-canvas |
| `connectors.js` | animated arrows *between* panels, even across CSS-3D transforms |
| `controls.js` | play/step/scrub player, sliders, buttons, tabs |
| `editable-input.js` | type → live recompute |
| `charts.js` | Vega-Lite scatter/line/bar/boxplot, interactive by default, with brush/zoom/link callbacks |
| `annotate.js` | curved "swoopy" annotation arrows |
| `tooltip.js` | one shared floating detail card for all d3 views |

## The five archetypes

1. **Linked diagram** — one object, two+ representations, synced highlighting (*the flagship*)
2. **Step / scrub / animate** — watch a process unfold at the reader's pace
3. **Editable input** — change the cause, watch the effect
4. **Statistical panel** — scatter/curves with brush-to-select driving other views
5. **Continuous function / field** — landscapes & bands the reader manipulates in place

They compose: the richest figures are #3 feeding #1 with a #2 player on top.
See [`references/archetypes.md`](references/archetypes.md).

## Credits

- Figure language inspired by [Distill](https://distill.pub) publications (CC-BY); all
  code here is an independent reimplementation of the *idioms*, written from scratch.
- Built on [d3 v7](https://d3js.org) and [Vega-Lite](https://vega.github.io/vega-lite/).
- Annotation arrows inspired by Adam Pearce's swoopy-drag (MIT).

## License

[MIT](LICENSE)
