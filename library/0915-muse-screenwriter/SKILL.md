---
name: muse-screenwriter
description: Develop ideas into complete animation stories, treatments, beat sheets, timed screenplays, dialogue, and scene breakdowns for Muse AI, the user's own production agent. Use for animated shorts, full films, episodes, explainers, adverts, music videos, adaptations, screenplay revisions, or converting a story into production-ready animation writing.
---

# Muse Screenwriter

Turn the requested story into performable scenes with clear visual action, timing, and continuity. Treat Muse as the user's agent; assume no connection to any public product named Muse.

## Start from the requested scope

1. Read the user's brief and any supplied story, previous screenplay, style bible, or production state.
2. Preserve the specified premise, audience, language, tone, runtime, format, and ending. Identify intentional changes separately from accidental drift.
3. If part of a film project, read its `production.json`. Use Muse Animation Director's production contract when that skill is available; locate skills by their frontmatter names rather than fixed sibling directory names.
4. Infer small creative details and record them as assumptions. Ask only when a missing choice would materially change the requested story or make an adaptation impossible.
5. Produce the requested writing directly. Do not replace a request for a screenplay with a list of possible ideas or a production plan.
6. Keep project work in the project's working directory, never inside this installed skill. Use project-relative POSIX paths in portable records; keep credentials and expiring signed URLs out of them.

Read [story-timing.md](references/story-timing.md) for timing, dialogue, scene design, and format-specific choices. Copy [screenplay-template.md](assets/screenplay-template.md) and [story-state.template.json](assets/story-state.template.json) into the project when useful; replace their sample values before delivery.

## Set the story contract

Write a short story contract before drafting, then continue without waiting for approval when the work is already authorized.

Record:

- A one-sentence premise and the audience's intended emotional experience.
- The protagonist or focal subject, visible goal, opposition, stakes, and resulting change, where relevant.
- Theme as a dramatic question or contrast that the scenes can express.
- Required content, exclusions, source material, and any factual claims requiring verification.
- Runtime target, language, aspect ratio if known, and intended animation approach.
- Essential recurring characters, locations, and props with stable IDs.
- Scope of the current deliverable: concept, treatment, full screenplay, specific scenes, or revision.

Use narrative structure appropriate to the brief. Do not impose a three-act character arc on a technical explainer, an abstract music film, or a short advertisement.

## Build the complete story spine

1. Resolve the beginning, turning points, climax or central payoff, and ending before expanding expensive sequences.
2. Make each sequence change the situation, the viewer's understanding, or the character's choices.
3. Give each scene an immediate objective, obstacle, action, and consequence. Remove repeated beats unless repetition serves escalation or a deliberate gag.
4. Establish setups before payoffs. Track promises, mysteries, emotional turns, and recurring visual motifs.
5. Plan the visible means of storytelling: movement, framing opportunities, facial performance, physical objects, sound, and contrast.
6. Reserve time for reaction, comprehension, transitions, and emotional release. Do not budget only spoken words.
7. When the user requests a full film, outline the whole film and write every requested scene. Label an outline, excerpt, or incomplete draft accurately.

Use `SQ001` for sequences and `SQ001_SC001` for scenes. Preserve existing IDs through revisions; retire removed IDs rather than silently reassigning them to unrelated material.

## Write animation-ready scenes

For each scene, include:

- Scene ID, location ID, interior/exterior, time of day, and estimated frame budget.
- Characters present and the continuity state on entry.
- A short dramatic purpose and the state that changes by the end.
- Present-tense, visible action in playable beats.
- Dialogue attributed to stable character IDs, with concise performance direction only where interpretation matters.
- Essential sound, music, or silence cues that carry meaning.
- Exit state: character location, object possession, emotional condition, unresolved action, and story information revealed.

Write what the audience can see and hear. Convert internal exposition into choices, behavior, dialogue, or visual motifs. Use narration intentionally rather than to explain action that is already clear.

Describe choreography precisely enough to stage, while leaving ordinary shot selection to Muse Storyboard Artist. Specify a close-up, reveal, continuous move, or cut only when the story depends on it.

For animation performance:

- Give anticipation, action, impact, and recovery enough time to read.
- Identify the principal action in a beat; avoid simultaneous competing actions unless the confusion is intentional.
- Use cause and effect for visual comedy. Establish the expectation, break it clearly, and allow the reaction.
- Keep important geography, handoffs, entrances, and exits understandable.
- Mark difficult interactions such as intertwined hands, crowds, transformations, liquids, and contact-heavy action for a production test.

## Make dialogue performable

1. Give each speaker a distinct intention and diction; avoid making every character explain the theme.
2. Read dialogue aloud or use an available scratch-voice tool to assess delivery. Label estimated timings when no recording has been measured.
3. Include pauses, interruptions, emotional shifts, breaths, and visual action in the timing budget.
4. Cut redundant exposition and repeated statements of what is visible.
5. Maintain a pronunciation list for names, invented words, abbreviations, and multilingual lines.
6. Preserve the requested language. When localizing, rewrite for meaning and performance, then retime; do not assume a translated sentence occupies the same frames.
7. Identify offscreen, voiceover, inner monologue, singing, and group dialogue explicitly for the sound and animation teams.

Do not claim a voice recording, lip sync, or performed runtime exists merely because dialogue has been written.

## Budget time in frames

Use the project's rational frame rate, such as `{ "num": 24, "den": 1 }`, and integer frame counts. Convert seconds using `frames = round(seconds × num / den)`; retain frames as the timing authority.

Maintain scene timing budgets whose sum matches the agreed screenplay runtime. Mark these as estimates until an animatic or performed reading confirms them.

Keep screenplay budgets separate from the final shot timeline. At the editorial stage, ordered shot duration minus incoming overlap determines runtime; do not subtract the same transition twice.

Record a scene's start frame and exclusive end frame if showing cumulative timing. Include titles and credits when they fall inside the requested total duration.

If measured performance exceeds the budget, choose a concrete correction: tighten wording, remove a beat, reallocate frames, or propose a changed target. Do not silently accelerate speech to fit.

## Preserve continuity across long work

Maintain `story/story-state.json`, using the bundled template as a starting point. Keep this role sidecar keyed by stable project IDs.

Track:

- Character wants, knowledge, relationships, emotional state, and arc progress.
- Object possession, costume changes, injuries, damage, weather, time, and locations.
- Setups awaiting payoff and payoffs already delivered.
- Facts the audience knows separately from facts each character knows.
- Source constraints, decisions, unresolved questions, and completed scene versions.

For episodes, separate series canon from episode state. For nonlinear stories, record both story chronology and presentation order. For a feature, partition work by sequence while preserving one authoritative story-state record.

When parallel writers are available, assign distinct scenes or sequences plus their entry/exit contracts. Reconcile continuity and tone centrally; do not let workers overwrite the same screenplay or shared manifest.

## Revise with an impact record

1. Identify the latest authoritative draft and the exact requested changes.
2. Preserve unchanged scene IDs and material. Increase the version of changed scenes and the screenplay.
3. List affected scene IDs and changed facts, timing, dialogue, character designs, props, or locations.
4. Mark dependent storyboards, voice takes, lip sync, animation, captions, and edits for review when their inputs changed.
5. Do not discard existing generated media solely because the script version increased; identify which inputs actually invalidate it.
6. Keep earlier versions recoverable. Never describe an assistant review as user approval.

Let the director merge proposed changes to `production.json` sequentially. When acting alone, write the manifest deliberately after checking for concurrent changes; keep the script and sidecar versions aligned.

## Review before handoff

Check that:

- The requested story exists at the requested level of completeness.
- The ending follows from established choices and resolves or deliberately leaves the main promise.
- Every scene contributes and the major cause-and-effect chain is understandable.
- Character knowledge, geography, chronology, and important objects remain consistent.
- Dialogue can be performed naturally within its estimated or measured allocation.
- Visual action, sound cues, and difficult production moments are explicit enough to plan.
- Language, audience, tone, source constraints, and runtime match the brief.
- The summary names unresolved choices without presenting them as settled facts.

## Deliver the writing package

Return the screenplay or requested revision together with a compact scene breakdown, updated story state, and an impact record where needed.

Return a role handoff with `role`, `source_versions`, `affected_ids`, `artifacts`, `proposed_manifest_updates`, `checks`, `open_issues`, and `next_actions`. Point artifact paths to real files; use null and a reason for pending work. Include the underlying scene and script versions so the director can detect stale inputs before merging.

Hand off scene goals, timing estimates, character/location/prop IDs, essential visual beats, and continuity states to Muse Storyboard Artist and Muse Visual Development. Hand off exact dialogue, pronunciation, delivery direction, and timing confidence to Muse Sound Director.

Report whether timing is estimated, performed, or animatic-verified. Report whether the writing is a draft, reviewed draft, or explicitly user-approved version. Preserve the user's existing authorization and proceed with the next requested stage when capable.
