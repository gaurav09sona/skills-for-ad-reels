# Story architecture

Choose a teaching sequence, not a feature tour. The audience should always know what changed and why the next chapter exists.

## Chapter archetypes

| Archetype | Question it answers | Strong visual |
| --- | --- | --- |
| Orientation | What are the parts? | labeled anatomy or system map |
| Contrast | How is A different from B? | parallel lanes with shared variables |
| Preparation | What must exist before work begins? | artifact or setup pipeline |
| Routing | Who owns each responsibility? | partition map or swimlane |
| State | What persists and what changes? | state store with reads and writes |
| Transformation | What happens inside one unit of work? | expanded pipeline or equation-to-diagram |
| Repetition | What repeats, and what is reused? | loop with stable and changing state |
| Bottleneck | Where does time, capacity, or risk accumulate? | constrained path or budget view |
| Measurement | How do we know it works? | measurement plan, not invented results |
| Synthesis | How does the complete journey fit together? | compressed end-to-end replay |

## Beat design

A beat should introduce one meaningful change: reveal the next participant, move one named payload, change one state, open one internal process, show one decision or boundary, compare one alternate path, or return to a stable overview.

Avoid beats that reveal unrelated labels together or use motion without changing understanding. Captions should be complete claims and use the same nouns as the diagram.

## Continuity

Build an entity dictionary before implementation. For each recurring entity, define its name, color category, shape family, and state. Do not rename an entity halfway through or reuse its color for another meaning.

The synthesis chapter may compress earlier detail, but it must preserve causal order, ownership, persistent versus transient state, alternate versus mandatory paths, and qualifications established earlier.

## Speaker notes

For each chapter, write a 60–150 word talk track, animation cues tied to beat numbers, a transition that motivates the next chapter, and a caveat when the illustration is conceptual or configuration-dependent.

Speaker notes should add meaning: define terms, explain the relationship, state the qualification, and give the audience a reason to care.
