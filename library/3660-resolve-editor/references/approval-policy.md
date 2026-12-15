# Approval Policy

## Read-only actions

Without a new Resolve write approval, Codex may:

- read public documentation and approved workspace files;
- probe installed tool versions and supported capabilities;
- inspect Resolve product, version, library, project, bin, clip, timeline, marker, and render state;
- inspect supplied media locally with ffprobe, FFmpeg null-output analysis, approved sampled frames, and an approved local transcription backend.

Read-only permission does not authorize creation of reports, caches, transcripts, screenshots, or other persistent files.

## Creative-choice gate

When an unconfirmed choice could materially affect meaning, audience perception, tone, pace, shot selection, music, sound, effects, color, or finish:

1. state the uncertainty;
2. recommend a direction and explain why;
3. offer meaningfully different alternatives when useful;
4. ask the user to choose or explicitly delegate that scope.

Do not interrupt for inconsequential implementation details. Do not treat local delegation as authority over the whole project.

## Persistent-file gate

Before creating, updating, copying, moving, renaming, exporting, overwriting, or deleting a persistent file, state:

1. exact absolute path;
2. purpose and expected contents;
3. operation;
4. effect on any existing file;
5. failure and rollback handling.

Wait for explicit approval for the current task. A conventional or previously used directory is not blanket permission for a new artifact.

## Resolve-write gate

Before any Resolve mutation, state:

1. exact project library, project, and timeline;
2. affected objects and tracks;
3. ordered operations;
4. expected result;
5. objects and decisions protected from change;
6. rollback method;
7. verification checks;
8. persistent paths involved, if any.

Wait for an explicit affirmative response. One approval may cover a listed batch; ask again if its scope, target, path, or risk changes.

## Always prohibited

- Accessing or modifying Resolve keyboard shortcut settings or presets.
- Enabling network scripting.
- Overwriting source media or a protected/master timeline.
- Silently replacing the user's manual edits.
- Uploading media or derived project content without explicit authorization.
- Crossing into another project library or project without explicit approval.
