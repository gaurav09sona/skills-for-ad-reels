# Quality checklist — the rubric for the screenshot critique loop

After running `tools/render.py`, **Read every PNG** and score the figure against this
list. Treat any ❌ as a blocker: fix and re-render. Don't ship until all critical items
pass at 380 / 720 / 1100 px (and the hover shot, if present).

## A. Correctness & legibility (critical)
- [ ] **Nothing clipped or overflowing** the card at any width (check w380 especially).
- [ ] **No overlapping** labels, nodes, or arrowheads; matrix labels not colliding.
- [ ] **Text ≥ 11px** and readable; no text rendered off-canvas.
- [ ] **Console clean** — no JS errors in render.py output (favicon 404 is fine).
- [ ] Numbers/encodings are **accurate** (matrix matches the graph; colors match scale).

## B. The idea reads at rest (critical)
- [ ] The **title states the takeaway**, not just a label.
- [ ] The figure is **understandable before any interaction** (the resting frame is correct).
- [ ] The **caption says what to do AND what it means.**
- [ ] If linked views: the correspondence is **visually obvious** (alignment, shared color/labels).

## C. Interaction works and teaches (critical if interactive)
> A static-looking screenshot does NOT prove interactivity. You MUST drive the real
> events and confirm the DOM reacts — run `tools/probe.py <figure.html>` (or the same
> in a scratch script). It targets **actual marks**, not empty space: d3 marks
> (`.node`, `rect.cell`, `.pill`, `[data-probe]`) probed per mark type, plus Vega
> marks (`.mark-symbol path`). Hand-rolled d3 marks need a `data-probe` attribute to
> be probed. Hovering blank canvas does nothing and will fool you.
- [ ] **Hover a real data mark → a tooltip appears** (Vega) / linked views light up (d3).
- [ ] **Click a mark → the expected thing happens** (selection ring, readout updates,
      linked view changes) — verified by a DOM diff, not by eye.
- [ ] **Every control does something visible** — sliders/dropdowns/checkboxes change
      state, not inert decoration. Drag a brush → linked panel updates.
- [ ] The hover/select state shows the link (focused element emphasized with
      `--fig-blue-dark`, related items highlighted, unrelated dimmed).
- [ ] Emphasis uses the **reserved active color** consistently (not a random new hue).
- [ ] Charts are interactive **by default** (tooltips on) — `charts.js` does this; if you
      hand-roll a Vega spec, add `tooltip` + a `point`/`interval` param yourself.

## D. Visual craft (high value)
- [ ] **Only token colors** used (no stray hex); palette feels like one family.
- [ ] **Warm paper background**, dark-grey (not pure black) ink.
- [ ] Consistent **spacing & alignment**; panels balanced, not cramped or adrift.
- [ ] Strokes/gridlines are **faint** at rest so data, not chrome, dominates.
- [ ] At most **1–3 annotations**, each pointing precisely; italic, short.

## E. Robustness & portability (high value)
- [ ] **Responsive**: panels stack gracefully on narrow; SVGs scale via viewBox.
- [ ] **Deterministic**: re-running render.py produces identical images (seeded RNG).
- [ ] **Self-contained**: runs from a static server with only `lib/` copied alongside;
      no build step; vega scripts present only if charts.js is used.
- [ ] Color is **not the only signal** (weight/opacity/labels also encode state).

## How to record the critique
For each rendered figure, write a short pass/fail note per section and list concrete
fixes. Re-render after fixes. A figure is "done" when A–C are all ✓ and D–E have no
glaring misses.
