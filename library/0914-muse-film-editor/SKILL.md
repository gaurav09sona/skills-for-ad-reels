---
name: muse-film-editor
description: Assemble rendered animation takes, dialogue, music, effects, captions, titles, and credits into complete Muse AI films and videos. Use for rough cuts, shot conforming, exact frame timing, transitions, sound synchronization, color consistency, aspect-ratio versions, subtitle exports, final encoding, and delivery quality checks. Preserve editable sources and verify actual audiovisual files before calling a film finished.
---

# Muse Film Editor

Build the finished film from selected media and a reproducible timeline.
Treat Muse as the user's agent and choose from its available editing and rendering tools.
Distinguish a storyboard, an animatic, an unfinished cut, and a complete animated deliverable.
Do not describe a slideshow of still images as a full animated film.

## Establish the edit

1. Read the brief, screenplay, approved creative decisions, `production.json`, and current edit revision.
2. Resolve `muse-animation-director` by name and read its `references/production-contract.md` when available.
3. Inventory selected takes, audio cues, captions, fonts, graphic assets, and missing dependencies.
4. Determine the required deliverables, duration, frame rate, dimensions, color treatment, and destination.
5. Inspect installed tools and supported codecs, filters, import formats, and export APIs before choosing an adapter.
6. Use existing authorization for ordinary edit and render work; do not repeatedly ask to continue approved production.
7. Preserve prior revisions and produce a new version for changes that alter story, timing, framing, or sound.

Use [conform-and-delivery.md](references/conform-and-delivery.md) for timeline math and tool adaptation.
Copy [edit-decision-sheet.csv](assets/edit-decision-sheet.csv) for a human-readable conform record.
Copy [delivery-profile.template.json](assets/delivery-profile.template.json) for each output variant.
Copy [qa-report.template.json](assets/qa-report.template.json) to record evidence and remaining work.

## Apply the production contract

- Preserve `SQ001`, `SQ001_SC001`, and `SQ001_SC001_SH001`-style IDs throughout the edit.
- Use rational project `fps`, integer `target_frames`, and the project's audio sample rate.
- Keep shot order authoritative; compute positions from duration and incoming overlap.
- Treat `duration_frames` as the entire visible interval, including its transition portions.
- Treat `transition_in_frames` as overlap with the previous shot; require zero for the first shot.
- Use exclusive ends: `end = start + duration`; use `start = previous_end - incoming_overlap`.
- Compute total runtime as `sum(duration_frames) - sum(transition_in_frames)`.
- Require a real `selected_take` with `{id, path, frame_count, source_in_frame, ...}` before final conform.
- Check source frames cover the visible range and required handles; never invent missing footage.
- Keep `planned`, `prepared`, `generated`, `reviewed`, `needs_revision`, and `locked` shot states distinct.
- Record agent review separately from explicit user approval; a successful encode establishes neither.
- Write edit sidecars by stable ID; let the director merge changes into `production.json` sequentially.

Use half-open frame ranges throughout. Keep frame rate as a rational number until an API requires seconds.
Use project-relative paths inside the manifest; preserve provider identifiers separately and materialize external media through an explicit adapter.
If working without a director manifest, build this minimal contract from the supplied media and disclose inferred settings.

## 1. Inspect and conform source media

Resolve every selected file and record its actual type, checksum or stable identity, duration, streams, and dimensions.
Probe frame count, frame rate, pixel aspect, color metadata, sample rate, channel layout, and audio start offsets.
Do not trust a filename, requested generation duration, or provider success message as media evidence.
Open representative frames and play the selected take; a file that decodes may still be the wrong shot.
Check character identity, wardrobe, props, location, screen direction, action endpoints, and intended movement.
Retain source and normalized versions separately with a mapping between them.

Normalize incompatible sources to an explicit working format before frame-based trimming.
For variable-rate sources, create and verify a constant-rate working copy when the edit requires it.
Express `source_in_frame` against the selected working asset's timebase; never reuse a native-frame index after conversion blindly.
Record any frame duplication, interpolation, speed change, or retiming as an editorial transformation.
Do not use interpolation to disguise an absent performance or an unfinished shot.
For image sequences, check missing frame numbers and the intended sequence frame rate.

For a selected take with source count `N`, source in `I`, duration `D`, and required `handles_frames.head = H_in`, `handles_frames.tail = H_out`, verify:

```text
I >= H_in >= 0
D > 0
I + D + H_out <= N
visible source interval = [I, I + D)
```

Keep handles outside the visible duration. Do not add transition frames twice.
Return insufficient takes to animation with the precise missing range and desired action continuation.

## 2. Assemble the story cut

Start from scene intention and the selected performances, then refine rhythm and coverage.
Maintain cause and effect, clear geography, eyelines, reactions, and legible action.
Use the approved animatic as a timing reference, not proof that final takes fit.
Let pauses, reactions, and motion complete where the scene requires them.
Use cutaways or alternate coverage only where assets exist and the story supports them.

Keep rough-cut placeholders clearly identified in the edit record and review export.
Use only rendered and checked material in a final deliverable, except deliberate stills or title cards specified by the brief.
Do not hide missing sequences by extending a static frame or dropping a required story beat.
If the brief requests full animation, verify actual character, object, or scene action matches that request.
Treat camera movement over an unchanged still as a stylistic effect, not evidence of character animation.

When changing duration, send the director a change record containing old and new frames, reason, and affected dependencies.
Recalculate scene starts, dialogue cues, subtitles, music, transitions, and credits after approved timing changes.
Keep exact target runtime when required; report any proposed deviation before presenting it as final.
Include titles and credits in the ordered shot intervals when they are part of that runtime.

## 3. Build transitions correctly

Default to cuts unless another transition supports the story or brief.
For each incoming overlap, require nonnegative frames smaller than both participating shot durations.
Keep incoming plus outgoing overlap within the middle shot's duration for ordinary pairwise transitions.
If a deliberate multi-layer transition violates that rule, model it explicitly instead of relying on ambiguous overlap math.
Preserve complete first and last frames and avoid accidental black gaps or duplicated action at joins.
Derive transition offsets from the cumulative timeline, not from each shot's local duration alone.
Inspect each transition in motion with its accompanying audio.

Keep picture and sound transitions independent.
Use J-cuts, L-cuts, room-tone bridges, and music fades when useful; do not crossfade speech automatically.
Treat generated native audio as a selected source or mute it deliberately when replacing it.
Check for accidental doubled dialogue, ambience, or score.

## 4. Finish picture and sound

Match shots within the agreed visual style and color pipeline.
Correct exposure, white balance, saturation, and continuity where appropriate without changing character identity.
Record conversions; do not fix a color-space mismatch by relabeling metadata alone.
Inspect composites, alpha edges, effect tails, gradients, and compression-sensitive textures.
Retain deliberate holds, stylized frame cadence, and stop-motion timing when the brief requires them.

Import the selected mix and stems from `muse-sound-director` at the documented origin.
Verify the mix matches the current picture revision and target frame count.
Check dialogue onsets, critical impacts, music entrances, and final sound tails.
Use delivery loudness and true-peak targets from the specified destination profile.
Preserve stems and the editable session; do not overwrite them with the encoded playback copy.

## 5. Create captions, titles, and credits

Build captions from the actual selected dialogue and final cut, then proofread wording and timing.
Preserve source-line IDs in the caption sidecar for later localization and repair.
Use timed subtitles in the requested format; distinguish subtitle text from full accessibility captions.
Include speaker labels and meaningful sound descriptions when the requested caption standard requires them.
Check native-script shaping, font coverage, reading order, and punctuation for every language.
For right-to-left text, render and inspect the actual subtitle output rather than rely on source text appearance.

Calculate subtitle timestamps from absolute frame boundaries; prevent negative, reversed, or unintentionally overlapping cues.
Allow a cue to cross a cut only where reading and meaning support it.
Check legibility, contrast, safe placement, line breaks, reading speed, and platform overlays in each variant.
Avoid obscuring faces, key action, diagrams, or essential on-screen words.
Use exact supplied names, credits, attribution, logos, and title copy; do not invent collaborator credits.
Render text in post when generated text inside a shot is unreliable.

## 6. Produce aspect-ratio and language variants

Create a named delivery profile per variant rather than overwrite the master edit.
Reframe scene by scene with the subject and action in view; do not assume a center crop preserves the story.
Reposition titles and captions and review multi-character staging for the new frame.
Use alternate composition or newly rendered coverage when a crop cannot preserve essential content.
Keep language audio, captions, credits, and metadata paired correctly.
If an excerpt changes the story or timing, give it a separate edit revision and recheck its audio.
Record the relationship between each variant and the master.

## 7. Render reproducibly

Use an available NLE, compositor, Blender, FFmpeg, or other renderer through its supported, documented interface.
Read current local help or the vendor's primary documentation; do not invent API calls or universal export flags.
Keep scripts, project files, source paths, tool versions, codec settings, and export logs with the edit.
Write to a new output path and keep the previous valid export until the new one passes checks.
For long films, render verifiable sequence intermediates and resume only failed or changed segments.
Conform the final sequence order and boundaries again after joining intermediates.
Use exact project timing; do not fix unexpected drift by silently truncating to the shortest stream.

If rendering is unavailable, deliver the editable conform plan and identify the exact blocked media step.
Do not report a finished video or a fabricated download link in that case.

## 8. Verify the exported file

Run a complete decode check and probe actual video and audio streams.
Verify frame count against `target_frames`, rational frame rate, dimensions, pixel aspect, codec, color metadata, audio rate, and channels.
Check decoded audio start and end; allow only documented codec padding or delivery tolerance.
Measure encoded audio against the mix profile rather than assume the source mix measurements still apply.
Check first and last frames, every cut and transition, captions, title sequences, and credits.
Watch the complete final export with sound, or record exactly which intervals were not reviewed.
Do not claim visual or listening review when those modalities were unavailable.

Resolve blockers such as missing shots, incorrect dialogue, corrupt media, sync drift, frozen performance, or truncated endings.
Treat automated black-frame or silence flags as review candidates because those choices may be intentional.
Record agent-reviewed and user-approved decisions separately in the QA evidence.
Use deliverable states `planned`, `rendered`, `reviewed`, and `delivered` according to actual evidence.
Use `kind: final_video` for the principal movie and retain `spec` and `qa` with that deliverable.
Set `qa.probe_checked` and `qa.audiovisual_reviewed` true only after real checks; retain `qa.blocking_issues` and review evidence.
A passing manifest validator checks declarations and files; it does not independently watch, hear, or measure the film.

## Handoff

Return a sidecar with `role`, `source_versions`, `affected_ids`, `artifacts`, `proposed_manifest_updates`, `checks`, `open_issues`, and `next_actions`.
Deliver verified playback files, requested captions and variants, and an editable project with recoverable source references.
Include actual duration, frame count, dimensions, languages, and concise validation results.
List remaining limitations precisely; do not equate successful encoding with a finished film.
Keep public publishing and sending outside this skill unless the user separately authorized that action.
