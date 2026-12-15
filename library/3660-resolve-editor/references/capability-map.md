# Resolve Capability Map

Treat capability as runtime evidence, not a permanent product promise. Resolve version, edition, operating system, active page, project state, MCP adapter, optional tools, media type, and exposed API surface can change the result.

## Runtime capability states

Classify each requested operation as:

- **Verified**: a read-only probe or equivalent evidence confirms support in the current environment.
- **Available with limitations**: invocation is possible, but parameters, media suitability, or quality require a protected variant and human review.
- **Unavailable**: the current environment does not expose a safe supported method.
- **Manual**: the operation depends on creative judgment or unsupported fine control and should be handed to the user.
- **Approval required**: support exists, but the necessary adapter, network access, file operation, or Resolve write has not been approved.

Do not convert an example, historical test, version number, or successful command response into `Verified` state.

## Common candidates for verification

These operations are often suitable for bounded automation when the current adapter confirms them:

- inspect Resolve version, product, project library, project, Media Pool, timeline, clip, marker, and render state;
- create approved bins, timelines, and tracks;
- reference or import media by an approved path;
- place clips with explicit source ranges;
- create an editable rough cut;
- add approved timeline or clip markers;
- inspect gaps, overlaps, missing media, and source-range issues;
- compare current and earlier inspected states;
- create approved variants or project backups;
- perform supported basic grade or version operations;
- place approved music, graphics, and overlay assets;
- configure, render, and locally verify an approved deliverable.

Probe the exact operation before relying on it.

## Quality-sensitive or frequently limited areas

Treat the following as limited until current evidence proves otherwise:

- stabilization and reframing quality;
- color analysis, matching, and final shot consistency;
- voice isolation amount and opaque audio controls;
- audio channel mapping for unusual source layouts;
- effect parameters and plug-in controls;
- automatic subtitle generation and language support;
- masks, tracking, object isolation, and AI selection;
- Fairlight automation, detailed fades, track gain, and fine mixing;
- restore testing that would require temporary project creation or deletion.

Use an archived or disposable variant, state the limitation, and require human review.

## User and project direction

Read aspect ratio, resolution, frame rate, language, delivery format, and allowed tools from the current project profile or ask the user. Do not assume horizontal, vertical, square, or any specific frame rate.

Resolve AI features are selective aids, not silent defaults. Each use needs a bounded scope, current capability evidence, rollback point, and human review.

## Revalidation triggers

Run a new read-only probe when:

- Resolve, the MCP adapter, an optional tool, or the operating system changes;
- a feature previously failed or reported partial support;
- the active project or media presents a materially different case;
- the operation depends on edition-specific, page-specific, AI, plug-in, or network behavior;
- the user asks for a capability not yet classified in the current environment.
