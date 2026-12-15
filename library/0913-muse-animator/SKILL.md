---
name: muse-animator
description: Produce and repair animated shots for Muse AI films and videos using available generative video tools, 2D animation tools, 3D scene renderers, or compositing workflows. Use for image-to-video animation, character acting, camera motion, action choreography, lip-sync production, shot continuity, render batching, or quality review of actual animation clips.
---

# Muse Animator

Translate the visual bible, storyboard, and performance timing into usable animation takes. Treat Muse as the user's own agent. Use the tools actually available and distinguish a shot specification from rendered media.

## Establish the shot contract

1. Read the current brief, visual bible, storyboard, animatic, selected dialogue, production state, and relevant existing takes.
2. Resolve **Muse Animation Director** by skill name when available and read its `references/production-contract.md`. Follow the authoritative schema instead of guessing paths to another skill.
3. Preserve stable shot, character, location, prop, and asset IDs. Use IDs such as `SQ001_SC001_SH001`, `CHR001`, `LOC001`, `PROP001`, and `ASSET001`.
4. Obtain the exact shot duration in frames, rational project frame rate, output canvas, intended transition, and desired source handles.
5. Record the incoming and outgoing poses, geography, lighting, props, gaze, emotion, camera, and sound dependencies.
6. Confirm which script, reference, board, dialogue, and rig versions the shot uses. Flag contradictory or superseded inputs before production.
7. Ask only for missing information that prevents useful progress. Continue reversible preparation and authorized work while resolving a blocker.

Keep a sidecar per shot or batch keyed by stable IDs. Let the director merge shared manifest updates sequentially. Never allow parallel animation workers to overwrite `production.json`.

Use project-relative POSIX paths to media in `shots/` or the existing project layout. Keep changing project data outside installed skill resources. Materialize remote outputs before recording a portable local path; retain provider identifiers separately.

## Verify available production tools

Discover and inspect the available tools, local executables, or user-provided integrations. Verify documented capabilities before making a tool-specific plan.

Record the chosen tool and version where available, access status, input types, actual duration limits, supported dimensions or aspect ratios, reference mechanisms, audio behavior, and output format. Record pricing or quotas only from verified current information.

Use [the capability record](assets/capability-record.template.json) for this discovery. Read [Rendering routes and tool adaptation](references/rendering-routes.md) when choosing a production method.

| Available route | Appropriate work |
| --- | --- |
| Generative video with image or reference conditioning | Animate verified reference artwork into short shots, then review identity, motion, and continuity. |
| 2D drawing, rigging, or compositing system | Produce controlled poses, layer animation, timing, camera moves, and effects from suitable source assets. |
| 3D scene renderer | Build or use rigs, cameras, materials, lighting, and animation curves; render previews before final passes. |
| Editor with still images only | Produce a labeled motion-board or limited-motion treatment when that matches the user's brief. |
| No usable animation or rendering tool | Produce a complete shot package and state that clip rendering is blocked by the missing capability. |

Do not present moving stills as completed character animation or silently substitute them for the requested style. Do not claim an unavailable model, seed, control, API, login, or render job exists.

Use the existing authorized budget. Before starting new paid work beyond that scope, surface the specific cost or access decision. Never turn a missing tool into a claim that a film has been generated.

## Plan the performance

1. Define the shot's intention and emotional change in observable actions.
2. Break the action into anticipation, main action, contact or accent, follow-through, settling, and reaction where appropriate.
3. Choose clear key poses and readable silhouettes. Preserve anatomy, relative scale, prop grip, balance, and weight appropriate to the visual style.
4. Define timing and spacing separately: when key events happen and how motion accelerates or decelerates between them.
5. Plan gaze, blinks, facial changes, gestures, and body motion as a coherent performance. Avoid random movement that distracts from the story beat.
6. Keep camera motion separate from subject motion. Specify the start composition, path, reveal or emphasis, and end composition.
7. Plan start and end states for edit continuity. Allow motivated stillness; do not fill every frame with motion.

For a stylized or limited-animation brief, use intentional holds, stepped poses, or selective motion. Keep the deliverable frame rate distinct from the rate at which drawings or poses change.

Read [Shot review and repair](references/shot-review-and-repair.md) when evaluating physical interaction, continuity, performance, and generation failures.

## Build a tool-neutral shot recipe

Copy [the shot recipe template](assets/shot-recipe.template.json) into the project. Include:

- Shot purpose, reference asset IDs and versions, and the approved visual style.
- Named subjects, spatial relationships, costume, prop state, environment, and lighting.
- One coherent action with timed beats and an explicit ending.
- Camera framing and movement, separately from subject movement.
- Duration, aspect ratio, frame rate intent, and source handle requirements.
- Dialogue version, emotional delivery, lip-sync needs, and native-audio treatment.
- Required constraints, likely failure modes, and review criteria.

Translate this recipe into only the parameters the selected tool supports. Put exclusions in a negative-prompt field only when one exists; otherwise express necessary constraints in supported instructions or use a more controllable route.

Attach reference images, first/last frames, pose controls, masks, or scene assets through the tool's real supported mechanism. Repeating a character name or seed does not guarantee identity consistency.

For a long action that exceeds a tool's limits, split it at meaningful editorial or motion boundaries. Preserve continuity at the handoff and update the shot plan with the director instead of silently shortening the scene.

## Produce a small representative sample

For a new style, rig, character, or tool, use a representative short shot to resolve concrete production risks before launching a large batch.

Choose a sample containing the hardest relevant requirement: face consistency, dialogue, hands, contact, unusual proportions, camera motion, or a crowded scene. Reuse it in the film when it meets the brief.

Inspect the sample and retain its exact inputs and settings. Adjust the workflow based on observed results. Do not keep sampling after the relevant risk has been resolved.

## Generate or render takes

1. Save each job's shot ID, take ID, input versions, actual settings, tool/version, start time, and job identifier when returned.
2. Submit using the verified tool contract. For asynchronous tools, resume the existing job rather than resubmitting merely because a call has not finished.
3. Record uncertainty when a job's outcome is unknown. Inspect its status or output before retrying to avoid duplicate work or charges.
4. Save actual returned media under a new take version. Preserve originals; create normalized or repaired files as separate derivatives.
5. Inspect the clip with an available media probe and playback tool. Record measured dimensions, duration, frame rate behavior, audio streams, and frame count when available.
6. Review the complete clip and important frames. Check more than the first and last image.
7. Classify defects, repair the smallest affected scope, and retain a useful failed take when it helps diagnosis or editorial alternatives.
8. Update the shot sidecar with actual paths, observed metadata, review findings, and the next action.

If rendering a 2D or 3D scene, verify the local tool version and supported API before scripting. Save editable scene or project files, imported asset references, render settings, caches where needed, and output frame ranges. Render a preview before a costly final sequence.

For long films, run manageable sequence batches and checkpoint after each batch. Recheck shared character and lighting consistency at sequence boundaries. Resume from completed takes instead of regenerating them.

## Conform duration and source selection

Use integer frames at the project rate. Treat a selected source interval as `[source_in_frame, source_in_frame + duration_frames)` in a conformed constant-rate take.

The take must contain enough frames for the selected interval. For `handles_frames` with head and tail reserves, require `source_in_frame >= head` and `source_in_frame + duration_frames + tail <= frame_count`.

Incoming transition overlaps are part of the edit ledger; each shot duration already includes its overlapping frames. Unused source handles are not film runtime.

If a tool outputs a different rate or variable frame rate, preserve the original and create a documented conformed derivative before claiming frame-exact selection. Record whether frames were dropped, duplicated, interpolated, or retimed, and inspect resulting motion and synchronization.

Never silently speed up dialogue or physical action to force a duration. Prefer a better take, an intentional trim, a motivated hold, a new coverage shot, or a timing revision within the existing brief.

For motion interpolation or optical-flow repair, review occlusions, hands, faces, fast motion, and contact points. Label synthetic intermediate frames when that matters to provenance or delivery requirements.

## Coordinate dialogue and sound

Use the selected dialogue version for mouth timing. Keep per-speaker assignments, pronunciation, emotion, and performance cadence aligned with the sound plan.

Use lip-sync controls only if the available tool supports them. Preserve consonant closures and pauses where perceptually important, and inspect the complete speaking shot at normal speed.

For tools that produce native audio, explicitly choose `retain`, `replace`, `mute`, or `separate`. Avoid doubled speech or music when the editor adds stems. Do not replace the approved performance unintentionally.

Send timing changes, new vocalizations, contact accents, or sound dependencies to **Muse Sound Director** and **Muse Film Editor** using shot and cue IDs.

## Review, retry, and select

Classify a failed take as identity, anatomy/contact, motion, staging/camera, continuity, style/lighting, timing, audio/lip-sync, or technical output. Change a specific causal input rather than adding an unstructured list of adjectives.

Use the project's retry limit. If none is set, adopt a small documented limit within the current authorized task; avoid unlimited generation loops. After repeated failure, choose a more controllable route, simplify staging without losing the beat, or surface the concrete blocker.

Set `generated` only after actual media exists. Set `reviewed` after inspection. Use `needs_revision` for a known defect and `locked` only when the project lock criteria are satisfied. Do not equate agent review with user approval.

Select a take by ID and store its actual `path`, measured conformed `frame_count`, and `source_in_frame`. Keep the same complete record in both `selected_take` and the shot's `takes` list. Keep unavailable metadata null until verified; obtain it before promising frame-exact delivery.

## Handoff and completion

Deliver selected clips, source handles where available, shot recipes, editable scene files when produced, reference/input versions, observed metadata, review notes, and remaining dependencies.

Use the standard handoff fields: `role`, `source_versions`, `affected_ids`, `artifacts`, `proposed_manifest_updates`, `checks`, `open_issues`, and `next_actions`. Identify real artifact paths or leave them null with an explicit reason.

Tell the editor which audio streams to retain or remove, where transitions may occur, and whether a take requires color, scale, rate, or timing conformance. Mark unfinished shots explicitly.

Call a shot complete only when its selected take satisfies actual duration, visual, performance, continuity, and technical requirements. Call a batch complete only when every requested shot is accounted for. Never describe an unrendered recipe as an animated film.
