---
name: sprite-forge
description: >-
  Generate 2D game art for Unity with AI and verify it in the editor: sprites for characters and props, UI icons, 9-slice UI elements (buttons, panels, frames), backgrounds, VFX frames and spritesheet animations. Brief to rundown, concept candidates, background removal, variants (recolour, edit, upscale), spritesheet to AnimationClip, import settings (pixels per unit, filter, compression), a pixel-level check and a review sheet, then delivery with a report and improvement from feedback. Use it whenever the user asks for a sprite, icon, button, panel, 2D character, background, spritesheet, sprite animation, UI art or any 2D asset in a Unity project, or types /sprite-forge. Not for 3D meshes (asset-forge), audio (audio-forge) or tileable materials.
---

# sprite-forge

Same shape as asset-forge, for 2D: cheap thinking first, two human decisions, measured verification, feedback routed to the cheapest stage. The image models are already in the editor; credits and minutes are what this skill protects.

## Modes

Full run, **plan only** (`--plan` or "plan only": rundown and call list, no generation, preflight steps 1 and 4 only), **improve** (feedback on an asset under `Assets/Generated/<slug>/`), **own reference** (the user supplies an image: skip candidates, still remove the background).

## Stage 0: Preflight

1. One editor, right project (`Application.dataPath` through `Unity_RunCommand`).
2. `Unity_AssetGeneration_GetModels` non-empty, else the project is not linked to Unity Cloud; say so and stop.
3. `Unity_AssetGeneration_ManageInterrupted` List; resume or discard before new work.
4. Project config `Assets/Generated/_config/project.json` and `presets.md` (shared with asset-forge). Create the config on first use.
5. `Assets/Editor/SpriteForge/SpriteCheck.cs` installed and matching `assets/`; refresh; read the console.

## Stage 1: Brief to rundown (gate 1)

Fill the spec from `references/spec-sheet.md`: class, canvas size in pixels, pixels per unit, style preset, transparent background, palette limit for pixel styles, 9-slice borders for UI elements, frame count and frames per second for animations, candidates (2). Print the rundown with the generation estimate and the sentence that generation blocks the session for up to minutes per call; approval is the consent. Write `Assets/Generated/<slug>/spec.json`. Plan-only stops here after the call list.

## Stage 2: Candidates (gate 2)

1. Two candidates with `GenerateSprite` (icons, UI, characters) or `GenerateImage` (backgrounds), model and prompt scaffold from `references/models.md` and the preset, width and height from the spec. When two models suit the class, run one candidate on each; the pick then chooses a model as well as a design.
2. `RemoveSpriteBackground` on each unless the class is background. Pixel presets add `scenario-image-transform` (pixelate) as a pass after the pick, not before.
3. `scripts/contact_sheet.py` on the candidates; one image; the user picks or says what to change. One regeneration round is normal, a third means the brief or preset needs editing.

## Stage 3: Finish

- Variants: `RecolorSprite` with a palette image for colour swaps, `EditSpriteWithPrompt` for small changes, `UpscaleSprite` only when the canvas is below spec.
- 9-slice UI: generate with the 9-slice-capable UI model, then set the sprite border in the importer from the spec's `borderPx`.
- Spritesheet animation: `GenerateSpritesheet` on the picked sprite with the motion prompt and frame count, then the non-generative converter (tool name starts `Unity_AssetGeneration_ConvertSpri`) to make the `.anim`, then an animator controller if the brief needs one.
- Import settings through `Unity_RunCommand` on the `TextureImporter`: sprite mode single or multiple, pixels per unit, filter Point for pixel styles else Bilinear, compression per platform target, mipmaps off, alpha is transparency on, max size = canvas. Unique `savePath` for every generation.

## Stage 4: Verify

1. `SpriteForge.SpriteCheck.Run(texturePath, specPath, checkJsonPath)`: canvas size, importer settings, content bounds and fill, border transparency, distinct colours against the palette limit, slice count for sheets. Thresholds in `references/verify-checklist.md`.
2. `SpriteForge.SpriteCheck.RenderReview(texturePath, reviewPngPath)`: the sprite at 100, 50 and 25 percent on light and dark backgrounds in one PNG, no scene needed. For UI elements also show it stretched with the 9-slice borders.
3. Judge the review image against the visual rubric: silhouette at 25 percent, halo or fringe at the edges, style match, readable at icon size.
4. Auto-fix only importer settings. Anything else goes on the fix list.

## Stage 5: Deliver

    Assets/Generated/<slug>/spec.json
    Assets/Generated/<slug>/v1/<slug>_v1.png (+ .anim, .controller for animations)
    Assets/Generated/<slug>/v1/check.json  review.png  report.md

`scripts/report.py spec.json check.json --sheet review.png --out report.md`. Reply with the review image, pass or fail, the fix list and the asset path.

## Stage 6: Improve

| Feedback sounds like | Rerun from | Not this |
|---|---|---|
| wrong colours | RecolorSprite (3) | new candidate |
| fringe, halo, dirty edges | RemoveSpriteBackground again or EditSpriteWithPrompt "clean edges" | regenerate |
| blurry, too small | UpscaleSprite, or regenerate at the spec size if upscaling smears | recolour |
| shape, pose, silhouette wrong | Stage 2 candidates with the brief edited | edits |
| looks wrong in game (size) | pixels per unit or import size | regenerate |
| animation jitter, wrong motion | GenerateSpritesheet with a tighter motion prompt or fewer frames | new sprite |

New version folder each pass, old ones stay, stop after two passes on the same complaint.

## Reference map

- `references/spec-sheet.md`: rundown template, class defaults, spec.json schema, estimate formula.
- `references/models.md`: 2D model ids and commands, prompt scaffolds by preset.
- `references/verify-checklist.md`: thresholds, visual rubric, importer snippets.
- `assets/SpriteCheck.cs`; `scripts/contact_sheet.py`, `scripts/report.py`.
