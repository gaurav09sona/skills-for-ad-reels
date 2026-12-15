# Output Contract

## Final Folder Shape

Use this shape unless the target engine already has a stronger convention:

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

## Manifest

The runtime manifest should be compatible with Pixel Spritesheet Slicer's output:

```json
{
  "source": "runs/hero-idle/raw-sheet-clean.png",
  "actions": {
    "idle": {
      "speed": 180,
      "frames": ["idle/00.png", "idle/01.png"]
    },
    "attack": {
      "speed": 90,
      "once": true,
      "effect": "slash",
      "frames": ["attack/00.png", "attack/01.png"]
    }
  }
}
```

Action metadata copied from the cut plan can include `once`, `effect`, and `className`. If the engine needs pivots, hitboxes, hurtboxes, or event timings, add a separate engine-specific manifest rather than overloading Slicer's minimal runtime manifest.

## Handoff Checks

- Each manifest action has at least one frame.
- Every referenced frame exists relative to `assets/frames`.
- Frame files are PNGs and have transparent backgrounds or alpha-capable modes.
- `speed` is in milliseconds per frame.
- One-shot actions such as `attack`, `impact`, `death`, and `cast-release` use `once: true` when the game should not loop them.
- GIFs/contact sheets are preview artifacts only; the game should load PNG frames plus manifest data.
