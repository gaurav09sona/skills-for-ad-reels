---
name: pat-premiere-editing
description: Build and apply Pat's personally approved Adobe Premiere editing procedures, one demonstrated capability at a time. Use for Pat's incremental Premiere skill training and edits using those approved procedures.
---

# Pat's Premiere editing

The intended outcome is to edit a folder of raw takes from start to finish the way Pat edits. An end-to-end native edit has now been executed and structurally/visually checked; the full edit awaits Pat’s editorial feedback.

For each capability:
1. Work out the native Premiere procedure with Pat, incorporating his explanation.
2. Execute it visibly on real footage and verify the actual result.
3. Record the exact successful procedure, evidence, limitations, and Pat's approval status.

Do not advance to another capability until Pat has approved the current demonstration. Distinguish observed UI labels, executed actions, agent-verified results, and user-approved capabilities. Prior Premiere notes can inform an experiment but do not count as approval in this training series.

Use native Premiere UI for these demonstrations. Observe current UI state after action batches and focus changes before issuing dependent actions. Derive coordinates from current screenshots and accessibility indices from current trees. Use a practice project copy for training edits to an existing project.

## Full-edit order

1. Locate the supplied media, inventory numbered files, and assemble a new sequence in numeric order; verify actual timeline order.
2. Complete native transcription. Run Pauses → Extract/Delete all repeatedly until a fresh search returns No results.
3. Read the full transcript and remove bad takes and unwanted repetition. Perform the **[waveform cleanup pass](references/waveform-cleanup.md)** across the entire timeline to catch pauses the transcript missed, especially within clips. Verify edited joins with dialogue and reread continuity.
4. Add talking-head framing, eased pushes, text, and contextual B-roll using the procedures below. Check framing, timing, and synchronization; save for review.

The waveform pass is required by Pat’s latest direction. Its shortcut workflow is user-taught and still awaits a live demonstration; the earlier full edit did not include it.

## Current capability

[End-to-end numbered OBS edit](references/end-to-end.md): new sequence `ASHER FULL EDIT - 0.0-1.45`, 55 sources assembled, 52 retained after retake selection, pause and full-transcript cleanup, and native talking-head text, push, tighter return, and B-roll. Saved duration 00:27:09:51. Read this reference for the assembly-order pitfall, native export recovery, final audit, and verification limits. Awaiting Pat’s review.

[B-roll download and overlay](references/b-roll.md): downloaded a NASA YouTube sample using yt-dlp with Chrome cookies, imported it, marked three seconds in Source, and overlaid V2 at 00:00:08:00–00:00:11:00 in `ASHER PRACTICE - PUSH AND TEXT`. Fill produced Scale 300% for 720p media in the 4K sequence. Boundary frames and duration verified; saved. Pat said “perfect” and advanced to the full edit.

[Word-by-word talking-head text](references/text-animations.md): actually demonstrated using native Text Animator on `CREATE WITH AI`, Bodoni 72 Book, white, word reveal with subtle rise and fade. See the executed continuation for all values. Pat said “good job” and advanced to B-roll.

[Smooth talking-head push-ins](references/push-ins.md): actually demonstrated in the same practice copy using Transform Scale 100→105%, eye-level anchor, and eased keyframes. See the executed continuation; Pat advanced to text and subsequently B-roll.

[Static talking-head jump cuts](references/jump-cuts.md): demonstrated in `ASHER PRACTICE - 0.3 JUMP CUTS` using a V2 adjustment layer, Transform Scale 105%, Position 1920,1108. Corrected inherited incoming Motion Scale 121% to the outgoing 100% baseline in the practice copy. Adjacent frames visually checked for eye height and headroom; saved. Pat approval pending. Keep timeline visible during the demo.

[Read the full transcript and remove bad takes](references/bad-takes.md): Pat authorized advancing to this step. Native text export provided the full transcript; exact-phrase search and single-result Extract/Delete removed six abandoned or stray fragments on the practice sequence. Final transcript reread completed; saved duration 00:01:27:12. Editorial approval is pending.

[First pass: remove transcript pauses](references/text-based-pauses.md): executed on `ASHER PRACTICE - 1.0-1.4 PAUSES`, a duplicate of the raw five-take assembly. Two Extract/Delete all passes yielded 25 → 16 → No results at the existing 0.01-second threshold. Duration changed from 00:02:48:32 to 00:01:36:01. Text filter restored and project saved. Pat's approval is pending; assembly shortcuts and fresh transcription were taught but not executed in this demonstration.

[Open a project and make one timeline cut](references/single-cut.md): demonstrated, then undone and saved at Pat's request. Pat subsequently authorized moving on to control exploration and a named test sequence.

[Accessibility and control map](references/accessibility-controls.md): read for current access coverage, sequence duplication procedure, panel/control locations, documentation, and unresolved limits. ASHER TEST - DO NOT EDIT was duplicated and saved; no new cuts made. Pat narrowed the scope to important controls, not every button. Native UI access recovered after a temporary timeout; see the control map for verified shortcuts and remaining limits. Do not treat documented meanings or exposed labels as executed tests.

## Self-contained finishing instructions

Start with [adjustment layers and Transform](references/jump-cuts.md#build-an-adjustment-layer-from-scratch), then [eased push-ins](references/push-ins.md#native-premiere-procedure) and [the executed native text animation](references/text-animations.md#executed-continuation-2026-09-11). These instructions must work from ordinary media and a new sequence; an existing practice project or external editing skill is not a prerequisite. Example settings and timecodes demonstrate the look, not fixed placements for every video.

## Locate controls across workspaces

Store the control name, containing panel, menu route, verified shortcut, and observable result. Do not store fixed pixel coordinates or transient accessibility indices as reusable locators. Workspaces, panel resizing, scrolling, zoom and selection change what is visible. Prefer a fresh named accessibility target or a verified focus shortcut; otherwise derive the click position from the current screenshot. After any action, verify the resulting panel/selection/value. An AX click that opens an unexpected menu is a targeting failure, not success; refresh and use a different verified route.

Keep learning focused on important editing controls and update the relevant reference during the work. Record exact tested behavior without claiming an exhaustive button audit.

## Latest test state

The latest result is `ASHER FULL EDIT - 0.0-1.45`; read references/end-to-end.md before continuing. The previous practice is `ASHER PRACTICE - PUSH AND TEXT`. This sequence also contains the actual push-in and text demonstrations. The original `ASHER TEST - DO NOT EDIT` is protected.

Read the latest continuation in references/accessibility-controls.md before operating Premiere. ASHER TEST opened successfully; D, S and V3 lock toggles were observed. Sequence Index toolbar is accessible but its row data is visual. Linked Selection restoration, source-patch and track-target toggles were subsequently verified; all tested toggles were restored. Insert/Overwrite/ripple effects and Index search/export remain untested. These findings are saved in the installed skill and an external-drive backup.
