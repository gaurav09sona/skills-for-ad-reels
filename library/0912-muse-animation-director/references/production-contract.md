# Production contract

## Contents

- Persistent project and ownership
- Identifiers and paths
- Manifest fields
- Timing and transitions
- States and revisions
- Handoffs and completion

## Persistent project and ownership

Keep one `production.json` in the film's project destination as the authoritative integration record. Keep detailed role sidecars beside their outputs. Do not store changing film data in installed skill resources. Follow the host's persistent-file rules.

| Directory | Contents |
| --- | --- |
| `story/` | Brief, treatment, screenplay, scene states, revisions |
| `visuals/` | Character/location bibles, references, asset records |
| `boards/` | Panels, shot plans, animatics |
| `shots/` | Versioned takes, generation records, shot reviews |
| `audio/` | Dialogue, music, ambience, effects, stems, cue sheets |
| `edit/` | Editable timeline, conform records, titles, captions |
| `exports/` | Review/final movies and variants |
| `production/` | Capabilities, decisions, budget, status, QA, handoffs |

Adapt existing projects rather than moving them unnecessarily. Let the director be the only manifest writer during parallel work. Specialists return sidecars containing source versions, affected IDs, produced paths, changes, checks, limitations, and proposed state updates. Reconcile them sequentially, preserving user changes.

## Identifiers and paths

Use stable IDs, never scene titles or filename order as the sole identity:

| Item | Example |
| --- | --- |
| Sequence | `SQ001` |
| Scene | `SQ001_SC003` |
| Shot | `SQ001_SC003_SH004` |
| Take | `SQ001_SC003_SH004_T02` |
| Character, location, prop | `CHR001`, `LOC001`, `PROP001` |
| Asset, audio, deliverable | `ASSET001`, `AUD001`, `DEL001` |

Preserve IDs across revisions; retire removed IDs rather than reusing them. Keep versioned outputs, for example `shots/SQ001_SC003_SH004/T02.mp4`. Use project-relative POSIX paths. For externally stored artifacts use an explicit adapter to materialize them and retain provider IDs separately. Reject parent traversal and absolute paths in the portable manifest. Resolve all file paths inside the project.

Keep credentials and expiring signed URLs out of manifests, prompts and reusable skill files. Use the host's credential system.

## Manifest fields

Require `schema_version: "1.0"` and these top-level fields. Preserve additional role fields when updating.

| Field | Purpose |
| --- | --- |
| `project` | ID, title, language, style, mode, rational fps, target frames, dimensions, audio sample rate |
| `stages` | State for brief, screenplay, visuals, storyboard, animatic, animation, audio, edit, qa, delivery |
| `capabilities` | Tool, version/date, evidence, supported operations, measured limits, access |
| `budget` | Currency/authorized ceiling when known, spend, retry limit; null means unknown |
| `decisions` | Date, choice, reason, source, provisional/settled status |
| `assets` | ID, kind, version, state, actual path or null, provenance |
| `shots` | Ordered edit shots with IDs, duration, incoming overlap, dependencies and takes |
| `audio` | Timed dialogue, music, effects and stems with paths or null |
| `deliverables` | Actual review/final outputs, state, export specs and QA evidence |

Set `project.mode` to `planning`, `generative`, `scene_render`, or `hybrid` from evidence. Set `project.fps` to positive integers such as `{ "num": 24, "den": 1 }`; use `30000/1001` instead of rounded 29.97. Require positive integer target frames, dimensions, and audio sample rate.

Use `project.status` as a stage description, not proof of completion. For an intentionally silent film record the audio stage as `not_applicable` and add a decision with `choice: "intentional_silence"` and a nonempty `reason`. An unrelated decision does not establish that silence is intentional.

Require each asset to have `id`, `kind`, `version`, `status`, `path`. Planned paths may be null. Preserve original/generated provenance, source rights when relevant, reference versions, tool/model version, and useful input hashes. A textual identity bible and an actual reference image are separate artifacts.

Require each shot to have `id`, `sequence_id`, `scene_id`, `duration_frames`, `transition_in_frames`, `status`, `character_ids`, `reference_asset_ids`, `takes`, and `selected_take`. Optional fields include `location_id`, `prop_ids`, action, dialogue IDs, camera, prompt, continuity start/end state, `handles_frames`, and review notes.

Leave `selected_take` null until choosing an actual take. Require takes to have `id`, `path`, `frame_count`, `source_in_frame`; add status/provenance. Store the complete selected-take record and include the same record in `takes`; keep them consistent. `frame_count` is measured source length after conformance to project fps. `source_in_frame` is zero-based. Optional fps/dimensions help but do not replace a media probe.

For `handles_frames: {"head": 12, "tail": 12}`, require `source_in_frame >= head` and `source_in_frame + duration_frames + tail <= frame_count`. Source range end is exclusive. Handles are source reserve, not added timeline duration. If a tool cannot supply handles, document an alternate edit plan.

Require audio records to have `id`, `kind`, `status`, `path`, nonnegative `start_frame`, and positive `duration_frames`; keep sample-accurate source trims in sidecars. Use project frames for alignment and actual sample counts for audio editing. Record native generated sound handling as retain, replace, separate, or mute. Treat audio as active by default; set `active: false` on retained alternatives that are not used in the current edit.

Require deliverables to have `id`, `kind`, `status`, and actual `path` or null. Use `kind: "final_video"` for the principal final movie. For final media include `spec` (fps, dimensions, codec/container, sound, captions) and `qa` with `probe_checked: true`, `audiovisual_reviewed: true`, `blocking_issues: []`, and review evidence. Set these only after actual checks. The structural helper checks these declarations; it cannot independently verify their truth.

## Timing and transitions

Use integer intervals with exclusive end frames. Seconds equal `frames × den / num`. Use rational arithmetic and round once at an explicit boundary; record the resulting frame-aligned target when an exact wall-clock duration cannot be represented.

The ordered `shots` list is the picture edit. Each `duration_frames` includes all frames during which that shot participates in an overlap. `transition_in_frames` overlaps the previous shot; the first shot has zero overlap.

```text
start[0] = 0
start[i] = end[i-1] - transition_in_frames[i]
end[i] = start[i] + duration_frames[i]
total_frames = sum(duration_frames) - sum(transition_in_frames)
```

Require every overlap to be less than each adjacent shot's duration. Incoming plus outgoing overlap of an ordinary middle shot must not exceed its duration; describe intentional multilayer composites in an editor sidecar instead of silently making triple overlaps. Use zero overlap for cuts and fades inside a shot.

Example: 120 frames followed by 132 frames with a 12-frame dissolve gives 240 frames total, or 10 seconds at 24 fps. The second shot starts at frame 108 and ends at frame 240. Do not subtract the dissolve twice or confuse a source handle with the overlap.

After timing lock require total frames to equal `project.target_frames`. Include credits/titles in shot intervals when part of the final movie. Variants can have separately declared timelines.

## States and revisions

Stage states: `pending`, `in_progress`, `reviewed`, `locked`, `blocked`, `not_applicable`. Lock a stage only after its checks and any required user checkpoints. Do not invent user sign-off.

Asset/shot/audio states: `planned`, `prepared`, `generated`, `reviewed`, `needs_revision`, `locked`. Deliverable states: `planned`, `rendered`, `reviewed`, `delivered`.

| State | Evidence |
| --- | --- |
| Planned | Specific work definition and dependencies |
| Prepared | Ready inputs and an executable next action |
| Generated / rendered | Actual output file and generation record |
| Reviewed | Recorded inspection against acceptance criteria |
| Locked | Stable accepted version for downstream work; identified reviewer |
| Delivered | Checked artifact made available to user |

Keep agent review distinct from user approval. Use `reviewer: agent` or `reviewer: user` truthfully. Do not insert repeated permissions for already-authorized reversible work.

When sources change retain old outputs and mark affected dependants `needs_revision`. Record cause, affected IDs, old/new versions, and minimal repair scope. Do not retain stale lip sync after dialogue changes, old costume renders after redesign, or old subtitles after an edit change.

## Handoffs and completion

Use a role sidecar containing `role`, `source_versions`, `affected_ids`, `artifacts`, `proposed_manifest_updates`, `checks`, `open_issues`, and `next_actions`. Artifact paths identify real files, or remain null with an explicit reason. Return updates to the director for sequential merge.

Run `film_manifest.py validate --timing` when timing is locked. Run `--delivery` for declared-state and existence checks; animation, edit, and QA stages must be reviewed or locked, as must the audio stage when active audio exists. Separately probe and inspect actual media; the helper cannot see animation quality, hear sound, measure encoding, or confirm licenses. Do not equate a passing manifest with a finished film.

Finish when requested outputs exist, actual export specifications match, critical QA issues are resolved or explicitly accepted, captions/audio match the right edit, and artifacts are available to the user. When access or tools are missing, report the completed production package and the exact unresolved dependency.
