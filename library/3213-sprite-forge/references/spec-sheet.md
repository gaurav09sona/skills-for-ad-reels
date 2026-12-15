# Spec sheet (2D)

## Rundown template

    **Asset:** <name> (`<slug>`), <class>
    **Style:** <preset> · <art direction>
    **Canvas:** <w>x<h> px, <ppu> pixels per unit, transparent background <yes|no>
    **Palette:** <n colours max | free>   **9-slice border:** <px or none>   **Animation:** <frames> frames at <fps> | none
    **Candidates:** 2, you pick · or: your reference <path>
    **Output:** Assets/Generated/<slug>/v1/<slug>_v1.png + report.md
    **Generations:** ~<n> (2 candidates + 2 background removals + <variants> + <sheet 0|1>). Each blocks this session for up to a few minutes.
    Reply "go", or edit any line.

## Defaults per class

| Class | Examples | Canvas px | PPU | Transparent | Notes |
|---|---|---|---|---|---|
| icon | inventory item, ability, currency | 256x256 (512 for hero) | 256 | yes | reads at 64 px; strong silhouette, one focal shape |
| ui-element | button, panel, frame, bar | 512x256 button, 512x512 panel | 100 | yes | `borderPx` for 9-slice, flat interior so it stretches |
| character-sprite | player, NPC (side or 3/4 view) | 512x512 or height 256 for pixel | 100 (pixel: 16 to 32) | yes | neutral idle pose, feet on the bottom edge |
| prop-sprite | crate, tree, sign | 512x512 | 100 | yes | pivot at base for placed props |
| background | menu backdrop, stage | 1080x1920 portrait, 1920x1080 landscape | 100 | no | leave the safe-area band plain for UI |
| vfx-frame | hit spark, explosion frame | 256x256 | 100 | yes | additive-friendly on black or transparent |
| spritesheet | walk, idle, attack | frame 128x128 to 256x256 | as sprite | yes | 6 to 12 frames, 8 to 12 fps for pixel, 24 for smooth |

Pixel-art presets: canvas at the game's native pixel size (for example 32x32 or 64x64), PPU equal to the tile size, Point filter, no compression, palette limit from the project presets.

## Generation estimate

    generations = candidates (2) + background removals (2) + variants (recolour/edit/upscale, 0 to 2) + spritesheet (0 or 1)

Icons and UI elements are about 4. A character with a walk sheet is about 6.

## spec.json

    {
      "slug": "coin_icon",
      "name": "Gold coin icon",
      "assetClass": "icon",
      "style": "casual-glossy",
      "artDirection": "chunky gold coin, star emboss, warm highlight",
      "width": 256, "height": 256, "ppu": 256,
      "transparentBackground": true,
      "pixelArt": false,
      "maxColors": 0,
      "borderPx": 0,
      "frames": 0, "fps": 0,
      "candidates": 2,
      "notes": ""
    }

`maxColors` 0 means unlimited. `frames` 0 means a single sprite. Keep the shape flat; the checker parses it with JsonUtility.
