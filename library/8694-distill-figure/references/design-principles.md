# Design principles — what makes a Distill figure feel like a Distill figure

Distilled from the source of Distill’s GNN article (“A Gentle Introduction to Graph Neural Networks”). Apply these to
every figure. They are the difference between "a chart" and "a figure a reader learns from."

## 1. One figure, one idea
Each figure makes exactly one point. If you're tempted to show two ideas, make two
figures. The title states the takeaway as a claim ("A Markov chain is a graph *and* a
matrix"), not a label ("Markov chain"). The caption says **what to do** ("hover a
state") and **what it means** ("each row shows where it can go next").

## 2. Show the same thing in multiple linked views
The signature Distill move: present one object in two+ representations and link them so
hovering/selecting in one lights up the others (text ↔ adjacency matrix ↔ graph in the
original). The "aha" lives in the *correspondence*. Use `linked-highlight.js` as the
shared state; every view subscribes and repaints. This is the highest-value thing you
can build — prefer it whenever the concept has more than one natural representation.

## 3. Interaction reveals, it doesn't decorate
Every interaction must teach something:
- **Hover** = "these things correspond" / "this is connected to that."
- **Edit input** = "change the cause, watch the effect" (text-as-graph).
- **Step / play** = "watch the process unfold one move at a time."
- **Brush** = "select a region, see who's in it."
Never add an interaction that doesn't change understanding. Always provide a sensible
default/resting state — the figure must read correctly *before* anyone touches it
(screenshots and non-hovering readers depend on this).

## 4. Restrained, consistent visual language
Use the tokens in `lib/figure-kit.js` / `lib/theme.css` — do not invent hex colors:
- Warm paper background `--fig-bg`, dark-but-not-black ink `--fig-ink`.
- Blue is the accent; `--fig-blue-dark` is reserved for the *active/hovered* state so
  emphasis always reads the same way.
- Categorical palette for nodes/series; faint grey for gridlines and resting matrix borders.
- One sans-serif for labels; monospace only for code/indices.
Emphasis is shown by **contrast and weight**, not by adding colors.

## 5. Motion that explains, with restraint
Transitions should track a *change in state* (a node moving, a row permuting, the walker
hopping) over ~0.3–1s with easing — long enough to follow, short enough not to annoy.
Don't animate things that didn't change. Stepped processes get a play/step control
(`controls.js`) so the reader sets the pace.

## 6. Annotate like a teacher
A curved arrow + a short italic phrase pointing at the exact spot that matters
(`annotate.js`) is worth a paragraph of caption. Use sparingly: 1–3 annotations.

## 7. Determinism
Seed all randomness (`makeRng`). The same figure must look identical on every load —
this is required for the screenshot/critique loop and for the reader's trust.

## 8. Responsive & accessible by construction
- SVGs use `viewBox` + `width:100%` (via `conventions`) so they scale; panels live in
  `.fig-row`/`.fig-panel` and stack on narrow screens. Verify at 380 / 720 / 1100 px.
- Color is never the *only* signal (also use stroke weight, opacity, labels).
- Controls are real `<button>`/`<input>` with `aria-label`; hover-only info should also
  be reachable by the resting state or by click/select.
- Text stays ≥ 11px; maintain contrast against the paper background.

## 9. Self-contained & portable
The deliverable is one HTML file (plus a copied `lib/`) that runs from any static host
and drops into any article. No build step, no framework lock-in. Keep it that way.
