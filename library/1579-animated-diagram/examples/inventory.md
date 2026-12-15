# Live examples in this repo

Read these to see the recipes in production. Each one made a different
trade-off and is worth studying for the lesson.

---

## Pattern A — Single-scene hub-and-spoke

### 1. Hero agent graph — `src/components/Hero.tsx` (lines ~100–175)

The simplest variant: **decorative graph, no message script.** A single
hub-and-spoke with 6 outer nodes (PLANNER, CODER, REVIEWER, DEPLOYER,
MEMORY, TOOLS) and a centre orchestrator. Three small purple/cyan
packets travel along edges via SVG `<animateMotion>`, just to suggest
activity.

**Lesson:** if all you need is "this looks alive", use SVG `<animateMotion>` with packets — no need for the full message + reveal pipeline.

### 2. Orchestration build narrative — `src/components/Orchestration.tsx` + `globals.css` (`msgBeat1..msgBeat8`)

The flagship: **8 beats × 2s = 16s loop**, dual-pane, dictionary-driven,
with a paired right-side browser canvas that builds a fake product
catalog UI in lockstep with the agent messages on the left.

Beats:
1. PLANNER → spec the nav
2. CODER → nav.tsx ✓ → **nav appears** on right
3. PLANNER → spec the catalog → **hero appears**
4. CODER → filters wired → **filter chips appear**
5. CODER → grid rendered → **product grid appears**
6. REVIEWER → low contrast on filter → **red flag pulses on filter row**
7. CODER → fix shipped → **green flag confirms fix**
8. DEPLOYER → deployed ✓ → **Shipped stamp + URL → LIVE**

**Lessons:**
- Forward-running narrative requires per-beat keyframes (positive %), not
  shared keyframes with negative `animation-delay`. The `animation-delay`
  approach runs beats backwards on first load.
- Right-side reveal uses one keyframe per row. Each row stays visible
  from its trigger beat until the loop wrap.
- `prefers-reduced-motion` is a single rule shared with every animated
  element on the page — extend it, don't duplicate it.

### 3. Agent demo trio — `src/components/AgentDemo.tsx` + `globals.css` (`agBeat1..agBeat6`)

**Three stacked scenarios**, each an independent 6-beat × 2s = 12s loop.
Demonstrates how to vary topology without rewriting the machinery:

- **Support copilot** — linear pipeline (USER ↔ AGENT ↔ RETRIEVER, AGENT ↔ TOOL)
- **Research analyst** — fan-out (USER → PLANNER → 3 RAG branches → SYNTH)
- **Code agent** — feedback loop (SENTRY → ANALYZER ↔ REPO RAG → CODER ↔ EVAL → DEPLOY)

Each scenario has its own SVG topology, its own right-side output panel
(ticket UI, brief markdown, code diff), and its own metrics strip.
Breadcrumb dot keyframes are generated **inline** via a `<style>` tag
in the component (see `buildDotKeyframesCSS()`) since only 6 beats × 7
dots = 42 keyframes are needed.

**Lessons:**
- The focal node MUST sit at SVG (200, 140) — otherwise messages start in
  the wrong place and you spend an hour debugging geometry.
- Asymmetric topologies (research, code) need their own `nodes` map per
  scenario. Don't try to share one across topologies.
- Cards stack independently — no cross-card sync, no master timeline.
  Each runs its own loop. Easier to reason about, easier to extend.
- Messages MUST have BOTH `from` AND `to` fields. Earlier code only had
  `from` and animated from-centre-outward; pills semantically going
  between non-centre nodes (e.g. RETRIEVER → AGENT response) looked
  wrong. The fix: explicit `to` per message + interpolate `--src` → `--dst`.
- **Stage `aspectRatio` MUST match the SVG viewBox aspect.** Use `10/7`
  with viewBox `400 280`. Previously was `16/11` — caused dots placed in
  SVG units to be ~2% off from pills positioned in `cqw`, so trails
  visibly drifted from their nodes.
- **Generate dot keyframes via CSS, not SVG `<animate>` SMIL.** SMIL and
  CSS animations don't share an animation clock — they drift apart over
  many cycles. After 5+ cycles SMIL dots were rendering one beat ahead/
  behind the CSS pills. Lockstep is only guaranteed when both use CSS
  keyframes from the same browser engine.

---

## Pattern B — Multi-scene pipeline

### 4. RAG flow / "section-4.pdf · 24 pages" — `src/components/RagFlow.tsx` + `globals.css` (`rag-*`, ~625–1450)

The most complex animation in the repo: **5 scenes × variable pill count = 32s loop**, modelling a full production RAG pipeline from inbound message to persisted answer. Left panel cycles through 5 backend topologies; right panel builds a chat UI in real-time, simulating an LLM streaming an answer with citations.

**Scenes** (master timeline):
- Scene 1 — Inbound (0% → 17.2%, 4 pills): APP → API, rate-limit check, INSERT user message
- Scene 2 — Expand + Embed (17.2% → 34.4%, 4 pills): query expansion via LLM, embed 4 paraphrases
- Scene 3 — Retrieve + Rerank (34.4% → 60.2%, 6 pills): ANN + BM25 hybrid retrieval, RRF fusion, BGE rerank, parent-chunk expand
- Scene 4 — Generate + Verify (60.2% → 77.4%, 4 pills): streaming generation + piggyback verify
- Scene 5 — Persist + Audit (77.4% → 100%, 5 pills): attribution weighting, claim grounding, COMMIT + audit log, dispatch LOO refinement worker

**Right panel — builds across all scenes:**
1. User message bubble (visible from scene 1 on)
2. Phase pill cycles: "preparing" → "retrieving" → "generating" → "verifying"
3. Tool-result badge ("5 chunks · recall@5 0.92") at end of scene 3
4. Streamed assistant answer body during scene 4 (with blinking token cursor)
5. Attribution badges ([1] 60% [2] 40%) early in scene 5
6. Claim grounding line ("3 atomic claims · 100% grounded") mid scene 5
7. Saliency line late in scene 5
8. Action bar (👍 👎 copy uncertainty explain) at end of scene 5
9. "complete" stamp pops in at the very end

**Header scene-label strip:** "● 01 · Inbound" / "● 02 · Expand + Embed" / etc. — uses the SAME `ragScene1..5` keyframes that drive the SVG `<g>` crossfade, guaranteeing sync.

**Lessons:**
- **You CANNOT author 276 dot keyframes by hand.** Use the generator
  (`/tmp/gen-rag-dots.mjs` or the committed template
  `templates/multi-scene-pipeline-keyframe-generator.mjs`). Regenerate +
  splice into globals.css whenever scene boundaries change.
- **Dots fade per-PILL, not per-SCENE.** Scene 3 has 6 pills; if dots
  persisted to scene end you'd see 5 trails on top of each other when
  the 6th pill flies. Per-pill scoping keeps every beat clean. This was
  fixed by changing the dot-keyframe template to fade at `slotEnd`
  instead of `100%`.
- **Focal node stays at SVG (200, 140) across all scenes.** API is in
  every scene; outer participants come and go. This makes the
  scene-crossfade visually coherent (the focal node "stays" while the
  cast around it rotates).
- **Sequence-diagram source-of-truth lives in `message-flow.md`** at the
  repo root. The animation pill order matches that sequence diagram
  numbered step-by-step. When asked to update the pipeline narrative,
  update `message-flow.md` first; the animation is a visual
  recapitulation.
- **Phase pill = 4 absolutely-positioned spans, each with its own visibility keyframe.** Only one is opacity-1 at any moment. Cycling through them costs nothing CPU-wise (all CSS, no JS).
- **Token-cursor pulse only during scene 4.** Outside scene 4 it's
  invisible. Otherwise it would blink during "preparing" / "retrieving"
  which doesn't match what's happening on screen.

---

## What broke during development (bug tax, paid)

These mistakes cost real time. Avoiding them = applying the recipe correctly:

1. **Negative `animation-delay` ran beats in reverse.** First load showed
   DEPLOYER message before PLANNER. Fix: per-beat keyframes with positive
   slot positions in a single shared timeline.

2. **`top: 50%; left: 50%` on a message centred it on the *container*,
   not on the focal node.** When the focal node was off-centre in the
   SVG (e.g. PLANNER at SVG x=140 in a 400-wide viewBox), messages
   started 60px left of where they should. Fix: always place the focal
   node at SVG (200, 140).

3. **Translate percentages mean *element-relative*, not *container-relative*.**
   `transform: translateY(90%)` on a 22px-tall pill = 20px down, not 20%
   of container down. Fix: use `cqw` (container query width) units with
   the parent wrapped in `container-type: inline-size`.

4. **Turbopack stale state masked CSS edits.** When `.ag-msg` rules
   "weren't applying", it was actually that the dev server's `.next/`
   cache was stuck. Fix: `pkill -f "next dev"; rm -rf .next; yarn dev`
   when CSS changes don't seem to take effect.

5. **PT translations are 20-30% longer than EN.** Long pill text
   overflows the SVG label area in screenshots. Fix: keep agent labels
   in English (PLANNER, CODER, API, REDIS, etc.) — they're brand glyphs,
   not copy. Translate the message bubbles and output panels.

6. **Stage `aspectRatio` mismatched viewBox aspect.** `16/11` container
   with `400×280` (`10/7`) viewBox means SVG content is letterboxed by
   ~2% in one axis — pills (positioned in cqw) drift off the SVG nodes
   (positioned in viewBox units). Fix: `aspectRatio: "10/7"`. Then
   `1cqw = 4 viewBox units` uniformly.

7. **Messages without an explicit `to` field.** Old AgentDemo dict only
   had `from` and pills always travelled centre→named. Worked for
   hub-and-spoke but broke when scripting RETRIEVER → AGENT response
   (which should clearly start at RETRIEVER). Fix: every message has
   BOTH `from` AND `to`. Interpolate `--src-dx/dy` → `--dst-dx/dy`.

8. **SMIL dots drifted against CSS pills.** Used `<animate>` for dot
   reveals — animation clock drifts from the CSS keyframes running the
   pills. After 5+ cycles dots were rendering one beat
   ahead/behind the pill. Fix: generate dot keyframes as CSS and let
   them share the same animation engine as the pills. Either inline via
   `<style>` (Pattern A, ~40 keyframes) or via a generator script
   (Pattern B, 276+ keyframes).

9. **Dots persisted across pill boundaries in the same scene.** Used to
   fade dots at scene-end, so within a 6-pill scene the trails stacked.
   Fix: fade dots at the END OF EACH PILL'S SLOT, not at scene-end.

10. **Pill `from`/`to` typos fall back to (200, 140).** No runtime error
    — pill just flies to centre. Hard to spot visually. Fix: keep the
    list of valid agent names short; lint dictionary entries against the
    component's coord-map keys if you're paranoid.
