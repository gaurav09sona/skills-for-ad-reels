# Setup contract

Use current official surfaces. Do not guess download URLs, binaries, MCP names, or browser APIs.

This workflow targets the signed macOS Selects desktop app. `/Applications/Selects.app` is the shared system application path, not a user-specific home path. On another operating system or with a nonstandard bundle location, stop and follow the official installer instead of translating these paths.

## Required components

| Component | Detect | Official setup |
|---|---|---|
| Selects desktop app | `/Applications/Selects.app` exists and its signature is valid | `https://cutback.video/selects/install` |
| Runtime browser control | Codex exposes `$browser:control-in-app-browser`, or Claude Code has Claude in Chrome connected | Codex: follow the bundled browser skill. Claude Code: `https://code.claude.com/docs/en/chrome` |
| FFmpeg | `command -v ffmpeg` and `command -v ffprobe` | On macOS with Homebrew: `brew install ffmpeg` |
| Node.js | `command -v node` and `node --version` | Install a current supported Node.js release from `https://nodejs.org/` |

Download Selects only from the official URL above. After installing it, verify the bundle with `codesign --verify --deep --strict /Applications/Selects.app` before use. Let the user handle macOS approval and app sign-in.

## Run the preflight first

Complete every check below before source scanning, Prep placement, synchronization, or `start_analysis`:

| Dependency | Required check | Failure policy |
|---|---|---|
| Selects app | Bundle exists and `codesign --verify --deep --strict /Applications/Selects.app` succeeds | Stop before ingestion |
| Selects MCP | The active runtime's MCP inspector points to the installed desktop app, `tools/list` returns at least one callable tool, and `node scripts/validate-selects-tool-surface.mjs --live` succeeds; missing preferred tool names are advisory | Stop before ingestion only when the connection is unreachable or the callable surface is empty |
| FFmpeg | `ffmpeg` and `ffprobe` resolve; `ffmpeg -filters` includes the `subtitles` filter | Stop before ingestion |
| Node.js | `node` resolves and can parse `scripts/words-to-ass.mjs` with `node --check` | Stop before ingestion |
| Runtime browser control | The integration is connected; YouTube Studio is reachable; one intended channel is visibly identifiable without uploading | Stop before ingestion |
| Job storage | Resolve the exact intended job root under the source-discovery contract, including any user-supplied override; that root is writable and available disk space exceeds the estimated source, export, and render requirement | Stop before ingestion |

Present the preflight result before starting the edit. Record only dependency name, status, version or endpoint, checked-at timestamp, safe error summary, and free disk space in `job.json`.

## Connect the Selects desktop app

1. Open `/Applications/Selects.app` and sign in.
2. In Codex, connect **Codex** from **Selects Home > Profile**, inspect `codex mcp list`, and require the enabled Selects entry to use `/Applications/Selects.app/Contents/Resources/mcp-stdio-proxy.mjs`. If it points elsewhere, reconnect from the installed app; do not hand-edit `~/.codex/config.toml`.
3. In Claude Code, inspect `claude mcp get Selects` and `/mcp`. If the server is absent, verify the proxy path exists, then add the signed app's bundled stdio proxy with `claude mcp add --transport stdio --scope user Selects -- node /Applications/Selects.app/Contents/Resources/mcp-stdio-proxy.mjs`.
4. Restart or reload the active agent's MCP connection after changing its configuration.
5. From the skill directory while Selects is running, execute `node scripts/validate-selects-tool-surface.mjs --live`. Require `preflightReady=true`. Treat `preferredMissing` as an advisory list to resolve at the relevant phase, not as a preflight failure.

Treat the live callable MCP tool list as authoritative. A tool mentioned in a description but absent from the callable namespace is unavailable, but its absence does not prove that the underlying capability is unavailable.

## Resolve capabilities at the point of use

Do not enforce a fixed Selects tool-name allowlist during preflight. When a phase needs a capability:

1. Refresh or inspect the live callable surface. Prefer the current tool named by this skill when it is present and its input/output schema still supports the required operation.
2. If the preferred tool is absent or returns a method-not-found/unavailable error, refresh the surface once and search tool names, titles, descriptions, input schemas, and result contracts for the same capability.
3. Use an alternative only when its schema and documented behavior preserve the phase's required effect, identifiers, observable result, and safety gates. A similar name is not sufficient evidence.
4. Record the capability, preferred tool, selected tool, compatibility evidence, and checked-at time under `capabilityResolution` in `job.json`.
5. If no safe implementation exists, stop at that phase and report the missing capability. Do not fail an earlier phase merely because a later preferred tool is absent.

Never treat a tool as compatible when it bypasses multicam review, clicks a user-owned export, selects local YouTube files, hides completion state for an irreversible action, or prevents exact output reconciliation. In particular, `create_project` is not a compatible substitute for the reviewed multicam path because it continues from sync into analysis without the required user checkpoint.

For Prep operations, both `libraryId` and `prepProjectId` must come from verified context. Prefer a verified host/task context or an exact fingerprint-matched resumable job. If they are absent, inspect the current callable surface for an active-Prep resolver, project-listing tool, or Prep-creation tool that returns both IDs. Opening the Prep screen alone is not evidence; stop at Prep placement only after capability discovery finds no safe provider.

## Poll an async Selects workflow

The current preferred `run_sequence_sync` and `start_analysis` tools return immediately with a `workflowId`. Prefer `get_prep_workflows` for status, but use a compatible direct-status or workflow-listing tool when the preferred name is absent. The resolved status surface must support these rules:

1. Query by the exact `workflowId` when supported. With `get_prep_workflows`, call `get_prep_workflows({libraryId, prepProjectId, type})` using `type: "sequence:sync"` for sync or `type: "project:create"` for analysis.
2. Select only the entry whose `workflowId` exactly matches the ID returned by the initiating call. Never accept the newest workflow merely because it appears first.
3. Treat `queued`, `running`, and `canceling` as nonterminal. Wait a bounded interval, report meaningful progress changes, and query again without starting a duplicate workflow.
4. Treat `succeeded` as success. Treat `failed` and `canceled` as terminal failure.
5. On failure, report the resolved surface's error and failed-step fields. Prefer `read_app_log({contains: <exact failed task label or narrow category>})` for underlying detail; otherwise resolve a compatible narrow diagnostic-log capability. Do not expose unrelated log data.
6. If the exact `workflowId` is absent from the type-filtered result, query once without the `type` filter. If it is still absent, stop and report that the workflow cannot be resolved; do not infer success or substitute another workflow.

## Multicam sync review checkpoint

Use the active Selects Prep project for media placement and synchronization. Never use `create_project` as a shortcut because it automatically starts project creation after sync. For two or more parallel tracks, prefer `run_sequence_sync` only when valid overlapping timecode or shared audible audio supports an automatic method, then poll its exact workflow with the resolved status capability. When neither method is safe, first ask the user to align the tracks manually and confirm only that the action is finished. Verify the resulting timeline with the resolved timeline-inspection capability, then present the same separate beginning/middle/end playback review used for automatic sync. Start analysis only after explicit review approval and poll its exact workflow under the same contract. Record `manualSyncComplete=true` after the verified manual action. For one sequential camera track, record the reason sync review is not required and proceed directly to analysis.

## Prepare visible browser control

1. In Codex, invoke and read `$browser:control-in-app-browser` before the first browser action. In Claude Code, require Claude in Chrome and verify its connection with `/chrome` and `/mcp` before the first browser action.
2. Use the selected integration for `https://studio.youtube.com/` and read its runtime documentation before interaction.
3. Use browser control only for visible YouTube and YouTube Studio navigation, inspection, metadata entry, scheduling, and verification. Never use it to activate a local file picker or choose, drag, or drop upload files.
4. Perform no upload during setup. Confirm only whether YouTube Studio is reachable and whether a channel is visibly signed in.

## Manual Selects export checkpoint

The user owns every **Export Video** click. Before the checkpoint, persist an `exportPlan` that maps every exact Selects draft ID, duration, normalized transcript hash, and representative preview evidence to one unique expected filename and absolute path: `long-form.mp4` and `short-01.mp4` through `short-10.mp4` inside `jobDirectory`. Show every mapping and instruct the user to review all eleven edits and save each export at its exact path. Afterward, require duration and representative-frame agreement; when identity remains ambiguous, re-export and confirm affected drafts one at a time. Never show a placeholder or relative path. Do not use Selects MCP, browser control, or another UI automation method to press **Export Video**.

## Manual YouTube file-drop checkpoint

The user owns every local-file drag and drop into YouTube Studio. This manual checkpoint overrides any generic file-chooser capability because automated local-file selection is not accepted by this YouTube flow. After all eleven final outputs pass validation, use visible browser control to confirm the channel, reconcile prior uploads, and open the upload surface without activating its file picker. Read and show the exact absolute output paths from `job.json`, ask the user to drag and drop only those files, then stop. Continue to metadata and scheduling only after the user confirms the drop and visible browser control reconciles exactly one upload entry for each expected filename. Record the reconciled paths, fingerprints, and confirmation time under `youtubeDropComplete` in `job.json`.

## Resume after restart

From the current user-supplied source, compute the fingerprint set and locate incomplete `job.json` files with that exact recorded set. If several match, resume the newest matching job; never resume the newest unrelated job. If no source has been supplied, do not guess which job to resume: ask the user for the source. Rerun the dependency preflight, validate the stored evidence, and resume from the earliest unmet phase defined in `source-discovery.md`; never trust a later recorded phase by itself. Preserve multicam sync approval only when Prep identifiers, expected placed clips, offsets, and fingerprints still match; preserve a single-camera skip only when the recorded one-track evidence still matches. Preserve completed draft review and manual export state only when every `exportReceipt` reconciles its draft ID, expected path, duration, preview evidence, and fingerprint. Preserve `youtubeDropComplete` only when `upload-manifest.json` and visible YouTube Studio state reconcile the same eleven outputs; if the state is ambiguous, investigate for prior uploads before asking the user to drop any file again.

## Stop conditions

Stop setup and report the exact checkpoint when:

- the Selects desktop-app bundle signature cannot be verified;
- the user cannot sign in to Selects or the intended YouTube channel;
- the configured Selects MCP does not point to the installed app or exposes no tools after restart;
- no active Selects Prep context provides `libraryId` and `prepProjectId`;
- multicam sync is incomplete, contains unsynced clips, or has not been approved by the user;
- FFmpeg lacks libass/subtitle support;
- Node.js is unavailable or cannot parse the caption generator;
- visible browser control is unavailable for YouTube Studio;
- the job root is not writable or free disk space is insufficient for the planned outputs;
- the user has not completed or cannot identify the full manual export set;
- the user has not completed the manual YouTube file drop, or the visible upload entries do not reconcile exactly to the eleven expected outputs.
