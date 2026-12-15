# Verify checklist (2D)

## Automated (SpriteCheck.Run)

| Check | Pass condition | On fail |
|---|---|---|
| Canvas size | equals spec width and height | resize on import (max size) or regenerate at size |
| Sprite mode | Single, or Multiple for sheets | importer |
| Pixels per unit | equals spec | importer |
| Filter | Point when pixelArt, else Bilinear | importer |
| Mipmaps | off for sprites | importer |
| Alpha is transparency | on when transparentBackground | importer |
| Compression | None for pixel art; Compressed or HQ otherwise (warn) | importer |
| Border transparency | when transparentBackground: at least 98 percent of border pixels have alpha under 0.05 | background removal again |
| Content fill | content bounds cover 55 to 98 percent of the canvas on the longer axis (icons and characters) | regenerate or crop |
| Distinct colours | at most `maxColors` when set (colours bucketed to 4 bits per channel) | recolour or pixelate pass |
| Slices | sheet sprite count equals `frames` | re-slice in the importer |

## Visual rubric (review.png)

1. Silhouette still reads at 25 percent.
2. No white or dark fringe on the edges against the opposite background.
3. Style matches the preset (outline weight, shading, saturation).
4. UI elements: stretched sample shows no distorted corners or smeared interior.
5. Sheets: frames align (feet on the same line), no frame pops in size.

## Importer snippet (RunCommand)

    var imp = (TextureImporter)AssetImporter.GetAtPath(path);
    imp.textureType = TextureImporterType.Sprite;
    imp.spriteImportMode = frames > 0 ? SpriteImportMode.Multiple : SpriteImportMode.Single;
    imp.spritePixelsPerUnit = ppu;
    imp.filterMode = pixelArt ? FilterMode.Point : FilterMode.Bilinear;
    imp.mipmapEnabled = false;
    imp.alphaIsTransparency = transparent;
    imp.textureCompression = pixelArt ? TextureImporterCompression.Uncompressed : TextureImporterCompression.Compressed;
    imp.maxTextureSize = Mathf.Max(width, height);
    if (borderPx > 0) imp.spriteBorder = new Vector4(borderPx, borderPx, borderPx, borderPx);
    imp.SaveAndReimport();
