# Generate Pixel Animation Asset

Languages: [English](./README.md) | [简体中文](./README.zh-CN.md)

`generate-pixel-animation-asset` is a Codex bridge skill for turning generated pixel sprite sheets into game-ready animation assets. It connects two complementary workflows:

- [0x0funky/agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge): generate and regularize 2D sprite sheets with transparent frames, GIF previews, and metadata.
- [Xsfeng0213/pixel-spritesheet-slicer](https://github.com/Xsfeng0213/pixel-spritesheet-slicer): repair, classify, crop, and export irregular sprite sheets into action folders and a runtime manifest.

The bridge decides when Forge output is already good enough and when to escalate to Slicer for explicit cut plans and visual QA.

## What It Produces

Typical final output:

```text
assets/
  frames/
    manifest.json
    idle/
      00.png
      01.png
    attack/
      00.png
      01.png
  previews/
    idle.gif
    attack.gif
    contact-sheet.png
```

The game should load `assets/frames/manifest.json` and the referenced transparent PNG frames. GIFs and contact sheets are preview/QA artifacts.

## Repository Setup

This repository keeps the two upstream projects as local clones under `.upstreams/`. They are ignored by git, so clone them after checking out this repo:

```powershell
New-Item -ItemType Directory -Force -Path ".\.upstreams" | Out-Null
git clone https://github.com/0x0funky/agent-sprite-forge.git ".\.upstreams\agent-sprite-forge"
git clone https://github.com/Xsfeng0213/pixel-spritesheet-slicer.git ".\.upstreams\pixel-spritesheet-slicer"
```

Install the Python image dependencies used by Forge and the bridge scripts:

```powershell
python -m pip install Pillow numpy
```

## Workflow

1. Use Forge to generate the raw image and process regular grids first.
2. Accept Forge output when frame labels, scale, anchors, edges, and preview GIFs pass visual review.
3. Escalate to Slicer when the sheet has uneven spacing, wrong action grouping, edge fragments, duplicate sprites, or effects that need `keepDistance`/`keepAll`.
4. Build or edit a Slicer cut plan, export frames, run margin checks, and inspect the contact sheet.
5. Generate preview GIFs and validate the final manifest package.

## Helper Scripts

Create a starter Slicer cut plan from Forge metadata:

```powershell
python .\scripts\forge_meta_to_cut_plan.py `
  --meta ".\runs\hero-idle\pipeline-meta.json" `
  --action idle `
  --speed 180 `
  --output ".\tmp\idle-cut-plan.json"
```

Generate preview GIFs from a Slicer-style manifest:

```powershell
python .\scripts\manifest_to_gifs.py `
  --frames-root ".\assets\frames" `
  --output-dir ".\assets\previews"
```

Validate the final asset package:

```powershell
python .\scripts\validate_animation_asset.py `
  --frames-root ".\assets\frames" `
  --gifs-dir ".\assets\previews"
```

For full command contracts, see [references/upstream-contracts.md](./references/upstream-contracts.md) and [references/output-contract.md](./references/output-contract.md).

## Installing As A Codex Skill

Copy or junction this repository into your Codex skills directory:

```powershell
$skillPath = (Resolve-Path ".").Path
New-Item -ItemType Junction `
  -Path "$env:USERPROFILE\.codex\skills\generate-pixel-animation-asset" `
  -Target $skillPath
```

Restart the Codex session after installing or updating the skill.
