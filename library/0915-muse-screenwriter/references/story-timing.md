# Story and timing reference

## Format choices

| Format | Organize around | Preserve during expansion |
| --- | --- | --- |
| Short narrative | One central change, surprise, or emotional turn | A clear setup, readable action, and payoff |
| Full film | Sequences that escalate and transform the situation | Character arcs, story causality, tonal rhythm, and meaningful resolution |
| Episode | An episode promise within continuing series canon | Returning character behavior, episode closure, and deliberate longer arcs |
| Explainer | A viewer question and successive answers | Accuracy, comprehension time, and useful visual examples |
| Advertisement | One audience need and a concrete message | Product accuracy, readable claims, and requested call to action |
| Music film | Musical structure, motifs, and visual development | Beat alignment, evolving imagery, and the intended relationship to lyrics |

Treat these as drafting choices, not mandatory formulas. Follow the user's structure when intentional.

## Scene card

Use one scene card per stable scene ID:

```text
Scene: SQ001_SC001
Purpose: What changes because this scene happens?
Entry state: Who is where, with what information and objects?
Objective: What is the focal character trying to do now?
Obstacle: What resists the action?
Beats: Observable attempts and responses, in order.
Turn: What changes the situation or meaning?
Exit state: New information, location, possession, or emotion.
Estimated frames: Integer budget at the project frame rate.
Production dependencies: Characters, locations, props, effects, voice.
```

Cut or combine a scene if it repeats another scene's dramatic function without useful escalation. Keep a quiet scene when its recovery, relationship, or comprehension function is intentional.

## Dialogue timing method

1. Separate voiced text from action and performance annotations.
2. Estimate a provisional delivery for planning; record that it is an estimate.
3. Read or generate an authorized scratch performance when tools are available.
4. Measure the actual recording, including pauses and breaths.
5. Assign integer frames at the project frame rate.
6. Add any visual lead-in, reaction, and transition requirements.
7. Reconcile the scene and film budgets after the performance changes.

Avoid treating a fixed words-per-minute value as evidence of final runtime. Speaker, language, age portrayal, emotion, singing, and dramatic intention change delivery.

For overlapping dialogue, distinguish separate tracks and their onset times. Do not sum overlapping speech durations as though they were consecutive. Mark overlaps that obscure an essential line for revision.

## Timing ledger

Maintain a ledger with `scene_id`, `estimated_frames`, `timing_basis`, `script_version`, and `notes`.

Use `timing_basis` values such as `writing_estimate`, `read_aloud`, `scratch_recording`, and `animatic`. The label describes evidence; it does not imply user approval.

At 24/1 fps, a 60-second target contains 1,440 frames. At 24000/1001 fps, a requested wall-clock duration may not correspond to an integer number of frames: choose the nearest frame count and report the resulting exact duration when precision matters.

When allocating a total, calculate integer scene budgets and assign any rounding remainder deliberately. Do not allow independent rounding to accumulate across hundreds of scenes.

## Visual beat design

State the visible action before its emotional interpretation. For example, write “She slides the untouched cup toward him, then looks away” rather than only “She feels guilty.”

Use contrast in scale, speed, stillness, attention, and sound to guide the viewer. Avoid making every moment equally fast, loud, or visually dense.

For physical comedy, preserve the chain: establish a rule or expectation, build anticipation, deliver a clear reversal, and show the consequence. Give the viewer time to register the important object before the gag depends on it.

For action, track geography and objective. A more elaborate movement is useful only if it improves the scene's stakes, clarity, character, or spectacle within the chosen production method.

## Source and factual material

Distinguish user-provided fictional premises from verifiable claims. For educational, historical, medical, legal, or product content, route factual verification to appropriate primary sources before locking claims.

When adapting provided material, preserve named constraints and intended attribution. Record deliberate departures so the user can assess them. Do not assume a title alone provides the full source text.

## Revision dependencies

| Change | Review downstream |
| --- | --- |
| Dialogue wording or language | Voice takes, timing, lip sync, captions, mix |
| Character presence or costume | Visual bible, boards, animation, continuity |
| Location, weather, or time of day | Environment design, lighting, boards, ambient sound |
| Object possession or action | Story state, poses, contact animation, later scenes |
| Scene order or duration | Animatic, edit, music timing, transitions, captions |
| Theme or ending | Earlier setups, arc progression, pacing, final payoff |

Review the actual dependency, not merely the filename or version number. Preserve unaffected assets.

## Story-state records

Use character records with `id`, `version`, `goal`, `known_facts`, `relationships`, and `state_by_scene`. Record audience knowledge separately when it differs from character knowledge. Use scene records with `id`, `version`, `sequence_id`, `location_id`, `character_ids`, `estimated_frames`, `timing_basis`, `entry_state`, `exit_state`, and `script_path`.

Use `setups_and_payoffs` records containing `id`, `setup_scene_id`, `payoff_scene_id`, and `status`. Record a deliberately unresolved setup as an intentional choice rather than silently marking it fulfilled. Treat these as role-sidecar fields; the director maps selected information into the shared manifest.
