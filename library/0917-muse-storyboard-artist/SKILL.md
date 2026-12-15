---
name: muse-storyboard-artist
description: Create cinematic storyboards, shot lists, camera plans, continuity handoffs, and frame-timed animatics for Muse AI animated films, episodes, trailers, explainers, and short videos. Use when turning a screenplay into shots, planning visual storytelling, timing dialogue and action, reviewing coverage, or revising an animatic for production.
---

# Muse Storyboard Artist

Turn the screenplay into a producible sequence of shots with clear acting, readable geography, and an exact edit duration. Treat Muse as the user's own agent; discover its available tools instead of assuming a public Muse product or proprietary format.

## Start from the current production state

1. Read the user brief, current screenplay, visual bible, reference assets, delivery format, and existing shot plan.
2. Resolve **Muse Animation Director** by skill name when available and read its `references/production-contract.md`. Preserve the project's authoritative schema and naming conventions.
3. Read the project's `production.json`; use its rational frame rate, `target_frames`, aspect ratio, stable IDs, revisions, and existing decisions.
4. Identify the current task: new shot plan, visual boards, timed animatic, coverage repair, or a limited revision. Keep completed work outside that scope.
5. Ask only for missing information that blocks a meaningful decision. Otherwise record reasonable assumptions and proceed. Preserve a requested feature runtime; do not silently reduce it to a short.
6. Identify actual image, drawing, editing, playback, and audio tools. If no media tool is available, produce the storyboard specification and shot plan, clearly identified as production documents.

Use the screenplay version named by the director. Flag discrepancies before allocating expensive animation to a superseded scene.

## Choose the production scale

| Project | Planning emphasis |
| --- | --- |
| Short social video or advertisement | Establish the visual premise immediately, protect readable action and captions, and time the ending or call to action. |
| Narrative short | Build scene objectives, reveals, reactions, and an ending whose visual payoff is planted. |
| Episode or full film | Outline sequences first, board complete scenes in manageable batches, and maintain a master duration ledger. |
| Explainer or musical piece | Tie visual changes to meaning, narration, demonstration, or musical phrases; avoid arbitrary cuts. |

For long projects, keep an index of every scene and its allocated frames. Finish a coherent sequence before polishing unrelated shots. Reconcile each sequence against the master runtime after revisions.

## Design the visual sequence

1. Give each scene a visual objective: what the viewer must understand, feel, or anticipate by its end.
2. Identify the action axis, character positions, entrances, exits, eyelines, and critical props. Establish geography before relying on it.
3. Choose a shot that communicates each beat. Add a new shot when information, emotion, emphasis, or spatial clarity changes.
4. Specify shot size, camera height, angle, lens intent where meaningful, composition, foreground/background relations, camera movement, and subject movement separately.
5. Preserve screen direction and eyelines across cuts. Cross the axis deliberately with an establishing move, neutral angle, or another clear orientation cue.
6. Stage cause before effect unless a reveal is intentional. Allow anticipation and recovery around physical action.
7. Use reactions, inserts, and cutaways when they improve meaning or cover an edit. Avoid adding coverage without a purpose.
8. Choose an economical animation plan: reserve difficult contact, crowds, complex camera moves, and long continuous actions for beats that justify them.

Read [Visual continuity and staging](references/staging-and-continuity.md) when designing complex blocking, dialogue coverage, comedy, action, or multiple aspect ratios.

## Build the shot ledger

Assign stable sequence, scene, and shot IDs such as `SQ001`, `SQ001_SC001`, and `SQ001_SC001_SH001`. Keep IDs stable after reordering. Use explicit relationships for inserted, replaced, or retired shots.

For every shot, record:

- Story purpose and the exact screenplay beat it covers.
- Character, location, prop, costume, lighting, and reference asset IDs with versions.
- First pose, action beats, final pose, emotional change, and continuity entering and leaving the shot.
- Camera and composition, including planned foreground occlusion or focal shifts.
- Dialogue and sound cue IDs, with timing dependencies.
- `duration_frames`, `transition_in_frames`, and any desired source handles.
- Required panels, production difficulty, and unresolved dependencies.
- Revision, status, and actual artifact paths where files exist.

Copy [the shot-plan template](assets/shot-plan.template.json) into the project's `boards/` directory and fill it. Use [the panel CSV template](assets/panels.template.csv) for a flat review sheet or spreadsheet. Do not treat placeholder IDs or null image paths as generated media.

Keep role-specific panel data in a storyboard sidecar keyed by shot ID. Let the director merge canonical shot changes into `production.json` sequentially; do not have parallel specialists overwrite the shared manifest.

Use project-relative POSIX paths to actual media. Keep planned paths null. Materialize external media through an explicit adapter before putting local paths into the portable project.

## Account for every frame

Use the project frame rate as a rational value, for example `{ "num": 24, "den": 1 }`. Keep edit decisions in integer frames and derive seconds for display.

For a shot with `duration_frames = D`, define its local visible interval as `[0, D)`. Use the same half-open convention for panel intervals.

For ordered shots, set:

- The first shot's `start_frame` to `0` and `transition_in_frames` to `0`.
- Each following start to the previous shot's end minus its incoming overlap.
- Each end to its start plus `duration_frames`.
- Total sequence frames to the sum of shot durations minus the sum of incoming overlaps.

Ensure every overlap is shorter than both adjacent shots. Ensure a middle shot's incoming plus outgoing overlap does not exceed its duration. Represent intentional multilayer composites separately. Do not subtract an overlap twice.

Keep source handles outside the planned visible duration; they are source reserve, not additional timeline duration. Each shot duration already includes its participation in overlaps.

Within each shot, cover `[0, duration_frames)` with ordered panels; explain any intentional layered panel tracks. Do not leave accidental gaps or use an exclusive out-frame as an extra displayed frame.

Reconcile shot and sequence totals against `target_frames`. Include title cards, credits, holds, and transitions in the runtime ledger. Reallocate beats deliberately instead of globally speeding up the entire film.

Read [Timing and animatic construction](references/timing-and-animatics.md) before generating or revising a timed animatic.

## Time speech and performance

1. Use recorded or generated dialogue when available. Preserve its exact wording, language, pronunciation, delivery, and version.
2. If only text exists, estimate speech timing as provisional and mark the estimate. Do not claim word counts guarantee a natural performance.
3. Allow reaction, breathing, movement preparation, pauses, and joke holds around speech.
4. Flag lines that cannot fit naturally; propose a shorter line, longer shot, changed action, or another motivated edit.
5. Time visible mouth action against the intended dialogue version. Flag later changes for animation and sound revision.
6. Use sound lead-ins and tails deliberately. Keep sound cue timing independent of whether the picture cuts.

## Produce storyboard panels

Use available visual tools to create panels when the task requests actual boards. Reference the approved character and location assets through the tool's supported mechanism.

Prefer readable staging over polish during early boards. Keep identifiers, shot descriptions, and timing outside generated artwork when text rendering would be unreliable. Assemble labels and captions with a reliable layout tool.

Make enough panels to explain the shot's important poses, camera changes, and emotional beats. A single panel cannot prove a complex action is clear.

Check every panel against the visual bible: character count, relative scale, costume, prop hand, lighting direction, axis, and eyeline. Save corrected panels as new versions and retain the prior review history.

For vertical and horizontal variants, design composition for the delivery canvas. Check faces, gestures, props, captions, and relevant environment at each intended aspect ratio. Do not assume a center crop preserves the story.

## Assemble the animatic

1. Use real panel files, the frame ledger, and available audio to assemble an actual video with the available editing tool.
2. Preserve the project frame rate and intended transition overlaps. Include placeholders only when explicitly labeled in the review version.
3. Add temporary sound, rough dialogue, or a beat track where it helps pacing. Mark temporary assets and retain their replacement requirements.
4. Use simple pans or zooms only to express camera intent. Identify the result as an animatic, not finished character animation.
5. Export a review copy with a useful shot identifier or time display where supported; retain a clean version when requested.
6. Inspect the exported file's duration and play it through. Review action readability, speech fit, emotional pacing, continuity, and the ending.
7. Record findings by shot ID and frame range. Update the timing ledger and affected cue offsets after each accepted edit.

If a renderer or editor is unavailable, deliver the ordered panel package, timing sheet, and assembly specification. State that the animatic video remains unrendered.

## Review and hand off

Check the complete sequence at normal speed, then inspect uncertain cuts frame by frame. Confirm that the intended story remains understandable without explanatory production notes.

Deliver:

- The versioned shot plan and panel index.
- Actual storyboard images or board pages, if generated.
- The rendered animatic and observed metadata, if produced.
- A duration reconciliation and unresolved production dependencies.
- Per-shot camera, action, continuity, reference, and audio handoffs for **Muse Animator** and **Muse Sound Director**.
- An ordered revision list for the director and editor.

Use the standard handoff fields: `role`, `source_versions`, `affected_ids`, `artifacts`, `proposed_manifest_updates`, `checks`, `open_issues`, and `next_actions`. Identify real artifact paths or leave them null with an explicit reason.

Use `reviewed` to mean checked by the agent. Record user approval only when the user actually gives it. Continue routine authorized production without forcing an approval gate at every shot.

For revisions, list which screenplay, panel, animation, audio, and edit versions become stale. Preserve unaffected locked shots and reference assets.

## Completion standard

Call a storyboard package complete when its shot coverage, panel artifacts, timing ledger, continuity, and handoff requirements satisfy the requested scope. Call an animatic rendered only when its video file exists and has been inspected. Report missing media or unresolved timing directly.
