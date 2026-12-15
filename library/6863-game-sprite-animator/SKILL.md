---
name: game-sprite-animator
description: Generate game-ready 2D sprite animation sequences and spritesheets from game context, character descriptions, user instructions, and reference images. Use when Codex should plan context-appropriate actions, create a canonical base sprite, generate grounded animation row strips with $imagegen, then deterministically extract frames, remove chroma-key backgrounds, validate the atlas, produce contact sheets/videos, and output an engine-neutral animations.json manifest.
---

# Game Sprite Animator

Modified derivative notice: this skill is derived from `hatch-pet` and was modified by `pixelsama` (`pixelsama64@gmail.com`) on 2026-05-06. This derivative remains distributed under Apache License 2.0. Key modifications include generalized animation planning via `animation_plan.json`, configurable atlas dimensions, engine-neutral `animations.json` output, and removal of Codex pet-specific packaging.

## Purpose

Create reusable 2D game sprite animation assets without being locked to a fixed action set. This skill keeps the reliable hatch-pet production pattern:

1. Plan the animation set from the current game context and user intent.
2. Generate one canonical base sprite.
3. Generate each animation as a grounded horizontal row strip using `$imagegen`.
4. Deterministically extract frames, remove chroma key, validate geometry, compose the atlas, make QA media, and write an engine-neutral manifest.

The original `hatch-pet` skill is the source pattern only. Do not modify it and do not use Codex pet packaging for this skill.

## Animation Planning

Before running scripts, infer or write `animation_plan.json` from the current game context. Choose actions that fit the character, scene, mechanics, and user instruction. Do not force desktop-pet actions unless they fit the game.

Required shape:

```json
{
  "atlas": {
    "cell_width": 192,
    "cell_height": 208,
    "columns": 8
  },
  "animations": [
    {
      "id": "idle",
      "frames": 6,
      "purpose": "neutral breathing stance for this character",
      "durations_ms": [180, 120, 120, 140, 140, 220],
      "loop": true
    },
    {
      "id": "attack",
      "frames": 5,
      "purpose": "quick close-range slash with anticipation, strike, and recovery",
      "durations_ms": [90, 70, 80, 120, 160],
      "loop": false
    }
  ]
}
```

Rules:

- `id` must be a short slug such as `idle`, `walk-right`, `attack`, `hurt`, `cast`, or `celebrate`.
- `frames` must be `<= atlas.columns`; increase columns or reduce frames if needed.
- `purpose` is the authoritative action prompt for that row.
- `durations_ms` may be one positive integer or one value per frame.
- Optional mirror derivation is allowed only when visually appropriate:

```json
{
  "id": "walk-left",
  "frames": 8,
  "purpose": "leftward walk loop",
  "durations_ms": 120,
  "loop": true,
  "mirror": { "may_derive_from": "walk-right" }
}
```

## Workflow

Use `$imagegen` for visual generation. Load and follow:

```text
${CODEX_HOME:-$HOME/.codex}/skills/.system/imagegen/SKILL.md
```

Normal command sequence:

```bash
SKILL_DIR="/Users/pixelsama/Documents/News/AI/.agents/skills/game-sprite-animator"
python "$SKILL_DIR/scripts/prepare_sprite_run.py" \
  --asset-name "<Name>" \
  --description "<one sentence>" \
  --reference /absolute/path/to/reference.png \
  --animation-plan /absolute/path/to/animation_plan.json \
  --cell-width 192 \
  --cell-height 208 \
  --columns 8 \
  --output-dir /absolute/path/to/run \
  --asset-notes "<stable character/object description>" \
  --style-notes "<game art direction>" \
  --force
```

Then inspect ready jobs:

```bash
python "$SKILL_DIR/scripts/sprite_job_status.py" --run-dir /absolute/path/to/run
```

Generate `base` first. For every selected `$imagegen` source image:

```bash
python "$SKILL_DIR/scripts/record_imagegen_result.py" \
  --run-dir /absolute/path/to/run \
  --job-id <job-id> \
  --source /absolute/path/to/generated-output.png
```

After `base` is recorded, every row job must attach all input images listed by `sprite_job_status.py`, including the canonical base and row layout guide. The layout guide is for spacing only; reject outputs that copy guide boxes, labels, colors, or center marks.

If a target animation has `mirror.may_derive_from`, generate and inspect the source animation first. Mirror only after visual review confirms that flipping preserves identity, equipment, handedness, readable marks/logos, lighting semantics, and gameplay direction:

```bash
python "$SKILL_DIR/scripts/derive_mirrored_row.py" \
  --run-dir /absolute/path/to/run \
  --target-id walk-left \
  --source-id walk-right \
  --confirm-appropriate-mirror \
  --decision-note "<why mirroring is correct here>"
```

When all jobs are complete:

```bash
python "$SKILL_DIR/scripts/finalize_sprite_run.py" --run-dir /absolute/path/to/run
```

Expected outputs:

```text
run/
  sprite_request.json
  animation_plan.json
  imagegen-jobs.json
  prompts/
  decoded/
  frames/frames-manifest.json
  final/spritesheet.png
  final/spritesheet.webp
  final/animations.json
  final/validation.json
  qa/contact-sheet.png
  qa/review.json
  qa/run-summary.json
  qa/videos/*.mp4
```

## Visual Rules

- Preserve the same asset identity across all animations: proportions, face/design language, markings, palette, materials, equipment, props, and silhouette.
- Prefer animation poses over detached effects.
- Use flat chroma-key backgrounds in generated strips so deterministic scripts can remove backgrounds.
- Do not accept outputs with visible grids, labels, frame numbers, guide marks, text, UI, scenery, checkerboards, white/black backgrounds, shadows, glows, motion blur, detached effects, or slot-crossing poses unless the user explicitly requested a game effect and it remains inside the relevant frame slot.
- Treat deterministic validation as necessary but not sufficient; visually inspect `qa/contact-sheet.png` and preview videos before accepting.

## Repairs

If finalization fails frame QA:

```bash
python "$SKILL_DIR/scripts/queue_sprite_repairs.py" --run-dir /absolute/path/to/run
```

Regenerate only the reopened row jobs with `$imagegen`, record them with `record_imagegen_result.py`, then run `finalize_sprite_run.py` again.

## Acceptance Criteria

- `final/spritesheet.png` and `final/spritesheet.webp` match the configured atlas dimensions.
- Used cells are non-empty; unused cells are fully transparent.
- `final/animations.json` contains engine-neutral frame rectangles, durations, loop flags, and spritesheet filename.
- `qa/review.json` and `final/validation.json` have no errors.
- Contact sheet review confirms identity consistency and readable animation cycles.
- The original `hatch-pet` skill under `${CODEX_HOME:-$HOME/.codex}/skills/hatch-pet` remains untouched.
