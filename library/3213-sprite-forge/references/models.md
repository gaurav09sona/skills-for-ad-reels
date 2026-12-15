# 2D models through the Unity MCP

Commands on `Unity_AssetGeneration_GenerateAsset`: `GenerateSprite`, `GenerateImage`, `GenerateSpritesheet`, `RemoveSpriteBackground`, `RemoveImageBackground`, `UpscaleSprite`, `UpscaleImage`, `RecolorSprite`, `RecolorImage`, `EditSpriteWithPrompt`, `EditImageWithPrompt`. Pass `width` and `height`, a unique `savePath` ending in `.png`, and `referenceImageInstanceId` where an input image is needed (get the id with `AssetDatabase.LoadAssetAtPath<Texture2D>(path).GetInstanceID()` in a RunCommand). Verified 2026-09-24; re-run `GetModels` when an id errors.

| Use | modelId | Notes |
|---|---|---|
| Icons, loot, gems | `colorful-digital-icons`, `gem-icons-v2`, `game-ui-essentials-2` | bold outlines, read at small sizes |
| UI buttons, panels, frames | `game-ui-elements-flux` | supports 9-slice; `card-frames` for ornate borders |
| Stylized characters and props | `stylized-3d`, `anime-fantasy-characters-2`, `dark-anime-2` | pick by preset |
| Environments and backgrounds | `3d-platformer-environments-v2`, `rpg-environment` | GenerateImage at screen size |
| VFX frames | `vfx-hits` | hits and explosions |
| General purpose, strong prompt following | `gemini-3.1-flash`, `gpt-image-1-5`, `flux-2-dev`, `flux-2-pro`, `seedream-4-5` | edits, cleanups, unusual subjects |
| Pixelate pass | `scenario-image-transform` | converts a picked image to pixel art; run after the pick |
| Background removal | `photoroom-bg-removal` | RemoveSpriteBackground |
| Upscale | `scenario-upscale-v3`, `magnific-upscaler-precision`, `scenario-gemini-upscale` | only when below spec size |
| Recolour | `gpt-image-1-5-recolor` | palette reference image in, recoloured sprite out |
| Spritesheets and animated sprites | `video-kling-v3-i2v-standard`, `video-kling-v3-i2v-pro`, `video-seedance-2-5` | GenerateSpritesheet animates the picked sprite from a motion prompt; convert to `.anim` with the non-generative converter |

## Prompt scaffolds

Every candidate prompt ends with: `centered, whole subject in frame, plain flat background, no text, no watermark, no extra objects`. Background removal wants a clean edge, so ask for a solid contrasting background rather than transparency.

- casual-glossy: `<subject>, casual mobile game icon, glossy, bold dark outline, warm highlight, saturated colours, ` + suffix
- flat-vector: `<subject>, flat vector game sprite, two-tone shading, clean shapes, no gradients, ` + suffix
- pixel-16 / pixel-32: generate at 8x the canvas with `<subject>, pixel art game sprite, limited palette, chunky shapes, ` + suffix, then pixelate and downscale with Point filter
- hand-painted: `<subject>, hand-painted 2D game asset, soft brush shading, painterly edges, ` + suffix
- ui-clean: `<ui element>, mobile game UI, rounded corners, flat interior, subtle bevel, one accent colour, ` + suffix

Spritesheet motion prompts name the action, the direction, the loop and the frame count: `walk cycle, side view, loops seamlessly, 8 frames`.

## Known unknowns

Confirm on the first real run and edit this file: the exact `GenerateSpritesheet` parameters (frame count and fps fields), whether `RemoveSpriteBackground` sets alpha-is-transparency on import, and the credit cost per model.
