# Scale, resources, and revisions

## Match production to format

| Format | Emphasis | Execution unit |
| --- | --- | --- |
| Social video/ad | Immediate premise, readable framing, ending/call to action | Small shot set and destination edit |
| Explainer | Accurate content, causal order, graphics, narration timing | Concept segment with reusable visuals |
| Music video | Song structure, musical landmarks, visual motifs | Phrase/section with timing anchors |
| Narrative short | Goal, obstacle, escalation, payoff | Scene and reviewed transitions |
| Episode | Episode arc, recurring designs, series continuity | Sequence/scene and series bible |
| Feature | Character arcs, act/sequence structure, sustained pacing | Sequence masters backed by editable shots |

Derive shot duration from action and sound, then fit rendering to actual tool limits. Preserve requested runtime. If resources cannot meet it, explain the constraint with a concrete scope option without silently substituting it.

## Build long work in layers

Complete the story and scene inventory before producing disconnected expensive scenes. Establish a representative pilot and reusable assets. Maintain local shot continuity and global story state: what characters know, possess, wear and have experienced.

Give sequences IDs, runtime allocations, scene dependencies, common locations, required characters/props, and acceptance checks. Preserve original takes and edit records under reviewed sequence masters. Check ambience, music, color and character state at joins.

Record review coverage of every shot/transition, per-sequence playback, and assembled audio/structure. Sampling alone does not establish that a feature is fully checked.

## Estimate from evidence

A rough estimate is `shots ≈ target_seconds / assumed_average_shot_seconds`; label the assumption and replace it with planned shot lengths. Account for takes, retries, upscales, voice versions, alternate ratios, handles, and storage. Use actual pilot timing/cost observations where possible.

Calculate cost only from current verified prices or measured account usage. Null budget means unknown, not unlimited permission. Preserve existing authorization and request a decision only for a concrete action outside it. Keep estimated and actual time/cost separate. Do not promise timing from hypothetical generation speed.

## Bound retries

Default to two retries after an initial attempt, configurable in `budget.max_retries_per_shot`. Check running/completed jobs first. A retry is not permission to exceed a ceiling.

Classify faults: ambiguity, identity drift, motion failure, missing reference, unsupported control, audio mismatch, timing/conformance error, or transient provider failure. Fix one cause or choose a specific alternate technique. After the limit mark the shot needs_revision and record a precise next action; continue independent work.

## Propagate revisions

| Changed source | Recheck or invalidate |
| --- | --- |
| Premise/scene order | Screenplay, story state, boards, timing, affected shots/edit |
| Character/costume | References, boards, affected renders/composites |
| Dialogue/performance | Duration, animatic, facial motion/lip sync, subtitles, mix |
| Shot timing/transition | Downstream positions, audio, captions, sequence length, exports |
| Music | Cue alignment, sound bridges, ducking, mix and relevant credits |
| Aspect ratio | Composition/reframe, titles/captions, necessary rerenders |

Keep history and accepted takes. Make the smallest dependency-complete repair. Do not relabel stale files as a new revision.

## Checkpoint and resume

Save manifest, source versions, real paths, selected takes, outstanding jobs/IDs, resource observations, review coverage, blockers, and next executable actions. Distinguish completed work from work awaiting a tool or decision.

On resumption read state, reconcile jobs, validate paths, compare upstream versions, and continue from the earliest broken dependency. Do not duplicate uncertain jobs or discard completed work.
