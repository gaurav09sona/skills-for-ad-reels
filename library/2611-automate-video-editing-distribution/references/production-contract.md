# Production contract

## Contents

- [Deliverables](#deliverables)
- [Edit gate](#edit-gate)
- [Default edit direction](#default-edit-direction)
- [Multicam synchronization](#multicam-synchronization)
- [Editorial rules](#editorial-rules)
- [Default Short graphics](#default-short-graphics)
- [Karaoke captions](#karaoke-captions)
- [Metadata](#metadata)
- [Default schedule](#default-schedule)
- [YouTube pre-drop gate](#youtube-pre-drop-gate)

## Deliverables

| Deliverable | Count | Duration | Frame | Captions |
|---|---:|---:|---|---|
| Long form | 1 | user target, otherwise the shortest complete story | preserve the approved source frame | optional unless requested |
| YouTube Short | 10 | 58.0-60.0 s each | 1080x1920, source fit without crop over a restrained blurred duplicate background | burned-in ASS karaoke |

Every Short must have H.264 video, AAC audio, `yuv420p`, square pixels, and fast-start MP4 metadata. Reject silent output, clipped dialogue, stretched frames, crop, blank video, missing captions, or unreadable captions.

## Edit gate

- For multicam, require successful Prep synchronization and explicit user sync approval before project creation.
- When `syncReviewRequired=true`, require `syncReviewComplete=true` before `start_analysis`; when `syncMethod='manual'`, also require `manualSyncComplete=true`. For one sequential camera track, require `syncReviewRequired=false`, `syncReviewComplete=null`, and a recorded reason instead. `start_analysis` must then complete project creation, analysis, and transcription successfully.
- Require explicit user direction plus applied defaults recorded in `job.json`.
- Require one coherent long-form outline and ten distinct viable Short angles before editing.
- Require the Selects `multicam` agent on both edit operations when `multicamEnabled=true`.
- Require a complete `exportPlan` that maps every exact draft ID, expected duration in frames, normalized transcript hash, and 10%/50%/90% preview evidence to one unique expected filename and absolute path before user review: `long-form.mp4` and `short-01.mp4` through `short-10.mp4` inside `jobDirectory`.
- Require the user to review every completed draft and manually export each video to its exact `exportPlan` path before post-production.
- Require `draftReviewComplete=true`, `manualExportsComplete=true`, and one `exportReceipt` per reviewed draft containing the exact draft ID, path, user-confirmed mapping, duration check, representative-frame check, fingerprint, and confirmation time before FFmpeg, captions, or upload.
- Require the user to drag and drop the eleven validated final outputs into the open YouTube Studio upload surface. Require `youtubeDropComplete=true` and visible one-to-one filename reconciliation before metadata entry or scheduling.
- Require `jobDirectory` to be a canonical absolute path with no symlinked component. Every final render must be a direct child of that directory; reject symlinked job, parent, or output paths.
- Reject missing, corrupt, unsupported, or ambiguous media rather than silently excluding it.

## Default edit direction

Apply these defaults only to fields the user did not specify. Explicit user direction wins.

- Assume the viewer has not seen the raw recording and needs enough context to understand the subject.
- Default to accurate, engaging understanding of the source with no invented call to action.

### Long form

- Build the strongest coherent, self-contained story supported by the source.
- Open with the clearest high-interest premise or payoff, then provide necessary context, development, and a complete conclusion.
- Prioritize substantive, intelligible, emotionally or visually engaging material while preserving the speaker's meaning and factual nuance.
- Remove setup chatter, technical checks, dead air, false starts, repeated explanations, and off-topic tangents.
- Do not invent claims, connective facts, or a call to action. When no duration is supplied, make the shortest cut that still preserves the complete story.

### Shorts

- Select ten distinct, strongest standalone ideas from across the source.
- Give each Short a self-contained hook in the first 2 seconds, enough context to understand it, and a complete payoff rather than an unresolved teaser.
- Prefer clear insights, useful explanations, surprising facts, strong opinions, memorable anecdotes, or genuine reactions that work without the long-form video.
- Keep one primary idea per Short, target 60 seconds, and never reuse the same primary moment or require another Short for context.

## Multicam synchronization

- In Selects Prep, place one parallel track per camera angle. Run and await automatic sync only with valid overlapping timecode or shared audible audio, then verify both workflow results and `list_prep_timeline`.
- When neither automatic method is safe, ask the user to align the tracks manually in Selects Prep and confirm only that the action is finished, then stop and verify expected clip placement and offsets with `list_prep_timeline`.
- After timeline verification, ask the user to review beginning, middle, and end playback of every multicam result, including manual sync. This is a separate approval gate; do not call `start_analysis` until the user explicitly approves it.
- Enable multicam only when the created project contains at least two user-approved synchronized, usable video angles; otherwise use single-camera editing and record why.
- Add the context-free Selects `multicam` agent to both the long-form and Shorts `create_draft` plans. Use its recommended automatic camera switching without manual shot instructions.
- Verify representative start, middle, and end selections by comparing `capture_camera_angles` with `capture_preview`. Reject black frames, missing angles, unusable shots, or switches that obscure the speaker or essential on-screen evidence.
- If a multicam-eligible project cannot complete or validate the multicam pass, fix or re-run it before user review; do not silently deliver it as multicam.

## Editorial rules

- Make the long-form edit serve the explicit direction plus applied defaults rather than a fixed duration template.
- Open each Short with a self-contained hook in the first 2 seconds.
- Keep one clear idea per Short.
- Preserve sentence boundaries unless a deliberate jump cut remains intelligible.
- Do not reuse the same primary moment across Shorts.
- Compare normalized 5-word transcript shingles. Any pair with Jaccard similarity above 0.45 requires review and usually a re-cut.
- Do not pad with silence, repeated footage, or speed changes merely to reach duration.

## Default Short graphics

- Use the centered uncropped landscape video over its blurred duplicate background, plus karaoke captions.
- Do not add persistent titles, waveforms, callouts, or other motion graphics unless the user explicitly requests them for that job.

## Karaoke captions

- Use edited-timeline word timing from Selects, never source-media timing.
- Read the exact numeric FPS from each edited sequence and verify the corresponding export rate matches within 0.01 fps. Never assume 30 fps.
- Render every word white by default. Highlight only the word currently being spoken in yellow, with a thick black outline; completed words return to white.
- Place captions centered in the lower blurred-background area with a 290 px bottom margin on a 1080x1920 canvas.
- Use a 96 px bold caption style. Keep each single-line cue to at most four words, 20 visible characters, or 3.5 seconds. Start a new cue after punctuation or a pause over 0.65 seconds.
- Quantize frame boundaries to ASS centiseconds and coalesce colliding active states only within the same complete cue so every emitted event has positive, non-overlapping duration without extending the final caption endpoint beyond one centisecond of the source timing. Reject collisions across cue boundaries or timing density that cannot preserve a complete cue in one centisecond. Neutralize input backslashes and braces before inserting text so `\N`, `\n`, `\h`, and override tags cannot break the single-line cue contract.
- Inspect the first cue, a middle cue, and the last cue. Confirm the word highlight advances in sync with speech.

## Metadata

- Title: state the edit's actual subject and hook naturally within YouTube's visible title limit.
- Description: summarize the actual edit, link the long-form video from each Short when available, then add a small set of relevant hashtags.
- Tags: use close content variants only; avoid keyword stuffing.
- Thumbnail/frame: choose a sharp, representative frame with a readable subject. Do not make claims absent from the edit.

## Default schedule

1. Read the YouTube channel timezone and viewer-activity data in Studio with visible browser control.
2. Start on the next full channel-local calendar day that has two available publishing slots.
3. Pick the two strongest non-adjacent viewer-activity slots, at least six hours apart. When Studio lacks enough data, use 10:00 and 18:00 channel-local time.
4. Schedule exactly two Shorts per day for five consecutive dates.
5. Schedule the long-form video once, two hours before the first Short. It does not count toward the two-Short daily quota.
6. Use scheduled public visibility and record daylight-saving offsets in `upload-manifest.json`.

## YouTube pre-drop gate

Do not open a new YouTube upload or ask the user to drag and drop files until all of these are true:

- `long-form.mp4` and `short-01-final.mp4` through `short-10-final.mp4` exist at the exact final paths recorded in `job.json`;
- all user-reviewed manual exports exist at the eleven unique `exportPlan` paths and have evidence-backed `exportReceipt` records that reconcile one-to-one with every exact Selects draft ID;
- file count, duration, resolution, codec, audio, and caption checks pass;
- visual spot checks pass;
- duplicate-content review passes;
- grounded metadata exists for all eleven files;
- the intended YouTube channel is visibly confirmed with the active browser-control integration;
- the complete five-day schedule has no duplicate time or filename;
- `upload-manifest.json` and YouTube Studio show no prior upload of the same output.

After the gate passes, visible browser control may open and inspect the YouTube Studio upload surface but must never activate a file picker or choose, drag, or drop local files. Show the user the eleven exact absolute output paths from `job.json` and ask them to drag and drop only those files. Stop until the user confirms all eleven filenames are visible as upload entries. Then use the active browser-control integration to require exactly one visible entry per expected filename, record `youtubeDropComplete=true`, and continue to metadata and scheduling. For any retry that requires local file selection, repeat this gate for only the exact affected path or paths.
