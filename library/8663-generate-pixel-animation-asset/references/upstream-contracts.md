# Upstream Contracts

## Local Sources

This bridge repo keeps the two upstream skill repositories as local clones under `.upstreams/` for inspection and command execution:

- `.upstreams/agent-sprite-forge`
- `.upstreams/pixel-spritesheet-slicer`

If those folders are absent, recreate them from the repo root:

```powershell
New-Item -ItemType Directory -Force -Path ".\.upstreams" | Out-Null
git clone https://github.com/0x0funky/agent-sprite-forge.git ".\.upstreams\agent-sprite-forge"
git clone https://github.com/Xsfeng0213/pixel-spritesheet-slicer.git ".\.upstreams\pixel-spritesheet-slicer"
```

## Agent Sprite Forge

Use Forge when the task begins from a prompt, reference image, or desired asset plan. Its `generate2dsprite` skill expects Codex to choose the asset type, action, view, grid, frame count, anchor, component mode, and prompt. The raw visual must come from built-in `image_gen`.

Run its processor after image generation:

```powershell
python ".\.upstreams\agent-sprite-forge\skills\generate2dsprite\scripts\generate2dsprite.py" process `
  --input ".\runs\hero-idle\raw.png" `
  --target player `
  --mode idle `
  --output-dir ".\runs\hero-idle" `
  --rows 2 `
  --cols 2 `
  --align feet `
  --shared-scale `
  --component-mode largest `
  --reject-edge-touch
```

Expected useful outputs:

- `raw-sheet.png`
- `raw-sheet-clean.png`
- `sheet-transparent.png`
- frame PNGs
- `animation.gif` or direction GIFs
- `prompt-used.txt`
- `pipeline-meta.json`

Bridge handoff: prefer `raw-sheet-clean.png` plus `pipeline-meta.json` as the Slicer input pair because the source boxes still match the original grid while the magenta background has already been made transparent.

## Pixel Spritesheet Slicer

Use Slicer when Forge output is not enough or when the source sheet was provided by the user. Slicer consumes a cut plan:

```json
{
  "source": "runs/hero-idle/raw-sheet-clean.png",
  "padding": 8,
  "actions": {
    "idle": {
      "speed": 180,
      "frames": [
        { "left": 0, "top": 0, "width": 512, "height": 512, "keepDistance": 58 }
      ]
    }
  }
}
```

Run:

```powershell
powershell -ExecutionPolicy Bypass -File ".\.upstreams\pixel-spritesheet-slicer\scripts\export-action-frames.ps1" `
  -PlanPath ".\tmp\cut-plan.json" `
  -OutputDir ".\assets\frames"

powershell -ExecutionPolicy Bypass -File ".\.upstreams\pixel-spritesheet-slicer\scripts\check-frame-margins.ps1" `
  -FramesRoot ".\assets\frames"

powershell -ExecutionPolicy Bypass -File ".\.upstreams\pixel-spritesheet-slicer\scripts\make-contact-sheet.ps1" `
  -FramesRoot ".\assets\frames" `
  -OutputPath ".\assets\previews\contact-sheet.png"
```

## Bridge Rules

- Use `component-mode largest` for body-only hero frames and `keepDistance` or `keepAll` for intentional detached effects.
- Keep slash arcs, projectiles, muzzle flashes, and impacts as separate assets unless the runtime explicitly supports wider per-action origins.
- Treat Slicer cut plans as editable drafts, not as proof of correctness. Inspect the contact sheet and revise rectangles.
- Preserve each upstream's role: Forge creates and regularizes; Slicer classifies, hand-crops, cleans fragments, and emits runtime folders.
