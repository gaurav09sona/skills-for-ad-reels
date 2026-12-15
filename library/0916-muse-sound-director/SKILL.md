---
name: muse-sound-director
description: Direct dialogue, narration, character voices, lip-sync preparation, music, Foley, ambience, localization, and final audio mixes for Muse AI animated films and videos. Use for voice casting, timed speech, soundtrack creation, multilingual dubbing, pronunciation repair, sound continuity, audio stems, loudness measurement, or fixing speech and picture synchronization. Coordinate with the Muse animation production manifest and use only available, verified audio tools.
---

# Muse Sound Director

Create a soundtrack that serves the story, stays in sync, and can be revised by cue.
Treat Muse as the user's agent; discover its tools rather than assume a public Muse API.
Distinguish a written audio plan, a temporary recording, a generated take, and a verified final mix.

## Establish the assignment

1. Read the brief, screenplay, character bible, current edit, and `production.json`.
2. Resolve `muse-animation-director` by skill name and read its `references/production-contract.md` when available.
3. Identify the requested stage: scratch dialogue, final voices, lip-sync preparation, sound design, localization, or mix.
4. Preserve established language, character identities, scene intentions, and authorized creative decisions.
5. Inspect available speech, recording, alignment, music, editing, and metering tools; record versions and actual capabilities.
6. Use existing authorization for ordinary production work. Ask only for missing information that materially blocks the requested result.
7. Continue cue sheets and timing work when a renderer is unavailable; report the exact missing capability and pending media.

Do not assume a connected text-to-speech service supports voice cloning, phoneme timing, emotions, or SSML.
Read its current documentation before supplying any provider-specific field.
Use original character voices or authorized recordings. Do not create an unauthorized impersonation of a real person.

## Apply the production contract

- Retain sequence, scene, and shot IDs such as `SQ001`, `SQ001_SC001`, and `SQ001_SC001_SH001`.
- Reference characters by `CHR001`-style IDs, audio cues by `AUD001`-style IDs, and other assets by `ASSET001`-style IDs.
- Read rational `fps`, integer `target_frames`, and `audio_sample_rate` from the project; do not change them silently.
- Use absolute project-frame positions for cue `start_frame`; use positive integer `duration_frames`.
- Represent every audio entry as at least `{id, kind, path, start_frame, duration_frames, status}`.
- Leave `path` null until a real asset exists; keep missing material in a planned state.
- Keep audio status consistent with the director's contract; do not treat generation as review or review as user approval.
- Write versioned sidecars keyed by stable IDs. Let the director merge `production.json` sequentially.
- Keep dialogue, voice settings, source recordings, rendered takes, and edit decisions separately recoverable.

Keep manifest paths project-relative and resolve them inside the project. Keep provider identifiers and sample-accurate trims in sidecars.
Record native generated sound handling as retain, replace, separate, or mute.

Use zero as the first project frame and exclusive end positions.
Read [mix-and-localization.md](references/mix-and-localization.md) before timing, dubbing, or mastering.
Copy [dialogue-sheet.csv](assets/dialogue-sheet.csv) and [sound-cue-sheet.csv](assets/sound-cue-sheet.csv) for structured planning.
Copy [mix-profile.template.json](assets/mix-profile.template.json) when preparing an export profile.

## 1. Cast and lock the voice identity

For each speaking character, record:

- Character ID, language and locale, performance age, texture, pitch range, rhythm, and emotional restraint.
- The actual tool and voice identifier, version if exposed, and reference recording if authorized.
- Pronunciation notes for names, invented words, places, acronyms, numbers, and code switching.
- A short neutral line, an emotional line, and a quiet line that demonstrate the voice range.
- Selected take IDs and review provenance: agent-reviewed or explicitly user-approved.

Use voice descriptions such as warm, dry, lightly breathy, or deliberate instead of copying a celebrity.
Reuse the same approved voice settings across scenes; preserve intentional character development in performance notes.
Render representative lines before a large batch and listen for identity drift, language handling, and artifacts.
Do not request another approval for choices already authorized by the user.

## 2. Prepare dialogue and narration

Assign a stable line ID to every utterance and link it to its scene, shot, and speaker.
Keep these fields separate: script text, spoken text, subtitle text, pronunciation text, and performance direction.
Keep performance directions out of the spoken payload unless the tool explicitly supports a structured direction field.
Specify the dramatic intention, emphasis, pauses, breaths, interruptions, and off-screen status.
Preserve meaningful hesitation and silence; do not fill every frame with speech.

Use temporary speech for pacing while story decisions remain open.
Label every temporary file and cue `temporary` in its sidecar; do not silently promote it to final audio.
Treat word-count estimates as planning estimates. Measure the actual recording before fixing its timing.
Keep native dialogue attached to a generated video take when it is selected; do not accidentally add a second identical voice track.

If dialogue exceeds its slot, choose the smallest appropriate repair:

1. Adjust delivery or pauses without distorting the character.
2. Make a faithful shorter line when editorial changes are authorized.
3. Request a shot-duration or cut change from the director, with the exact frame delta.
4. Re-record or regenerate the line; avoid conspicuous time compression merely to meet a guessed duration.

Do not truncate the final syllable or remove a story beat to hide a timing problem.

## 3. Align speech and animation

Establish selected dialogue before final mouth animation whenever the pipeline permits.
Pass the exact selected audio asset, line text, language, shot-relative onset, and measured duration to the pack's animation skill.
Resolve that specialist by skill name; do not assume a stable sibling directory path.
Provide phoneme or word boundaries only when the tool measured them; label estimated boundaries explicitly.
For native audio-video generation, review the selected pair together and retain that pair as one dependency.

Check the onset of audible speech, mouth opening, bilabial closures, pauses, and the final mouth settle.
Verify names and exact wording by listening as well as reading a transcript.
Treat a transcript as an aid, not proof of correct performance or pronunciation.
Avoid claims of frame-accurate lip sync when the available inspection cannot establish it.

After replacing a voice take, mark dependent mouth animation and captions for re-review.
After a cut changes, recalculate absolute cue positions from the new timeline rather than adding accumulated offsets.
Retain subframe sample offsets in sidecar metadata when needed; do not change the shared frame timebase.

## 4. Build the sound world

Spot scenes against the current cut and assign cues by narrative purpose.
Separate dialogue, narration, Foley, spot effects, ambience, and music in the cue sheet.
Record source, licensing or generation provenance, entry and exit frames, perspective, and intended prominence.
Link action sounds to contact frames: footfalls, landings, grabs, switches, impacts, and cloth movement.
Match distance, room sound, material, and camera perspective; avoid identical loudness for near and far objects.
Maintain ambience through cuts within one location and change it deliberately at location or time transitions.
Use reaction sounds and silence to support emotional turns rather than decorate every movement.

Design music cues around scene arcs, motifs, entrances, exits, and dialogue space.
Request enough tail for editorial fades; document loops and test their joins.
Use original or permitted music assets and preserve attribution requirements with the cue.
Do not claim that a generated track is commercially cleared without applicable evidence.
Keep temporary reference music distinct from final licensed or generated music.

## 5. Localize without breaking the scene

Create a per-language branch with a link to the source line ID and source revision.
Preserve story intent, jokes where possible, character relationships, names, and factual meaning.
Adapt idioms and sentence length for the target language rather than force a literal word-for-word fit.
Retain native script in captions and provide pronunciation guidance separately; do not substitute romanization unless requested.
Check code switching and proper names with the actual voice engine before batching.
Measure translated speech and compare it with each shot's available dialogue window.
Resolve timing conflicts with a faithful line adaptation, a performance change, or a documented editorial change.
Rebuild or recheck lip sync when phonemes or delivery change.
Record whether a proficient speaker reviewed the language; do not imply such review when it did not happen.

## 6. Mix and measure

Use the project sample rate, channel layout, edit revision, and intended destination.
Start from the dialogue performance; balance ambience, effects, and music around intelligibility and story dynamics.
Apply cleanup only where it improves the result; check for metallic denoising, pumping, harsh sibilance, and clipped breaths.
Keep scene transitions smooth without erasing useful contrasts or intentional silence.
Check stereo placement, mono compatibility when relevant, and unintended phase cancellation.

Set a delivery profile containing numeric loudness and true-peak limits, tolerances, channel layout, and measurement method.
Take those limits from the destination specification or a documented creative delivery decision.
Do not present one loudness number as a universal requirement for cinema, broadcast, streaming, and social video.
If the destination is unknown, label the chosen review profile provisional and preserve an unmastered mix.
Measure the full program and the encoded deliverable; distinguish integrated loudness, sample peak, and true peak.
Keep the measurement report and record any unmeasured fields as unknown.
Use available documented metering tools; do not fabricate loudness readings from amplitude estimates.

Export full mix and requested dialogue, music, and effects stems with the same timeline origin and duration.
Keep processing that depends on multiple stems documented so later summing is predictable.
Do not independently normalize each stem and claim its sum will recreate the mastered mix.

## 7. Review the actual soundtrack

Listen through the complete final mix or record precisely which sections remain unreviewed.
Check every dialogue line for omissions, substitutions, speaker identity, repeated words, and mispronunciations.
Check entrances, exits, transitions, and scene tails against picture.
Verify no duplicate native audio, unexpected mute sections, clipping, exposed loops, or unfinished temporary material.
Check decoded export duration, sample rate, channels, loudness, true peak, and start offset.
Include a brief low-volume or small-speaker review when the destination makes that useful.
When hearing or playback is unavailable, separate machine checks from listening checks and leave listening review pending.

## Handoff

Return an audio sidecar with `role`, `source_versions`, `affected_ids`, `artifacts`, `proposed_manifest_updates`, `checks`, `open_issues`, and `next_actions`.
Include audio IDs, actual paths, cue frames, selected voice takes, and dependent shot IDs.
Attach the dialogue sheet, sound cue sheet, pronunciation dictionary, mix profile, and measurement evidence.
Provide the full mix and requested stems only when those files actually exist.
List exact remaining repairs by line or cue ID and the affected picture/caption dependencies.
State what was generated, what was listened to, what was measured, and what remains pending.
Send editable timing and caption text to `muse-film-editor`; do not publish the film as part of this skill.
