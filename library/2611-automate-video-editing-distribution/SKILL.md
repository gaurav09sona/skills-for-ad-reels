---
name: automate-video-editing-distribution
description: "Check video-production dependencies up front, stage user-supplied local footage in Selects Prep, require the user to review completed multicam sync before project creation, then produce one long-form edit and ten distinct YouTube Shorts, pause for manual draft review and export, finish blurred-background vertical layouts and karaoke captions, and require the user to drag the final files into YouTube Studio before metadata and scheduling continue. Use for source-faithful automated repurposing with explicit sync, export, and YouTube file-drop checkpoints."
---

# Automate Video Editing and Distribution

Run the job from user-supplied source through verified YouTube scheduling. Never discover or download primary source media. For multicam jobs, pause after sync for the user to review alignment and approve project creation. Pause again after all drafts are ready for content review and manual **Export Video** actions. Never click **Export Video** for the user. After every export is finished, verify the files and complete blurred-background vertical layouts, karaoke captions, and rendering. In YouTube Studio, navigate to the upload surface, then require the user to drag and drop the eleven final files. Resume metadata and scheduling only after the user confirms the drop and all eleven upload entries are visibly reconciled.

## Load the contracts

- Read [references/setup.md](references/setup.md) before checking or changing the Selects desktop app, runtime browser control, or FFmpeg setup.
- Read [references/source-discovery.md](references/source-discovery.md) before ingesting user-supplied media and obtaining edit approval.
- Read [references/production-contract.md](references/production-contract.md) before creating drafts, rendering, or uploading.

## 0. Run the dependency preflight

Run this before scanning source media, opening Selects Prep, synchronizing tracks, creating a project, or starting any edit:

1. Follow `references/setup.md` and verify every required dependency: signed Selects desktop app, a connected Selects MCP with a nonempty callable tool surface, FFmpeg, ffprobe, FFmpeg subtitle/libass support, Node.js, a visible browser-control integration for the active runtime, YouTube Studio reachability, writable job root, and sufficient free disk space. Treat missing preferred Selects tool names as advisory during preflight.
2. Report one concise preflight table with `ready`, `missing`, or `invalid` for each dependency. Never print tokens, cookies, or account emails.
3. Stop before ingesting media only when a dependency required at setup is not ready, including an unreachable or empty Selects MCP surface. Do not stop solely because a preferred Selects tool name is absent; resolve the capability when its phase is reached.
4. After creating the job directory, record the checked-at time, tool versions, dependency statuses, preferred-tool advisories, and free disk space under `dependencyPreflight` in `job.json`.

Every Selects tool name below is a preferred current implementation, not a fixed allowlist. At the point of use, follow the capability-resolution contract in `references/setup.md`: use the preferred tool when callable, otherwise inspect the live surface and use a schema- and behavior-compatible alternative. Stop only at that phase when no safe implementation of the required capability exists.

## 1. Establish the job

1. Accept a footage folder or a list of absolute local media paths supplied by the user. If neither exists, ask the user to drop the source and stop.
2. Resolve the job root from `references/source-discovery.md`. Create a timestamped job directory, resolve it to a canonical absolute path with no symlinked component, and record that path as `jobDirectory` in `job.json`. Use this exact directory as the manual Selects export target. Never modify, move, rename, or overwrite source media.
3. Record source paths, fingerprints, `jobDirectory`, timezone, phase, dependency preflight, `capabilityResolution`, Prep identifiers, sync method/result, `manualSyncComplete`, `syncReviewRequired`, `syncReviewComplete`, project-creation state, `exportPlan`, draft-review state, manual-export state, and YouTube file-drop state in `job.json`. Use only the phases defined in `references/source-discovery.md`; atomically persist each transition immediately after its evidence is recorded. Reuse it after any required restart.

## 2. Prepare, synchronize, approve, then create the project

1. Resolve media discovery and metadata capabilities at this phase. Prefer Selects `scan_directory` and `probe_media`; use `compare_audio` when grouping is ambiguous. Group only files from the same recording and put every camera angle and external audio file from one recording in the same group.
2. Work in an active Selects Prep project and record its `libraryId` and `prepProjectId` in `job.json`. First accept both identifiers from a verified host/task context or an exact fingerprint-matched resumable job. If they are absent, inspect the live surface for a compatible active-Prep resolver, project-listing tool, or Prep-creation tool that returns both IDs and use it. If no callable capability can provide both IDs, stop at Prep placement and report that limitation; never guess IDs or claim that opening the screen alone will unblock the workflow.
3. Prefer `list_prep_files`; use `add_files_to_project` only for missing supplied media. Prefer `add_clips_to_timeline` with one parallel track per camera angle and external audio source. Use one sequential track for a single-camera recording. Any alternative must preserve these placement semantics and return enough identity data to verify the result.
4. Do not call `create_project` in this workflow. That convenience tool automatically continues from sync into project creation and cannot honor the required sync-review gate.
5. For two or more parallel tracks, choose `timecode` only when valid overlapping timecode exists across tracks; otherwise choose `waveform` only when the clips share audible audio.
6. When an automatic method is valid, resolve both sync initiation and exact-workflow status capabilities before starting. Prefer `run_sequence_sync` and `get_prep_workflows`, pass the method explicitly, capture the returned `workflowId`, and poll only that workflow under the async-workflow contract in `references/setup.md`. After success, prefer `list_prep_timeline` and require every expected clip to be present with `unsynced=false` and no `syncFailureReason`. Treat any failed or canceled workflow, missing expected clip, `unsynced=true`, or `syncFailureReason` as incomplete. Surface the affected clips and reason; never silently retry or start project creation.
7. When neither automatic method is valid, do not call `run_sequence_sync`. List the affected tracks and clips with the missing synchronization evidence, then tell the user: “No safe automatic sync method is available for these tracks. Please manually align them in Selects Prep and tell me when the alignment is finished. I will verify the timeline before asking you to review it.” Stop. After confirmation, call `list_prep_timeline`, require every expected clip to remain placed, capture the resulting offsets, and record `syncMethod='manual'` and `manualSyncComplete=true`.
8. For every recording with two or more parallel tracks, present the exact sync method, synchronized track/clip count, offsets, failures, and the beginning/middle/end regions the user should play in Selects. Tell the user: “Multi-track alignment is ready for review. Please review the synchronized tracks in Selects, including playback at the beginning, middle, and end, and tell me whether the sync is correct. I will not create or analyze the project until you approve it.”
9. Stop. Resume only after the user explicitly approves the synchronized result. If the user reports misalignment, require another manual adjustment or selectively re-sync only when a valid automatic method exists, verify again, and repeat this same review checkpoint.
10. After approval, record `syncReviewRequired=true`, `syncReviewComplete=true`, the approved track/clip identifiers, sync method, workflow result when applicable, offsets, and approval time in `job.json`. For one sequential track, record `syncReviewRequired=false`, `syncReviewComplete=null`, and the single-camera reason, then skip this checkpoint.
11. Only now resolve a reviewed project-creation capability. Prefer `start_analysis({libraryId, prepProjectId})`, capture its `workflowId`, and poll that exact workflow with the resolved status capability under `references/setup.md`. A substitute must begin analysis without bypassing the completed sync-review gate and must expose observable completion. Do not treat project creation, analysis, or transcription as complete until the resolved status surface reports success.
12. Use `run_script` to inspect duration, stringout transcript, chapters, speakers, frame-accurate words, synchronized groups, video-angle count, and media warnings. Set `multicamEnabled=true` only for the user-approved synchronized angles.
13. Preserve user direction verbatim and fill only missing fields from `references/production-contract.md`. Record the source, exact direction, applied defaults, `directionSource`, synchronized angle IDs, `multicamEnabled`, and one concise intake summary in `job.json`.

## 3. Design the edits

1. Use the explicit user direction plus any applied defaults and the transcript to design one coherent long-form story and ten distinct Short angles.
2. Make the long-form outline and all ten numbered Short angles explicit in the edit context.
3. Keep each Short focused on one self-contained idea and exclude moments already assigned to another Short.

## 4. Create the edits

Create two Selects edit operations:

1. **Long form:** one `create_draft` call with `draftName: "long-form"`, `trim`, and `pacing`, using the user's target duration when supplied and context that names the opening, story arc, essential sections, and exclusions. When no duration is supplied, omit `targetDurationSeconds` and apply the shortest-complete-story default. Add `multicam` with no context when `multicamEnabled=true`.
2. **Shorts 1-10:** one `create_draft` call with `draftName: "short"`, `shorts`, and `pacing`, `targetDurationSeconds: 60`, and the ten numbered angles in the `shorts` context. Add `multicam` with no context when `multicamEnabled=true`.

Pass the user's wording through unchanged inside the relevant agent context. Add only the default text needed for fields the user did not specify. The Selects `multicam` agent is on/off only; never add manual switching instructions or a `context` value to it.

For every draft:

- Verify duration and transcript coverage with `run_script`.
- Compare normalized transcript shingles across the ten Shorts and re-cut duplicates.
- Inspect start, midpoint, and end frames with `capture_preview`.
- When `multicamEnabled=true`, use `capture_camera_angles` and `capture_preview` at representative start, middle, and end frames to confirm the selected angle is valid and automatic switches do not reveal black, missing, or unusable shots.
- Re-cut anything that misses the approved intent or production contract. Never pad weak or repeated footage.

After validation, use `run_script` to capture every exact draft ID, Selects draft name, duration in frames, normalized transcript, and topic summary; compute the transcript SHA-256 locally. Use `capture_preview` to record representative evidence at 10%, 50%, and 90% of each draft. Match the long form to `long-form` and each Short to its numbered angle using transcript coverage. Record an `exportPlan` entry for every draft with `deliverableId`, `draftId`, `draftName`, `expectedDurationFrames`, `transcriptHash`, `previewEvidence`, `expectedFilename`, and `expectedPath`: use `long-form.mp4` and `short-01.mp4` through `short-10.mp4` inside `jobDirectory`. Resolve any missing or ambiguous mapping before asking the user to export.

### User review and manual export checkpoint

After every draft passes the checks above:

1. Present the long-form draft and all ten Short drafts with their draft IDs, names, durations, concise transcript/topic summaries, exact expected filenames, and absolute expected paths from `exportPlan`.
2. Tell the user: “Please read and review what is being said in the long-form video and every Short, then click **Export Video** for all eleven videos. Save each draft at the exact path shown above, using `long-form.mp4` and `short-01.mp4` through `short-10.mp4`. Once all eleven exports are finished, tell me; from that point I’ll handle the rest.” Show the resolved absolute paths; never give a placeholder or relative path.
3. Stop. Do not operate the **Export Video** UI and do not continue from a partial export set.
4. Resume only after the user confirms that the long-form video and every Short have been exported.
5. Inspect only the exact paths in `exportPlan`. Reconcile every file by its unique `expectedFilename`, mapped `draftId`, duration within one video frame of `expectedDurationFrames`, and visual agreement between FFmpeg-extracted 10%/50%/90% frames and the recorded Selects `previewEvidence`, then fingerprint it. If similar drafts make the visual comparison ambiguous, do not infer identity: ask the user to re-export the affected drafts one at a time to their exact paths and confirm each mapping. Do not search Downloads, Desktop, the source folder, or unrelated directories. If any export is missing, outside `jobDirectory`, ambiguous, duplicated, stale, or mismatched, list the exact affected draft and wait for the corrected export at its expected path.
6. Record `draftReviewComplete`, `manualExportsComplete`, and an `exportReceipt` for every draft containing its `draftId`, expected path, user-confirmed mapping, duration check, preview check, file fingerprint, and confirmation time in `job.json`.

## 5. Process the user exports and render

1. Use only the MP4 files created by the user's manual **Export Video** actions inside the recorded `jobDirectory`. Verify that one long-form export and all ten Short exports exist there and match the reviewed drafts. `create_handoff` is not a rendered video.
2. If the export set is incomplete, stop before FFmpeg and report the exact missing or ambiguous draft.
3. Preserve the approved long-form frame and format.
4. For each Short, use `run_script` to read the edited sequence's actual numeric FPS and frame-accurate word timing. Never assume 30 fps. Confirm the export's `ffprobe` frame rate matches within 0.01 fps; otherwise stop and regenerate timing from the correct sequence. Save the timing as:

   ```json
   {"fps": 59.94, "words": [{"s": 0, "e": 24, "text": "Example"}]}
   ```

5. Generate ASS captions:

   ```bash
   node <skill-dir>/scripts/words-to-ass.mjs words.json captions.ass
   ```

6. Render the vertical Short without cropping. For Short `NN`, use the matched `short-NN.mp4` export as input and write `short-NN-final.mp4` in `jobDirectory`; never overwrite the manual export:

   ```bash
   <skill-dir>/scripts/render-short.sh "$jobDirectory/short-NN.mp4" "$jobDirectory/short-NN.ass" "$jobDirectory" "$jobDirectory/short-NN-final.mp4"
   ```

   The renderer requires the final output to be a direct child of the canonical `jobDirectory` and rejects symlinked job/output paths.
7. Add each Short's exact `finalPath` and fingerprint to its `exportPlan` entry. Validate `long-form.mp4` plus `short-01-final.mp4` through `short-10-final.mp4` against `references/production-contract.md`. Inspect multiple active karaoke words.

## 6. Prepare YouTube metadata

1. Derive the long-form and Short titles, descriptions, tags, and representative frames from the approved intent and actual edit content.
2. Keep every claim grounded in the corresponding edit. Avoid keyword stuffing and unsupported promises.
3. Link each Short to the long-form video when the long-form URL is available.

## 7. Stage the manual file drop, then schedule with visible browser control

1. Select the visible browser-control integration for the active runtime under `references/setup.md`. In Codex, invoke and follow `$browser:control-in-app-browser`; in Claude Code, require a connected Claude in Chrome session. This workflow overrides any generic file-chooser capability because automated local-file selection is not accepted by this YouTube flow. Never use browser control, computer control, OS automation, a file picker, or a script to choose, drag, or drop a local upload file.
2. Open YouTube Studio in the browser selected by the active runtime. Confirm the intended signed-in channel from visible channel identity; stop at sign-in or account ambiguity.
3. Reconcile `upload-manifest.json` with the visible Content list, inspect the existing content calendar, and build the complete eleven-item schedule before opening a new upload. Never create a duplicate upload.
4. Read the exact absolute paths and fingerprints of the verified long-form output and ten rendered Shorts from `job.json`. Confirm they are the same eleven outputs that passed the production contract, then use visible browser control to open YouTube Studio's upload surface. Do not activate its file picker.
5. Show the user all eleven exact absolute paths, grouped as one long-form file and Shorts 1-10, and tell them: “Please drag and drop these eleven files into the open YouTube Studio upload window. Please do only the file drag and drop; do not change metadata or scheduling. Once all eleven filenames are visible as upload entries, tell me.”
6. Stop. Resume only after the user explicitly confirms that the drag and drop is complete. Do not treat an open upload surface, a local file list, or elapsed time as confirmation.
7. With visible browser control, reconcile the upload entries against all eleven expected filenames. Require exactly one entry per expected file. If an expected filename is missing, duplicated, or replaced by an unexpected file, list the exact discrepancy and wait for the user to correct the drop; do not enter metadata or schedule anything.
8. After successful reconciliation, record `youtubeDropComplete=true`, the confirmation time, and the eleven reconciled filenames, absolute paths, and fingerprints in `job.json`. Record each visible upload entry in `upload-manifest.json` as soon as a stable video ID or URL is available.
9. Only now use visible browser control to enter grounded metadata, set visibility, and schedule the long-form file once and the ten Shorts at two per channel-local day for five consecutive days under `references/production-contract.md`. The user's drag-and-drop confirmation authorizes this continuation; do not ask for an additional conversational confirmation. Honor any browser-surfaced sensitive-action approval.
10. After each upload, record the video ID or URL, visibility, scheduled timestamp, and source filename in `upload-manifest.json`.
11. Before retrying a failed upload, reconcile the manifest, visible upload entries, and YouTube Studio Content list. If retrying requires selecting a local file again, open the correct upload surface, show only the exact affected absolute path or paths, ask the user to drag and drop those files, and stop at the same confirmation gate. Never create a duplicate upload.
12. Verify visibly that the long-form video is uploaded and that exactly two Shorts are scheduled on each of five consecutive channel-local dates.

## 8. Report completion

Return:

- long-form path, duration, status, and YouTube URL;
- ten Short paths, URLs, and scheduled channel-local times;
- resolution, codecs, caption check, visual check, and duplicate-content check;
- any OS, login, channel, publication, or export checkpoint that remains.

Do not claim completion until the Selects drafts, rendered files, and complete YouTube Studio schedule have all been observed.
