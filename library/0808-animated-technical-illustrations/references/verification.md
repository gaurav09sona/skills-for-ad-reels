# Verification protocol

## Structural checks

- Every chapter ID is unique and URL-safe.
- Every chapter has a title, takeaway, source, and at least two beats.
- Every edge references existing node IDs.
- Every reveal and flow step is within the chapter's beat range.
- Source links use HTTPS and resolve.
- No sample placeholder or invented metric remains.

## Semantic animation pass

Step through every beat from zero. At each beat, ask:

1. Does the caption describe exactly what changed?
2. Did the cause appear before the effect?
3. Does the connector point in the correct direction?
4. Does color still mean what the legend says?
5. Is a parallel or optional event being shown as mandatory sequence?
6. Did persistent state change at the correct time?
7. Does the final state agree with the speaker notes and synthesis chapter?

Test Replay, Play/Pause, Step, timeline scrubbing, speed, Previous/Next, chapter tabs, keyboard navigation, and direct hashes. Reload a middle chapter and the final chapter.

## Responsive and accessibility pass

At 320px, 768px, and desktop, verify no horizontal page overflow, readable labels or an intentional pan strategy, 44px touch targets, logical control order, visible focus indicators, meaning without color, and a stable reduced-motion state.

## Factual pass

Audit the visible artifact, not only the prose. Check numbers independently. Follow every source link. Pin source-code evidence to a reviewed commit when practical. Put configuration-dependent claims beside the affected diagram, not only in a general disclaimer.

For a high-stakes or vendor-facing artifact, create a chapter-by-chapter review table with claim, evidence, qualification, correction, and remaining validation. State plainly when no device trace, experiment, or domain-expert certification was performed.
