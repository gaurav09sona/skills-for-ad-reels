# Figure archetypes — pick one (or compose several)

Each archetype lists: when to use it, which `lib/` pieces to wire together, and the
key interaction. Compose freely — the worked example `examples/markov-chain.html`
combines #1 (linked diagram) + #2 (step player).

All examples assume the standard header:
```js
import * as d3 from 'https://cdn.jsdelivr.net/npm/d3@7/+esm';
import { installKit, makeRng } from './lib/figure-kit.js';
import { createHighlightStore } from './lib/linked-highlight.js';
installKit(d3);
const store = createHighlightStore();
```

---

## 1. Linked diagram (graph ⇄ matrix ⇄ text)  — *the flagship*
**Use when** an object has two+ natural representations and the insight is their
correspondence: a network as nodes-and-edges *and* an adjacency/transition matrix; a
sentence as tokens *and* a dependency matrix; an org chart as tree *and* table.

**Wire:** `graph-view.js` (`GraphView`) + `matrix-view.js` (`MatrixView`), both passed
the **same** `store`. Hovering either lights up both. Add `editable-input.js` if the
object should be user-editable (see #3).

For **text/sequence** objects (a sentence, a token stream), use `token-strip.js`
(`TokenStrip`) instead of `GraphView`: it draws words as sized "pills" joined by arrows
and, sharing the same `store`, lights up the matching row+column cross in the linked
matrix on hover — this is the Distill text-as-graph idiom. See
`examples/repro-text-as-graph.html` (a faithful reproduction of the original).

```js
import { GraphView } from './lib/graph-view.js';
import { MatrixView } from './lib/matrix-view.js';
new GraphView(d3, { sel:'#a', store, directed:true }).setData({ nodes, links });
new MatrixView(d3, { sel:'#b', store, rowLabels, colLabels }).setData(matrix);
```
**Key interaction:** linked hover. **Resting state:** full, unfaded, readable.

Add `tooltip: (n) => html` to either view for attribute readouts on hover (the
graph-description idiom: "this node is a carbon atom with 3 bonds"). If the
representations are alternatives rather than side-by-side companions (image | text |
graph of the same object), switch them with `controls.js` `tabs()` instead.

---

## 2. Step / scrub / animate a process
**Use when** there's a sequence: an algorithm's iterations, message-passing rounds, a
random walk, gradient-descent steps, a timeline.

**Wire:** `controls.js` `StepPlayer` drives a callback that repaints any view (often a
`GraphView`/`MatrixView` selection via `store.setSelect(...)`). Use `slider()` for a
continuous parameter, `button()` for one-shot actions (shuffle/reset).

```js
import { StepPlayer, slider } from './lib/controls.js';
new StepPlayer(d3, { sel:'#controls', steps: frames.length, fps:1.2,
  labels: frames.map(f => f.label), onStep:(i)=> paint(frames[i]) });
```
**Key interaction:** play/step + scrub. **Resting state:** frame 0, clearly the start.

---

## 3. Editable input → live recompute
**Use when** the reader should change a cause and see the effect: type a sentence and
watch its graph form; edit a regex/formula/sequence and watch the parse.

**Wire:** `editable-input.js` `editableText`/`tokenField` → recompute data → call the
view's `.setData(...)` in the callback. Combine with #1 so the new data relinks.

```js
import { tokenField } from './lib/editable-input.js';
tokenField(d3, { sel:'#in', value:'Graphs are all around us', mode:'word',
  onTokens:(toks)=> rebuild(toks) });   // rebuild() builds nodes/links + setData
```
**Key interaction:** type → instant update. **Resting state:** a good default string.

---

## 4. Statistical panel with brushing
**Use when** the point is a distribution / relationship / comparison across many points
or groups: PCA scatter, ablation box plots, scaling curves.

**Wire:** `charts.js` `scatter`/`line`/`bar`/`boxplot`/`spec` (needs the vega scripts
from `templates/figure.html`). Set `brush:true` and use `onBrush` to drive a `store` so
a selection in the chart highlights a linked diagram. For curves over time/steps, use
`line` with `colorDomain/colorRange` pinned to the linked view's colors and `onClick`
to jump a StepPlayer (see `examples/sir-network.html`).

```js
import { scatter } from './lib/charts.js';
scatter(d3, { sel:'#chart', data, x:'pc1', y:'pc2', color:'label',
  brush:true, onBrush:(sel)=> store.setSelect({ region: sel }) });
```
**Key interaction:** brush to select. **Resting state:** all points, legend visible.

---

## 5. Continuous function / field + direct manipulation
**Use when** the object is a continuous function or 2D surface and the insight lives in
its *shape*: a loss landscape and the optimizer's path across it, a posterior with its
credible band, a phase portrait, supply-demand curves, a wave.

**Wire:** `plot-view.js` (`PlotView`). Give it `f:(x,y)` for filled contours (the
landscape idiom) or use it as a plain XY plot; overlay `.line/.band/.points` keyed by
id (re-call to update); let the reader act **on the canvas itself** via `onClick(x,y)`
(move a starting point, add an observation) and `readout` (hover → local values).
Combine with #2 (StepPlayer animates a trajectory) and sliders (#3) for parameters.

```js
import { PlotView } from './lib/plot-view.js';
const pv = new PlotView(d3, { sel:'#plot', xDomain:[-2,2], yDomain:[-1,1],
  f:(x,y)=> x*x + 20*y*y, onClick:(x,y)=> restartFrom(x,y),
  readout:(x,y,v)=> `f = ${v.toFixed(2)}` });
pv.line('path', trajectory);  pv.points('obs', data, { tooltip:d=>… , onClick:d=>… });
```
**Key interaction:** click/hover the canvas — change the cause *in place*.
**Resting state:** the full, finished picture (complete path / full band).
See `examples/repro-momentum.html` and `examples/repro-gp.html`.

---

## Choosing & composing
- Two representations of one thing → **#1**.
- A thing that changes over steps → **#2** (add #1 if it also has two views).
- Reader-supplied input → **#3**.
- Many datapoints / quantitative comparison → **#4**.
- A continuous function/surface whose shape is the point → **#5**.
- The richest figures layer them: editable input (#3) feeding linked views (#1) with a
  step player (#2) — exactly the originals' approach.
