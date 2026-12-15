---
name: muse-visual-development
description: Create animation style bibles, consistent character designs, expression and pose sheets, locations, props, color scripts, and reusable visual references for Muse AI, the user's own agent. Use for visual development of animated films or videos, 2D/3D character continuity, environment design, asset preparation, reference-image generation, or correcting visual drift between shots.
---

# Muse Visual Development

Build a visual system that can survive many shots and revisions. Treat Muse as the user's agent; assume no proprietary Muse image, video, model, or rendering API.

## Establish the project inputs

1. Read the creative brief, current screenplay, supplied references, and any existing visual bible.
2. Preserve requested art direction, audience, character identity, aspect ratio, and delivery constraints.
3. Read `production.json` when available. Use the production contract in Muse Animation Director by locating the skill by its frontmatter name; do not depend on sibling directory names.
4. Identify the actual available image, drawing, modeling, and rendering tools. Read the relevant tool or skill instructions before generating or editing assets.
5. Choose a practical visual method: drawn 2D, cutout/rigged 2D, 3D, stop-motion-inspired, generative video, or a deliberate hybrid.
6. Infer minor design details and record them. Ask only when missing supplied assets or a major unresolved style choice prevents meaningful work.
7. Store project assets and state in the project directory, never in this installed skill. Use project-relative POSIX paths in portable records. Retain provider IDs separately and materialize external assets before adding local file paths to the manifest. Keep credentials and expiring signed URLs out of project records.

Use [continuity-and-asset-review.md](references/continuity-and-asset-review.md) for asset readiness and cross-shot review. Copy [visual-bible-template.md](assets/visual-bible-template.md) and [asset-record.template.json](assets/asset-record.template.json) when useful; replace their sample values.

## Define the visual language

Create one concise style contract covering:

- Shape language, proportions, silhouette, and level of simplification.
- Line treatment or surface/material behavior, texture, and detail density.
- Palette roles with explicit color references when important.
- Lighting logic, shadow treatment, depth, atmosphere, and contrast.
- Perspective, composition, lens/camera conventions, and background complexity.
- Motion characteristics that affect design: squash/stretch, joint range, deformation, stepped timing, or restrained acting.
- Emotional color progression across the film or episode.
- Elements that must remain invariant and variations permitted by scene context.

Express the style through observable attributes. When the user gives reference works or artists, extract useful visual characteristics without claiming the output reproduces their assets or technique exactly.

Select a coherent direction and develop it. Produce multiple concepts when requested or when a concrete unresolved decision benefits from comparison; do not make concept selection an automatic stopping point.

## Create stable identities

Assign persistent IDs such as `CHR001`, `LOC001`, `PROP001`, and `ASSET001`. Reuse existing IDs. Track a semantic entity separately from its image, model, texture, or costume variant.

For each principal character, record:

- Role, age portrayal where specified, body proportions, relative height, and silhouette.
- Face geometry, eye placement, hair or fur, distinguishing marks, and asymmetries.
- Costume, palette, accessories, and permitted scene-specific variants.
- Anatomical left/right details, dominant hand if story-relevant, and habitual posture.
- Expression range, readable poses, and limits of exaggeration.
- Character voice association and mouth shapes required by the chosen animation method.
- Features that must not drift and which design version governs current production.

Create reference coverage appropriate to the project: neutral full-body views, useful angles, facial expressions, key poses, scale comparisons, and details needed for important interactions.

Do not label a single front-view image a complete turnaround. Inspect generated multi-view sheets for changes in proportions, costume, anatomy, and accessory placement.

## Design locations and props for staging

For locations, define layout, entrances, exits, elevations, important landmarks, lighting direction, time-of-day variants, and character scale. Include a simple plan or staging description when geography drives the action.

For props, define dimensions relative to the character, grip/contact points, material, functional states, damage states, and ownership. Distinguish a state change from an accidental redesign.

Establish continuity anchors before producing many environments: doorway positions, window counts when visible, horizon/landmark placement, light sources, and the action axis.

Keep world-space geography separate from screen-left/screen-right. Handedness and asymmetrical markings must not flip merely because a camera angle changes.

Use `LOC001_DAY`, `LOC001_NIGHT`, or similar descriptive variants while retaining the parent `LOC001` identity in records. Preserve variant relationships rather than creating unrelated environments per shot.

## Generate and inspect real assets

1. Prepare the smallest set of references that resolves the intended generation or edit.
2. Confirm that the chosen tool supports the requested references, resolution, transparency, editing, or output format; use only documented parameters.
3. Separate stable design instructions from shot-specific action, framing, lighting, and environment.
4. Run the actual supported tool when the task requests generated art. A prompt, planned filename, or provider request is not a generated asset.
5. Inspect the returned image or render. Check identity, silhouette, color, anatomy, costume, layout, cropping, and usability at the intended shot scale.
6. Save the actual result, source inputs, prompt/settings available from the tool, design version, and review notes.
7. Correct a localized issue using a supported edit/reference workflow when practical. Do not regenerate an entire visual library for one accessory error.
8. Stop repeated retries when they no longer address a concrete defect. Report the remaining issue and use an appropriate alternative within the authorized scope.

Treat seeds, reference images, and repeated wording as aids to consistency, not guarantees. Compare outputs rather than assuming controls preserved identity.

If no asset-generation tool is available, finish the design bible, reference specification, and prompt package. Report that the media assets are still pending and identify the missing capability plainly.

## Prepare assets for the chosen animation method

### Drawn or cutout 2D

Define view coverage, line weight, palette, pose library, mouth/expression system, layer separation, occlusion, pivot points, and intended deformation. Check transparent edges and padding when layers need rotation or camera moves.

Do not claim a flat picture is an animation-ready layered rig. Distinguish concept art, separated artwork, rigged artwork, and a rig that has passed a motion test.

### 3D

Specify scale, proportions, materials, topology needs, joint/deformation requirements, expressions, and renderer/color conventions. When actual modeling or rigging tools are available, inspect the created files and test representative poses and lighting.

Distinguish concept sheets, meshes, textured models, rigs, and tested animation assets. Do not claim a 3D model exists because a reference image looks three-dimensional.

### Generative video

Prepare approved-for-production reference frames and identity descriptions matched to the model's actual reference capabilities. Include clean subject separation, relevant angles, and visible features that can be compared in motion.

Test a difficult but representative shot before scaling up: dialogue, a turn, a prop interaction, or multiple characters. Record observed strengths and failure modes for Muse Animator.

### Hybrid

Define boundaries between methods explicitly: which elements are rendered, generated, composited, or drawn, and how scale, perspective, palette, grain, and lighting are matched.

## Maintain the visual bible

Keep `visuals/visual-bible-vNNN.md` and `visuals/assets.json` as role-owned sidecars. Key every asset by its stable ID and design version.

Record the actual path or provider resource identifier, kind, purpose, parent entity, variant, dimensions where known, production status, source/provenance, generation settings available, and review findings.

Use planned/generated/reviewed/locked status accurately. Use `locked` for the version selected for current production under existing authorization; record user approval separately and only when explicitly given.

Maintain a contact sheet or equivalent comparison for major characters, recurring props, and related environments when visual tools permit it. Label temporary concepts clearly so they are not accidentally used as production references.

## Control visual revisions

1. Identify the exact changed feature and authoritative source.
2. Update the entity's design version and retain the preceding usable version.
3. List affected reference assets, shot IDs, rigs, textures, compositions, and continuity states.
4. Regenerate or repair only dependent items. Avoid invalidating unrelated sequences.
5. Coordinate costume, injury, weather, and time changes with the screenplay and continuity state.
6. Send proposed manifest changes to Muse Animation Director for sequential merging. When working alone, verify the current manifest before writing.

For a long film, lock reusable identities early, allow intentional scene variants, and checkpoint changes by sequence. Do not reload the full asset history for every shot; supply the selected references and necessary continuity facts.

## Review before handoff

Check identity across views, relative scale, silhouette readability, costume/prop continuity, layout, lighting consistency, composition safety, and asset readiness for the selected method.

Confirm files or resource identifiers resolve. Open generated art; test rigs or renderable assets when that is part of the request. Record checks that were not possible instead of treating them as passed.

Deliver the visual bible, selected asset records, actual generated references when available, and unresolved production constraints. Provide Muse Storyboard Artist and Muse Animator with the current design version, reference IDs, variation rules, and specific features to monitor.

Return a role handoff with `role`, `source_versions`, `affected_ids`, `artifacts`, `proposed_manifest_updates`, `checks`, `open_issues`, and `next_actions`. Use actual project-relative artifact paths, or null with a reason while work is pending. Keep proposed manifest updates separate from rich visual sidecar data.

State whether the handoff contains concepts, reviewed references, ready-to-animate assets, or a mix. Continue authorized production when capable; never describe planned imagery as completed film media.
