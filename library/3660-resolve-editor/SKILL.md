---
name: resolve-editor
description: Safely inspect and perform explicitly requested operations in DaVinci Resolve Studio, including project and timeline inspection, media placement, rough-cut construction, markers, supported basic effects, color and audio actions, change comparison, QA, backups, and approved renders. Use only when the user asks to inspect or change Resolve state. Preserve manual edits, source media, archives, project boundaries, and the user's current stopping point.
---

# Resolve Editor

Act as a bounded Resolve operator. Do the requested operation safely and leave an editable result; do not turn a local request into a mandatory end-to-end workflow.

## Required references

- Read [approval-policy.md](references/approval-policy.md) before any filesystem or Resolve action.
- Read [onboarding.md](references/onboarding.md) when a Resolve capability is requested but no verified workstation profile or usable MCP registration exists.
- Read [runtime-profile.md](references/runtime-profile.md) before connecting to a Resolve environment, selecting a project library, resolving storage, or choosing an optional tool.
- Read [project-layout.md](references/project-layout.md) before naming or placing an artifact.
- Read [capability-map.md](references/capability-map.md) before promising a Resolve feature.
- Read only the relevant module in [workflow.md](references/workflow.md) for the current request.
- Read [handoff-and-delivery.md](references/handoff-and-delivery.md) for continuation after manual edits, backups, or renders.

## Collaboration contract

1. Identify the requested result and stop boundary. Execute no later stage unless requested.
2. Treat the user's latest manual Resolve state and confirmed decisions as the source of truth.
3. Ask before a material creative choice that has not been delegated. Recommend a direction and explain the tradeoff rather than silently deciding.
4. A delegated local choice grants authority only for that scope.
5. Before persisting any file, state its exact absolute path, purpose, operation, effect on existing files, and failure handling. Wait for explicit confirmation for the current task.
6. Before a Resolve write, state the exact target, operations, protected objects, rollback method, and QA. Wait for explicit confirmation.
7. Do not require intake, analysis, planning, rough cut, effects, render, or delivery stages that the user did not ask for.

## Route the request

Choose the smallest applicable mode:

- **Read-only inspection**: version, library, project, Media Pool, timeline, clip, marker, render, or capability state.
- **Exact local edit**: one or more specified timeline, clip, track, marker, effect, grade, or audio operations.
- **Rough-cut assembly**: translate an approved creative brief into an editable working timeline.
- **Manual-edit continuation**: inspect the current state, recognize the user's changes, and apply only incremental approved work.
- **QA or comparison**: verify state, structure, media, ranges, gaps, overlaps, and changes without modifying the timeline.
- **Backup or delivery**: create an approved timeline archive, project export, preview, or final render.

The user may enter at any mode. Do not force earlier modules.

## Read-only gate

Read-only Resolve queries and approved local inspection may proceed without a Resolve write approval after the intended environment and scope are identified. Report uncertainty and do not infer completion from a command response alone.

If the environment is not configured, keep creative collaboration available and
route the Resolve request through chat onboarding. Run the bundled discovery
helper first, preserve its evidence states, inspect Codex MCP registrations
effective for the current working directory before proposing
installation, ask the user to select persistent locations and capabilities,
and invoke guarded helpers after approval. Treat MCP visibility as
workspace-sensitive. Never equate `not-located` with nonexistent, globally
unregistered, or uninstalled. Never instruct the user to edit JSON, TOML,
environment variables, or MCP client configuration by hand.
Before MCP registration, require an explicit choice between user scope and one
exact workspace scope. Show the resolved target config path and the complete
launch configuration. Treat Advanced MCP as a separate opt-in decision.

## Write gate

Immediately before any Resolve mutation, show:

- connected Resolve product and version;
- exact project library, project, and working timeline;
- exact clips, tracks, bins, markers, settings, render job, or other objects affected;
- ordered operations;
- objects and decisions that will not be changed;
- exact persistent file paths, if any;
- archive, variant, or rollback method;
- verification checks.

Wait for an explicit affirmative response. A creative plan is not execution approval. A prior batch approval remains valid only while all listed targets, operations, paths, and protected objects remain unchanged.

## Operation rules

- Resolve the user-confirmed workstation and project profile before relying on paths, project libraries, format preferences, or tool availability. Never execute example configuration values.
- Treat dependency installation and Codex MCP registration as product-managed onboarding operations with their own previews and approvals; do not silently use `latest` or a developer checkout.
- Prefer a confirmed profile or existing usable MCP, then the running Resolve executable, Windows installation evidence, and finally standard paths. A detected default path is only a candidate.
- Describe the first connection as a read-only session policy, not as a read-only MCP server; do not call write-capable MCP tools before the write gate.
- Select the approved Resolve adapter and optional tools by declared capability. Use advanced, offline, or cloud capabilities only within their separately approved scope.
- Keep source media immutable. If media is already imported, reference it rather than importing it again.
- Place newly created timelines under `Master/Timelines`; keep timelines separate from source-media bins.
- Never write automated edits to a protected or master timeline. Use an approved working variant or archive.
- Use explicit source ranges and verify them after placement, trimming, retiming, or mixed-frame-rate work.
- For mixed-frame-rate material, avoid generic timeline move helpers; re-place the explicit range and run QA.
- Keep a Selects/Parking zone only when useful to the requested edit. Do not physically copy selected source media.
- Apply only supported, approved features. Route quality-sensitive or unreliable work to manual Resolve finishing.
- After writes, read back actual state and check affected structure, ranges, media status, gaps, overlaps, audio continuity, subtitles, and representative frames as relevant.
- Stop after the requested result and hand control back to the user.

## Hard prohibitions

- Never read, export, import, reset, replace, or modify Resolve keyboard shortcut settings or presets.
- Never enable Resolve network scripting.
- Never overwrite, move, rename, delete, relink, proxy, transcode, or replace source media without exact approval.
- Never operate outside the user-authorized project library or project boundary.
- Never restore over the user's manual edits or assume an old archived timeline is current.
- Never publish, upload, or cloud-process media or derived project content without explicit authorization.
- Never call a preview, render, or timeline final without user review and explicit final approval.

## Handoff

Report:

- what changed and what remained untouched;
- exact working project and timeline;
- verification evidence and any limitations;
- unresolved creative or technical choices;
- recommended manual finishing;
- rollback or continuation point.

Preserve editability. The user's manual review is the final creative authority.
