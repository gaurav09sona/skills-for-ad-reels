# Animation Plan Reference

This skill does not use a fixed action set. Each run writes `animation_plan.json` and `sprite_request.json`.

Atlas fields:

- `cell_width`: frame width in pixels.
- `cell_height`: frame height in pixels.
- `columns`: maximum frames per animation row.
- `rows`: generated from `animations.length`.
- `width`: `columns * cell_width`.
- `height`: `rows * cell_height`.

Animation fields:

- `id`: short slug used in prompts, decoded row filename, frame folder, and manifest id.
- `row`: assigned by `prepare_sprite_run.py` from animation order.
- `frames`: used cells in that row; must be `<= columns`.
- `purpose`: contextual action description used in the row prompt.
- `durations_ms`: one duration per frame after normalization.
- `loop`: whether the game should loop this animation.
- `mirror.may_derive_from`: optional source animation id for explicitly approved horizontal mirror derivation.

Good contextual action examples:

- platformer: `idle`, `run`, `jump-start`, `fall`, `land`, `attack`, `hurt`.
- top-down RPG: `idle-south`, `walk-south`, `walk-east`, `cast`, `interact`, `damage`.
- enemy/NPC: `idle`, `patrol`, `alert`, `windup`, `strike`, `stunned`, `death`.
- cozy sim: `idle`, `walk`, `use-tool`, `pick-up`, `celebrate`, `sleepy`.
