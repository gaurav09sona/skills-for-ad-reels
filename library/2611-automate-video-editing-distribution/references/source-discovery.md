# Source intake and approval contract

Tool names in this file are preferred current implementations. Resolve each capability from the live surface at its point of use under `setup.md`; do not fail source intake solely because a preferred name is absent.

## Accepted source

- Accept only a folder or absolute local media paths supplied by the user.
- Do not discover, search for, or download source media.
- Treat the supplied files as immutable. Never move, rename, overwrite, trim, or transcode them in place.
- If ownership or editing authority is ambiguous, stop and ask before ingesting.

## Job storage

- Use `~/Movies/Selects Repurposing` as the default job root unless the user supplies another absolute path. Expand `~` to the current user's home directory before any file operation; never hard-code a username or retain `~` in `job.json`.
- Create one timestamped directory per job.
- Resolve the timestamped directory to its canonical absolute path before recording it as `jobDirectory` in `job.json`; reject a lexical path that differs because any component is a symlink. Use that exact canonical directory as the required destination for all eleven manual Selects exports and final renders.
- Store `job.json`, derived media, captions, validation output, and `upload-manifest.json` in the job directory, never beside the source.
- Fingerprint each source using absolute path, byte size, modification time, and a content hash. Do not store account emails, browser tokens, or cookies.
- Use exactly these ordered `phase` values: `preflight_complete`, `source_staged`, `sync_action_waiting`, `sync_review_waiting`, `sync_resolved`, `analysis_complete`, `drafts_validated`, `exports_waiting`, `exports_verified`, `renders_validated`, `youtube_drop_waiting`, `youtube_drop_verified`, `scheduled`, `complete`. `sync_resolved` means either required multi-track review was approved or a verified single sequential track required no review.
- After each gate, write the full updated state to a sibling temporary file and atomically replace `job.json`. A recorded phase is advisory: on restart, resume from the earliest phase whose required evidence is missing or invalid, even when the stored phase is later.

## Intake and grouping

Use Selects `scan_directory` and `probe_media` on the supplied source. Collect only what is needed to confirm the job:

- exact absolute paths and fingerprints;
- media type, duration, frame rate, resolution, audio presence, and timecode when available;
- inferred recording groups and camera-angle membership;
- synchronization evidence, usable video-angle count, and ambiguity;
- analysis, transcription, chapter, and speaker status;
- missing, corrupt, silent, duplicated, or unsupported files.

Group only media from the same recording. In the active Selects Prep project, place one parallel timeline track per camera angle and external audio source with `add_clips_to_timeline`. Use `compare_audio` when filenames, timestamps, or timecodes do not establish grouping. Never combine separate recordings merely because they arrived in the same folder.

## Sync review and project creation

- Never call the `create_project` convenience tool; it automatically starts project creation after sync and cannot pause for review.
- For two or more parallel tracks, prefer `run_sequence_sync` only with an evidence-supported `timecode` or `waveform` method. Capture its `workflowId`, poll that exact `sequence:sync` workflow with the resolved status capability under the setup contract, then use the resolved timeline-inspection capability to verify that every expected clip remains placed and no clip reports an unsynced or failure state.
- When valid overlapping timecode and shared audible audio are both absent, do not attempt automatic sync. Name the affected tracks and clips, ask the user to align them manually in Selects Prep and report only when that action is finished, then stop. Verify expected placed clips and offsets with `list_prep_timeline` before presenting a separate beginning/middle/end playback review checkpoint.
- For every two-or-more-track recording, show the resulting Prep timeline and require explicit beginning/middle/end playback approval before `start_analysis`, whether the method was `timecode`, `waveform`, or `manual`.
- If the user rejects the sync, require another manual adjustment or selectively re-sync only when an automatic method is valid, then repeat the review. Do not create the project while required sync approval is incomplete.
- After approval, record `syncReviewRequired=true`, `syncReviewComplete=true`, the method, evidence, offsets, approval time, and `manualSyncComplete=true` when the method is manual, then call `start_analysis`; this is the project-creation step. For one sequential camera track, record `syncReviewRequired=false`, `syncReviewComplete=null`, and the reason, then proceed directly to `start_analysis`.

## Intake and edit intent

After any required sync approval and successful `start_analysis`, use `run_script` to inspect the synchronized stringout and record:

1. source files and recording groups;
2. total and per-file duration;
3. synchronization, analysis, and transcription status;
4. warnings or excluded files;
5. usable synchronized video-angle count and multicam eligibility;
6. explicit user direction and the default fields still needed.

Editing direction can contain:

- intended audience;
- desired story, outcome, or call to action;
- material to prioritize;
- material to exclude;
- long-form target duration;
- any style, pacing, hook, or Short-specific direction.

Preserve details already supplied by the user verbatim and let them override defaults field by field. Fill unspecified fields from `production-contract.md`; do not ask for them when the defaults produce a valid edit. Ask only when explicit instructions conflict, authority is unclear, or the requested outcome cannot be determined from the source and defaults. Record the exact user direction, applied defaults, and `directionSource` in `job.json`.

Set `multicamEnabled=true` only when the finished project has at least two user-approved synchronized, usable video angles. Record the angle IDs, synchronization evidence, and approval state. Use single-camera editing without asking when fewer than two usable synchronized angles exist, and record the exact reason.

Every job has a draft-review/manual-export checkpoint after editing and a manual YouTube file-drop checkpoint after final rendering. Multicam jobs also require synchronized Prep-timeline approval before project creation. Before the export checkpoint, map every exact draft ID, duration, normalized transcript hash, and 10%/50%/90% Selects preview evidence to one unique filename and absolute path in `exportPlan`: `long-form.mp4` and `short-01.mp4` through `short-10.mp4` inside `jobDirectory`. Show the user every exact mapping and require each manual export to use it. Reconcile each export against its mapped duration and representative frames; if similar content leaves identity ambiguous, require the affected drafts to be re-exported and confirmed one at a time. Never use a placeholder, relative path, Downloads, Desktop, or the source folder as the stated destination. At the YouTube checkpoint, show the eleven exact final-output paths recorded in `job.json`; visible browser control may open and inspect the upload surface but must not choose or drop local files. If the user changes the source after sync approval, invalidate sync review, project creation, draft review, export, render, and YouTube file-drop state and start again from Prep.

## Resume and duplicate protection

Compute the current user-supplied source fingerprint set and locate incomplete `job.json` files with that exact recorded set. If several match, resume the newest matching job; never resume the newest unrelated job. If no source has been supplied, ask for it instead of guessing. Recompute the earliest unmet evidence-backed phase instead of trusting the stored phase alone. Preserve multicam `syncReviewComplete` only when the Prep identifiers, placed clips, method/result, offsets, and source fingerprints still match. Preserve a single-camera skip only when `syncReviewRequired=false` and the one-track evidence still matches. Preserve `draftReviewComplete` and `manualExportsComplete` only when every `exportReceipt` still reconciles its exact draft ID, expected path, duration, preview evidence, and fingerprint. Preserve `youtubeDropComplete` only when its eleven recorded paths and fingerprints reconcile to `upload-manifest.json` and visible YouTube Studio state. Before retrying an upload, reconcile the manifest with the visible Content list; if local file selection is required again, ask the user to drag and drop only the exact affected path or paths. Never infer that an interrupted upload failed merely because the local process stopped.
