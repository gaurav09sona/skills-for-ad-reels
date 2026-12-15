# game-sprite-animator

`game-sprite-animator` is a Codex skill for generating game-ready 2D sprite animation sheets from character references, game context, and user instructions.

It is a modified derivative of `hatch-pet`, adapted by `pixelsama` and distributed under Apache License 2.0.

## What it does

- Plans contextual animations with `animation_plan.json`
- Generates a canonical base sprite and grounded animation rows with `$imagegen`
- Extracts frames deterministically
- Validates atlas geometry and transparency
- Produces `spritesheet.png`, `spritesheet.webp`, `animations.json`, contact sheets, and preview videos

## Install

Copy this folder into your global Codex skills directory:

```text
~/.codex/skills/game-sprite-animator
```

Or clone the repository directly into `~/.codex/skills/`.

## Main entrypoints

- `SKILL.md`
- `scripts/prepare_sprite_run.py`
- `scripts/finalize_sprite_run.py`
- `scripts/derive_mirrored_row.py`

## License

This project is distributed under Apache License 2.0.

See:

- `LICENSE.txt`
- `NOTICE`
