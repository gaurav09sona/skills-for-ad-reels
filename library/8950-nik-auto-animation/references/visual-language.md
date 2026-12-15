# Nik-auto animation visual language

Use this file for composition, semantic patterns, and motion. Read `themes.md` for color and `animation-categories.md` for category-specific grammar.

## Composition

- Use the full 2048 × 1536 canvas.
- Keep essential objects inside the central 80% safe area.
- Build one dominant visual idea per scene with one focal object and two to five supporting objects.
- Leave deliberate negative space around labels and moving objects.
- Place short keywords beside or inside the object they identify.
- Carry one object, color, or line across adjacent scenes when it preserves continuity.

## Semantic patterns

| Pattern | Use for | Typical objects |
|---|---|---|
| `comparison` | A versus B, before versus after | split field, two cards, dim/bright contrast |
| `container` | One system holds many items | browser frame, hub, folders, nested cards |
| `route` | Sequential movement or migration | path, checkpoints, moving pulse |
| `network` | Relationships, audience, distribution | center node, radial links, user nodes |
| `loop` | Feedback and iteration | circular arrows, three-stage cycle |
| `timeline` | Historical or ordered development | horizontal rail, milestones, focus window |
| `transformation` | Input becomes output | source object, transition bridge, result |
| `funnel` | Selection, filtering, conversion | wide entry, narrowing layers, result |
| `dashboard` | Evidence and performance | one chart plus two supporting metrics |
| `process-flow` | Causal or operational steps | nodes, arrows, active-step highlight |
| `scale-up` | Growth, spread, compounding | expanding rings, rising bars, multiplying nodes |
| `focus-shift` | Priority or bottleneck changes | camera focus, weight transfer, highlighted target |
| `simulation` | A mechanism evolving over time | state variables, moving parts, cause-and-effect feedback |
| `spatial-depth` | Layering, assembly, internal structure | isometric layers, exploded view, perspective planes |
| `interaction-loop` | Input, response, score, retry | pointer, target, feedback pulse, state panel |
| `unit-field` | One mark represents one truthful unit | ticks, dots, hairlines, count labels |
| `rank-shift` | Order changes over time | moving rows, proportional bars, period label |
| `live-stream` | A rolling metric or signal | moving window, endpoint value, stable scale |
| `shape-morph` | The same entities need multiple readings | keyed points, layout states, persistent identity |

The pattern explains the meaning. The animation category controls how that pattern looks and moves.

## Typography

- Use system Chinese sans-serif fonts; use a monospace face for numeric data and code labels.
- Set focal keywords at 52–84 px and supporting labels at 28–42 px.
- Keep labels horizontal and visually attached to their object.
- Fit each scene within four short keywords. Use names, numbers, and paths only when the source requires them.

## Motion grammar

- Complete entrances in 300–700 ms.
- Use 700–1600 ms for the main explanatory movement.
- Hold the resulting state long enough to recognize the idea.
- Use `power2.out`, `power3.out`, `back.out(1.4)`, or restrained `elastic.out`.
- Use opacity, translation, scale, path reveal, morph-like shape replacement, stagger, and camera framing to show meaning.
- Reuse direction for the same causal direction.
- Drive all movement from the master GSAP timeline so `seek(ms)` reconstructs the frame.
- Replace randomness with seeded values written into the HTML before export.

## Hard guardrails

- Render graphic labels rather than full-sentence subtitles.
- Keep each scene focused on the information available by its SRT boundary.
- Use decoration only when it reinforces category, depth, state, or hierarchy.
- Keep glow, shadow, gradients, and glass effects subordinate to the focal information.
- Represent real data with truthful scales, labels, units, and ordering.
