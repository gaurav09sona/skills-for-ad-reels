# Story and Scene Design

The goal is not to decorate narration. The viewer should be able to recover the argument from the sequence of visual states.

## Build a concept spine

Write the video as a sequence of questions the viewer can now answer. A strong scene usually changes one part of the viewer’s mental model:

1. establish an object or situation;
2. expose a problem, contrast, or missing link;
3. perform a visible operation;
4. hold on the resulting state while naming the idea;
5. connect that state to the next scene.

Use recurring objects as anchors. A token, vector, point, interval, matrix, or state can travel across scenes and accumulate meaning. This continuity is usually more explanatory than a sequence of independent title cards.

Before coding a dense scene, sketch its occupied rectangles and connector corridors. Read [layout-and-collision.md](layout-and-collision.md) and assign every stage, annotation, shared path, and subtitle a non-competing region.

## Visual proof obligations

For each claim, choose a visual action that demonstrates it:

- “Only a few experts run” → fan out to all experts, visibly select top-k, dim inactive paths, and aggregate selected outputs.
- “The method converges” → animate the error or interval shrinking while preserving the invariant.
- “This term cancels” → transform matching terms and remove them at the moment the cancellation is justified.
- “Communication is reduced” → show tensor width before and after projection and move the narrower representation across device boundaries.
- “The algorithm is quadratic” → grow the input and visibly count or tile the pairwise interactions before presenting the formula.

Text can label the action, but should not substitute for it.

When an analogy carries an explanation, give it its own visual proof obligation. Show the concrete behavior first, preserve the relevant correspondence during the transition to the technical representation, then remove any parts of the analogy that no longer apply.

## Model architecture pattern

Organize around a token or tensor trace:

- introduce the input and its shape;
- pass it through one representative block;
- reveal repeated structure without replaying every block;
- separate parameterized computation from routing, normalization, residual paths, or communication;
- show where dimensions change and why;
- trace one example end to end;
- zoom out to system scale only after the local mechanism is understood;
- close with the main tradeoff: quality/capacity versus compute, memory, latency, or communication.

Use stable color roles. For example: cyan for data, purple for learned transforms, gold for control/selection, green for accepted or active paths, red for cost/error. The exact palette may change; the meaning should not.

## Algorithm pattern

Choose the smallest example that exhibits the real behavior. Show:

- input and initial mutable state;
- the decision made in one iteration;
- how the state changes;
- the invariant that remains true;
- termination or convergence;
- scaling from the example to general input size;
- a failure case or tradeoff when relevant.

Keep state spatially stable. Values should update in place so the viewer can compare before and after. Avoid teleporting the whole layout between iterations.

## Mathematics pattern

Move through three representations when useful:

1. **concrete:** numbers, points, areas, vectors, or a worked case;
2. **geometric/structural:** the relation that stays true under transformation;
3. **symbolic:** notation that compresses the established visual idea.

Use matching transformations for algebra and preserve color identity for corresponding terms. Reveal only the portion of an equation currently being discussed. If a proof depends on a subtle condition, visualize the condition or show what breaks without it.

## Pacing and density

- Let important states settle long enough to be read, but avoid a static full-screen card for an entire spoken paragraph.
- Prefer a sequence of motivated local changes over simultaneous entrance of every element.
- Use emphasis sparingly: highlight, isolate, compare, or zoom only when attention genuinely shifts.
- Carry established diagrams across chapter boundaries when the next idea builds on them. Do not fade to empty by habit.
- Use a deliberate opening image and a resolved ending state. A recap should recombine visual objects already understood, not introduce a fresh list.
- Inspect the midpoint of transforms: objects that do not overlap at their endpoints can still collide while moving.
- When narration introduces several independent ideas in sequence, maintain a visible-state ledger for those beats. Retire, transform, or dim the previous semantic group before the next independent group becomes primary; do not let the final frame become an accidental archive of the whole paragraph.
- Give the learner a short prediction moment before an important reveal. The pause should invite reasoning, not create dead air; retain the relevant diagram and subtle focal motion.

## Text and subtitles

On-screen text should name structures, values, hypotheses, or conclusions that the viewer needs to inspect. Narration provides connective explanation. Subtitles reproduce speech accessibly but should occupy a planned lane with adequate contrast.

Check non-Latin fonts before building many scenes. Render a glyph sample containing representative Chinese characters, punctuation, Latin abbreviations, digits, and mathematical symbols. Treat missing glyphs as a blocking defect.

## Common failure modes

- A diagram is technically animated but nothing about the mechanism is visible.
- Decorative particles or grids create motion while the explanatory objects remain static.
- Equations appear before symbols have visual meaning.
- Every scene resets, forcing the viewer to rebuild context.
- Labels, narration subtitles, and equations compete for the same lower third.
- A router, vector, or aggregator is placed over the expert bank because the scene was positioned object-by-object without a stage grid.
- Arrows are sent center-to-center and cut through labels or unrelated nodes.
- The animation is composed first and globally scaled afterward to manufacture a subtitle lane, making all labels smaller while preserving internal collisions.
- Full-scale architecture is shown before a small traceable example.
- The video repeats source phrasing but never resolves the viewer’s likely misconception.
