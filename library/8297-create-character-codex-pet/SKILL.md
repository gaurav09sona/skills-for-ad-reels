---
name: create-character-codex-pet
description: Create or revise a character-themed Codex Pet from reference images, with a mandatory one-sprite approval gate before producing animations. Use when a user asks to make, redesign, animate, package, or install a Codex Pet, especially when the character must remain readable at the default small size and visually stable across idle, hover, jump, movement, reaction, and cursor-look frames.
---

# Create Character Codex Pet

## Overview

Create a small, readable, character-faithful Codex Pet without the scale changes, vertical jitter, unclear poses, and direction mistakes that commonly appear in generated sprite animation.

Treat user approval of one default standing sprite as a hard gate. Never generate the complete animation set before that approval.

## Required References

Before generating images, read:
``
- `references/design-and-motion.md` for simplification, prompt construction, motion semantics, and direction rules.
- `references/qa-and-packaging.md` for visual inspection, measurable checks, repair strategy, and packaging.

When raster generation or editing is required, also follow the available `imagegen` skill.

## Workflow

### 1. Inspect the Environment

Locate:

- Character reference images and any user-approved art.
- Existing Pet assets that must be preserved or revised.
- The current Codex Pet format, cell size, row layout, validation tools, and installation path.
- Available Hatch Pet helper scripts or equivalent local utilities.

Do not assume format details from an older project when current helpers or examples can verify them.

### 2. Define the Visual Contract

Write a short working specification containing:

- The character's 4–6 indispensable identity cues.
- Face, expression, body proportion, palette, outline, and detail-density rules.
- Left/right asymmetries that must never be mirrored incorrectly.
- The intended default stance and emotional tone.
- Features to simplify or omit at small size.

Prefer silhouette, face, and large color blocks over costume completeness. Do not preserve detail that turns into noise at the default Pet size.

### 3. Create Exactly One Default Standing Sprite

This is a mandatory approval gate.

Generate only:

- One neutral, front-facing or slightly three-quarter, standing sprite.
- One transparent 192×208 cell, or the currently verified canonical cell size.
- One size-check image showing it at 100% and 50%.

Do not generate animation rows, cursor directions, an atlas, a ZIP, or an installed Pet yet. Do not overwrite an existing Pet.

Present the sprite and ask:

> この立ち絵で問題ないでしょうか。問題なければ、このデザインを基準に全動作を作成します。

Stop and wait for explicit approval. If the user requests changes, revise only this standing sprite and repeat the gate.

### 4. Freeze the Approved Canonical Design

After approval:

- Preserve the approved sprite as the canonical style and scale reference.
- Record its visible bounds, strong-alpha area, foot baseline, head width, overall proportion, and outline weight.
- Use the same reference for every generation and repair.
- Do not gradually re-interpret the character in later rows.

### 5. Generate Motions in Small Batches

Produce the verified standard state rows and cursor-look rows. Generate cardinal look anchors before intermediate directions.

For every row:

- Keep anatomical scale constant.
- Keep the foot baseline fixed when the action is planted.
- Express motion by pose, limbs, face, and controlled translation, not per-frame scaling.
- Vary expressions deliberately by state instead of reusing one irritated, sad, or tired face throughout the Pet.
- Unless the user requests another behavior, treat hover as a planted acknowledgement expressed through the hands, face, and a small head motion, without stepping, jumping, scale pulsing, or whole-body bobbing.
- Leave wide flat-color gutters between source poses.
- Regenerate only the affected row when generation joins adjacent poses or changes identity.

Do not mirror art when that would swap an eyepatch, accessory, hair feature, marking, or costume asymmetry.

### 6. Extract and Normalize

Use a clean, uniform chroma background when direct transparent generation is unreliable.

- Remove chroma before connected-component extraction when background variation would confuse segmentation.
- Despill edge pixels.
- Remove detached fragments and neighboring-pose contamination.
- Clear RGB values under fully transparent pixels.
- Normalize rows against the approved canonical scale, not against each row's own largest pose.

Canvas dimensions being equal do not prove that the character is equally large.

### 7. Inspect Before Delivery

Create:

- A full contact sheet.
- Per-state animated previews.
- A cursor-direction sheet in degree order.
- A 100% and 50% scale review.
- A metrics report using `scripts/inspect_sprite_frames.py`.

Use the metrics as evidence, not as a substitute for visual judgment. Reject visible shrinking, growth, baseline jitter, identity drift, unclear limb motion, back-facing cursor looks, stray fragments, and green or cyan color fringing in transparent previews.

Repair only the defective row or cell, then rerun all affected checks.

### 8. Package or Install When Requested

Packaging and installation are optional. Perform either only when the user requests it and only after visual and structural QA passes.

- Assemble the current verified spritesheet format.
- Validate metadata, dimensions, frame counts, and alpha handling.
- Create an archive, per-Pet README, or repository packaging layout only when the requested delivery format needs it.
- When packaging is requested, validate the archive contents and add a concise fan-made/provenance notice for third-party IP.
- When installation is requested, compare the delivered and installed hashes.

Report the delivered files, the installed location when applicable, validations performed, and any distribution caveats.

## Non-Negotiable Acceptance Rules

- One standing sprite is approved before bulk generation begins.
- The character remains readable at the default small size.
- The default expression is natural or gently cheerful, and expressions vary meaningfully by state without random frame-to-frame changes.
- Apparent character scale remains stable across states and frames.
- Planted actions do not bob vertically.
- Hover remains planted and uses a clear, cute hand, face, or head gesture unless the user requests another behavior.
- Jump height is created by pose and translation, never by shrinking the character.
- Cursor-look directions mean gaze direction, not body rotation.
- Character-specific asymmetries remain on the correct side.
- Transparent GIF previews have no green or cyan fringe when viewed on both light and dark backgrounds.
- Known visual defects are repaired before delivery or requested packaging.
