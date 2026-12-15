# Stable Hatch Pet

`stable-hatch-pet` is a quality-focused companion skill for creating and repairing Codex v2 animated pets.

It builds on the official [`hatch-pet`](https://github.com/openai/skills/tree/main/skills/.curated/hatch-pet) workflow rather than replacing it:

- Use `hatch-pet` for the 8×11 v2 spritesheet contract, image-generation jobs, deterministic atlas assembly, look directions, and packaging.
- Use `stable-hatch-pet` to make motion intentional and stable before those assets are accepted and installed.

## Why this exists

An atlas can satisfy its dimensions and still feel wrong: a raised hand can shift the entire character sideways, a prop can appear without an understandable transition, a short row can try to fit too much action, or a WebP edge can retain chroma-key artifacts.

This skill adds quality gates for the issues that are visible in playback rather than only in metadata.

## Improvements over the base workflow

| Area | Stable Hatch Pet improvement |
| --- | --- |
| Motion design | Requires a per-state motion contract with entry, exit, loop boundary, and each frame's beat. |
| Frame budgets | Matches action complexity to the fixed Codex row frame count; simplifies actions that cannot read clearly. |
| Props | Requires an explicit staged, intentional-pop, or persistent lifecycle for every prop. |
| State transitions | Reviews `idle → state` and `state → idle` at normal pet size, not just the row loop. |
| Registration | Includes [`stabilize_pet_frames.py`](scripts/stabilize_pet_frames.py), which applies one lower-body-anchor translation per state so arms and props do not shift the character or cancel intentional within-row motion. |
| Pixel stability | Treats alpha flicker and chroma-key fringe as pipeline failures, with deterministic extraction fixes. |
| Packaging | Requires validation of the copied, installed WebP as well as the run artifact. |

## Typical use

```text
Use $stable-hatch-pet to create a pixel-art Codex pet with smooth action transitions and stable cross-state placement.
```

The skill stores a reusable [`motion-contract.md`](references/motion-contract.md) template in each pet run's QA directory before visual generation or repair.

## License

MIT. See [LICENSE](LICENSE).
