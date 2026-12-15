---
name: image-to-codex-pet
description: Turn one or more supplied images into a Codex-compatible animated desktop pet package (`pet.json` + `spritesheet.webp`). Use when the user says Codex Pet, 桌宠, 桌面宠物, 图片生成桌宠, 把这张图做成宠物, custom pet, hatch pet, `spritesheet.webp`, or asks to convert character/photo/mascot art into a custom Codex pet. Requires the official `$hatch-pet` skill. Do not use for ordinary image editing or for building a separate Electron/Tauri desktop-pet application.
---

# Image to Codex Pet

## Goal

Convert the user's supplied image or images into a validated, locally installed Codex Pet while preserving the source character's identity and visual style.

A successful run produces:

```text
${CODEX_HOME:-$HOME/.codex}/pets/<pet-id>/
├── pet.json
└── spritesheet.webp
```

The final sprite atlas must satisfy the current Codex Pet contract described in `references/codex-pet-contract.md`.

## Required dependency

This skill is an image-first orchestrator around the official `$hatch-pet` skill.

1. Explicitly invoke `$hatch-pet` for visual generation, deterministic atlas assembly, animation previews, validation, repair, packaging, and cleanup.
2. Do not reimplement the hatch pipeline with ad-hoc image scripts.
3. Do not call an image API, image CLI, or third-party generator directly. `$hatch-pet` owns its `$imagegen` dependency and fallback rules.
4. If `$hatch-pet` is unavailable, invoke `$skill-installer` and ask it to install the curated `hatch-pet` skill. If the newly installed skill is not available until the next turn or session, report that fact and stop cleanly rather than creating a fake package.

## When this skill should not trigger

Do not use this skill when the user only wants:

- background removal, retouching, upscaling, recoloring, or another ordinary image edit;
- a static avatar, sticker, icon, or wallpaper;
- source code for an independent Electron, Tauri, Unity, Godot, or native desktop-pet app;
- a web animation that is not intended for the Codex Pet package format.

## Input handling

### Required input

At least one usable local image path or image attachment must be available.

- Use the actual path exposed by Codex. Never invent a path.
- Accept PNG, WebP, JPEG, GIF first frame, or another format readable by the installed image tools.
- Never overwrite or delete the user's source image.
- If no usable image exists, ask the user to attach or provide one image. This is the only missing input that should block the workflow.

### Multiple images

Assign explicit roles:

- **Primary identity reference:** determines species/body type, face, silhouette, proportions, outfit, markings, palette, and signature props.
- **Additional detail references:** may clarify alternate angles, small details, materials, or approved accessories.
- **Style reference:** affects rendering style only and must not replace the primary character identity.

When references conflict, the primary identity reference wins unless the user explicitly states otherwise.

### Infer missing metadata

Do not ask unnecessary questions. Infer these values when omitted:

- `pet_name`: derive from the user's text or the primary filename; otherwise choose a short friendly name.
- `pet_id`: lowercase ASCII kebab-case, safe as a folder name.
- `description`: one short sentence.
- `style_preset`: `auto`.
- `style_notes`: preserve the reference image's medium, line quality, palette, materials, and overall mood while simplifying details only as needed for readability in a `192x208` cell.

If the source is a photo and no style is specified, create a compact, reference-faithful mascot interpretation rather than a miniature photorealistic cutout.

## Identity lock

Treat the supplied image as the visual source of truth. Every animation row must preserve:

- species or body type;
- face shape and key facial features;
- hairstyle, ears, horns, tail, wings, or other defining anatomy;
- body proportions and overall silhouette;
- outfit shape and dominant colors;
- markings, materials, and signature props;
- rendering style, line weight, and palette.

Allowed variation is limited to pose, expression, orientation, and state-relevant motion.

Do not introduce readable text, logos, UI, scenery, detached symbols, floating effects, floor shadows, glow, motion blur, or new props unless the user explicitly requests an approved identity change and `$hatch-pet` permits it.

## User-visible progress

Keep a four-step checklist and update it as real artifacts are completed:

1. Preparing `<Pet>` from the reference image.
2. Locking `<Pet>`'s canonical look.
3. Generating and checking all animation states.
4. Packaging and validating `<Pet>` for Codex.

Do not mark a step complete before the corresponding file or QA result exists.

## Workflow

### 1. Preflight

1. Resolve every input image to an absolute path.
2. Check that each path exists and is readable.
3. Select the primary identity reference and record the role of every additional image.
4. Infer `pet_name`, `pet_id`, description, and style notes.
5. Read `references/codex-pet-contract.md` and `references/qa-checklist.md` before delegating.

When a concrete reference image is present, skip brand discovery and web research. The image is authoritative.

### 2. Build the hatch handoff

Use the structure in `references/handoff-template.md`. The handoff must include:

- the absolute path and role of every reference image;
- the inferred or user-supplied name and description;
- `style_preset=auto` unless overridden;
- a compact identity-lock sentence grounded in visible features;
- a statement that no brand discovery is needed;
- any explicit user-requested changes;
- the requirement to produce the full nine-state Codex Pet package, not a static image.

Do not claim details that are not visible in the source image. Mark uncertain details as “preserve as shown in the reference.”

### 3. Invoke `$hatch-pet`

Explicitly activate `$hatch-pet` and pass the complete handoff. Do not merely summarize what `$hatch-pet` would do.

Let `$hatch-pet` own:

- canonical base generation;
- row-specific image generation through `$imagegen`;
- layout guides and chroma-key selection;
- frame extraction and transparency cleanup;
- atlas composition;
- contact sheet and animation previews;
- deterministic validation;
- row-level repair;
- final package installation.

Require all nine states:

```text
idle
running-right
running-left
waving
jumping
failed
waiting
running
review
```

`running` means active task work or focused processing; it is not ordinary foot-running.

### 4. Verify the installed package

After `$hatch-pet` reports success, locate the installed package directory and run:

```bash
python "<this-skill-dir>/scripts/verify_pet_package.py" \
  "${CODEX_HOME:-$HOME/.codex}/pets/<pet-id>"
```

Treat a non-zero exit code as failure. The verifier checks the manifest, expected filenames, atlas dimensions, used cells, and transparency of unused cells when Pillow is available.

Also require `$hatch-pet`'s own deterministic validation and visual QA to pass. This wrapper's verifier is an additional packaging check, not a replacement for the official QA pipeline.

### 5. Repair the smallest failing scope

If validation or visual QA fails:

1. Preserve the canonical base and original references.
2. Send the exact failing row IDs and repair notes back through `$hatch-pet`.
3. Regenerate only the failing rows unless the canonical identity itself is wrong.
4. Re-run atlas composition, official validation, visual QA, and this skill's verifier.
5. Never hide an error by copying a good frame into all cells or by declaring a static row acceptable.

Block completion for:

- identity or style drift;
- incorrect atlas geometry;
- nontransparent backgrounds or unused cells;
- missing, blank, cropped, or overlapping frames;
- wrong facing direction;
- inert or semantically incorrect animation;
- guide marks, labels, borders, shadows, glows, dust, motion streaks, or detached effects;
- a package that does not actually exist at the reported path.

### 6. Report completion

Return a concise result containing:

```text
pet_id=<id>
pet_name=<display name>
primary_reference=<absolute path>
package_dir=<absolute path>
manifest=<absolute path>/pet.json
spritesheet=<absolute path>/spritesheet.webp
official_validation=pass|fail
visual_qa=pass|fail
wrapper_verification=pass|fail
```

Then summarize any user-requested deviations from the source image. Do not claim success unless all three checks pass and both package files exist.

## Hard rules

- Preserve the source image as the identity authority.
- Use `$hatch-pet` rather than duplicating its unstable internal scripts.
- Use `$imagegen` only through `$hatch-pet`.
- Produce the full Codex Pet package, not just concept art.
- Never overwrite or delete source references.
- Do not perform brand discovery when concrete image references are supplied.
- Do not build an unrelated desktop application.
- Do not accept a technically valid atlas with visible identity drift.
- Do not accept visually attractive art that violates the fixed Codex Pet geometry.
- Do not report paths that were not verified on disk.
