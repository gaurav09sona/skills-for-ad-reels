---
name: generate2dsprite
description: "Generate and postprocess 2D game sprites, animation sheets, transparent props, FX, projectiles, portraits, and cutout or paper-doll character parts. Use when Codex needs image-generated visual assets plus deterministic cleanup, frame extraction, alignment, QC, or preview exports; keep engine integration separate."
---

# Generate 2D Sprites

## Purpose

Create the smallest useful 2D asset result from a natural-language request. Infer the asset plan, generate requested visual art with built-in image generation, and use bundled scripts only for deterministic cleanup, extraction, alignment, QC, and preview exports.

Keep engine integration separate. When working in a project with an asset contract, hand accepted candidates to the engine implementation skill rather than wiring runtime code here.

## Source Gate

Use this skill when new image generation or its deterministic postprocessing is the
chosen source workflow. Route runtime-ready assets directly to
`$godot-2d-implementation`. Keep user-supplied, purchased, hand-authored, Aseprite,
vector, procedural, or other project-native editable sources in their existing
workflow unless the user explicitly asks to generate a replacement.

## Direct Path

Use this for one icon, portrait, prop, projectile, or other static asset unless the project already requires a bundle:

1. Identify the intended scale, style/reference, framing, and alpha/background need.
2. Save the exact prompt beside the output and generate one candidate.
3. Inspect it at full size and intended gameplay/UI size.
4. Run postprocessing only when cleanup, alpha extraction, resizing, or format conversion is actually needed.
5. Return the candidate, prompt, and one decisive preview/check, then stop.

Do not create a bundle hierarchy, manifest, layout guide, GIF, contact sheet, or candidate set by default. Use the asset steps below for animation sheets, coherent families, cutout parts, extraction/alignment work, multi-file replacement, or release tasks.

## Choose An Asset Mode

| Need | Mode |
| --- | --- |
| One icon, portrait, prop, projectile, or static asset | `single_asset` |
| One coherent animated action | `action_grid` |
| Several related actions or related units | `asset_bundle` |
| Compact map-local or reusable prop set | `prop_pack` |
| Engine-required strip or mixed atlas | `delivery_atlas` after per-action QC |
| Replaceable body, outfit, grip, weapon, or attachment parts | `cutout_character` |

Read `references/modes.md` when sheet shape, frame count, bundle structure, processor mode, or an optional cross-action scale profile is unclear.

## Core Rules

- When image generation is chosen, use it only for new raw art or a requested AI
  replacement candidate. Keep repair/export of manual, Aseprite, vector, procedural,
  external-provider, or project-native sources in their existing workflow; keep
  engine integration in Godot. Do not fake requested final art with placeholder primitives.
- Write the creative prompt yourself and save the exact prompt before generation. Treat a missing saved prompt as failed provenance.
- Make any local visual reference visible with `view_image` immediately before generation; a path string is not visual context.
- Generate one coherent action or asset family per raw sheet. Build mixed engine atlases only after the component sheets pass QC.
- Use centered multi-row grids for animated bodies; keep body scale and the feet/bottom anchor stable. Generate detached or cell-expanding FX separately.
- Use a cross-action scale profile only for separately generated grounded actions of a high-value character after actual drift or when several actions make recurrence costly. Skip it for one sheet, airborne motion, deliberate squash/stretch, transformation, and detached FX.
- Match the target project's art style before applying pixel-art defaults.
- Treat an existing project art-direction contract and its accepted anchors as authoritative. Do not silently restyle them or treat a repeated seed/prompt as consistency proof.
- Use one deterministic cleanup path. If the image-generation workflow already produced correct alpha/background, do not repeat chroma cleanup in the sprite processor; use it only for remaining resize, alignment, extraction, or export work.
- Reject or regenerate frames that touch cell edges, drift materially in scale, lose identity, or break the requested motion/readability.
- Do not write generated candidates directly to a final-art folder.

Read `references/prompt-rules.md` only when reference handling, containment, action grids, or bundle prompting is non-obvious.

## Asset Steps

Use only the steps the asset needs. One output remains Direct. Use Bundle only when
several runtime outputs must stay mapped together, or selection/traceability must
survive a hard constraint, risky replacement, project rule, or release.

1. Infer the smallest asset plan.
   - Identify asset type, action, view, art style, reference role, expected runtime use, and whether the result is standalone or bundled.
   - For an existing project family, read the project's art-direction contract or established equivalent and identify the exact visible anchors, style version, gameplay scale, and invariants before prompting.
   - When the slice has `visual-brief.json`, use its selected `reference` and produce only `must_show` entries owned by `sprite`.
   - Use separate action grids for a controllable hero or other high-value multi-action character.
   - Use cutout mode only when the runtime needs replaceable semantic parts, outfits, grips, weapons, or skeletal attachments.

2. Choose generation shape.
   - Prefer `2x2` for short four-frame body actions and compact grids for longer body sequences.
   - Keep canonical directional locomotion, coherent long actions, prop packs, and tileset-like atlases as explicit exceptions.
   - Use one-by-one or wide cells for important, irregular, wide, tall, or collision-aligned props.
   - Use square prop packs only for compact assets sharing style, perspective, scale, and quality bar.

3. Prepare provenance and optional layout guidance.
   - For a multi-file bundle, create the output bundle and write `source/prompt-used.txt`; otherwise keep one `prompt-used.txt` beside the output.
   - Use `scripts/make_layout_guide.py` only when slot geometry needs help. The guide may define spacing and padding, never creative style, and must not appear in final art.

4. Generate the raw image.
   - State exact sheet shape, identity/style constraints, containment, safe padding, and background/alpha workflow.
   - For referenced work, state what identity, silhouette, palette, costume, material, or style must remain fixed.

5. Postprocess deterministically when the raw result requires it.
   - Resolve script paths relative to this skill folder, not the target project's working directory.
   - Run `scripts/generate2dsprite.py process` only for cleanup, extraction, alignment, normalization, or export work, with explicit input, target, mode, output directory, rows/columns, alignment, component policy, and `--prompt-file`.
   - Use `component-mode=largest` for body-only grids and `all` for deliberately detached FX/projectile/impact sheets.
   - For the optional grounded-character path, write one accepted reference with `--write-scale-profile`, then reuse it with `--scale-profile`; add `--max-profile-scale-drift` only when a real project tolerance should block the output.
   - Treat the legacy `build-prompt` subcommand as compatibility only; it is not the preferred creative workflow.

6. Review mechanical and visual QC.
   - Check frame count, alpha, edge touch, identity, scale, anchor, component filtering, action readability, and preview/GIF coherence.
   - For an existing project family, compare the candidate with accepted anchors at neutral and gameplay scale for silhouette, palette/value, projection, lighting, material language, detail density, and relative scale.
   - For a reference-matched slice, show the candidate at expected gameplay scale and record which required visual roles it fulfills; final composition remains an engine-level check.
   - Mechanical success does not establish final subjective quality.

7. Return the right bundle.
   - Standalone output: return the requested runtime-ready asset plus prompt and minimal QC/preview evidence.
   - Bundled output: follow an existing project contract. Without one, a prototype needs only the source/prompt, one named runtime candidate, and one preview; add a manifest only for a multi-file handoff that would otherwise be ambiguous, replacement without cheap Git rollback, or release traceability.
   - Hand off only the runtime form the consumer needs plus one useful preview.
     Processor-emitted frames, sheets, or GIFs are working outputs, not automatically
     required deliverables.

## Cutout Boundary

Cutout production owns semantic source parts and neutral assembly evidence, not engine animation or runtime promotion. Plan body parts, outfit parts, grip families, weapons/attachments, pivots, sockets, and draw order before generation. Keep a full-body gameplay asset separate from any HUD portrait requirement.

Read `references/cutout-character-pipeline.md` only for cutout/paper-doll production. Keep project-specific bones, weapon counts, frame thresholds, and promotion tools in the target project.

## Bundled Tools

- `scripts/generate2dsprite.py`: chroma cleanup, frame extraction, alignment, scale normalization, optional cross-action scale profiles, QC metadata, transparent sheet/frame output, and GIF export.
- `scripts/make_layout_guide.py`: deterministic grid-spacing and safe-padding guide.

## Output

Return only applicable items: runtime candidate, exact prompt/source, one decisive intended-scale check, processing/QC only when performed, and one remaining engine or human-review risk if material. Include manifest, art-direction, visual-brief, or sheet/part details only when those paths were actually used.
