# Handoff and Delivery

## Manual edits are authoritative

- Treat the currently open user-edited timeline as the source of truth.
- Use read-only comparison to understand changes; do not restore an older state over them.
- State which observed changes will be preserved before the next write.
- Archive or use an approved new variant before an incremental automated batch when rollback is needed.

## Handoff after an operation

Report:

- exact library, project, and timeline;
- operations completed;
- objects intentionally untouched;
- verification performed and evidence found;
- unresolved or manual-only work;
- rollback and continuation point.

The result should remain directly editable in Resolve.

## Backup milestones

Recommended milestones are:

- approved rough cut;
- approved fine cut;
- immediately before an approved final delivery.

At a requested milestone, propose the exact `.drp` path under the project's approved `06_Project_Files` location and wait for file-placement and Resolve-write approval. Do not physically duplicate selected source media as a backup.

## Preview and final delivery

- A preview is optional and created only when requested.
- A final render needs separate confirmation of timeline, range, format, codec, resolution, frame rate, audio, filename, and exact output path.
- State whether an existing file would be overwritten; prefer a new versioned name.
- After render, verify the artifact with Resolve status plus ffprobe or another suitable local check.
- Do not label a render final until the user has completed the intended manual review and explicitly approves final delivery.

## Restore tests

Do not restore-test a DRP by silently creating or deleting a temporary Resolve project. First request approval for the exact temporary project name, library, operation, and cleanup plan.
