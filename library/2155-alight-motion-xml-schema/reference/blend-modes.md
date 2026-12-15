# Quick Reference: Blend Modes

29 blend modes (extracted from `BlendingMode.java`).

## By category

### Basic (no backing store needed)
| # | ID | Notes |
|---|----|-------|
| 0 | `normal` | Default |
| 2 | `screen` | Hardcoded in renderer |
| 3 | `mask` | Stencil-style |
| 4 | `clipping-mask` | Photoshop-style clip |
| 5 | `exclude` | Inverse mask |

### Darken
| # | ID | Effect ID |
|---|----|-----------|
| 1 | `multiply` | `com.alightcreative.blend.colormultiply` |
| 9 | `darken` | `com.alightcreative.blend.darken` |
| 11 | `darker-color` | `com.alightcreative.blend.darkercolor` |
| 12 | `color-burn` | `com.alightcreative.blend.colorburn` |
| 13 | `linear-burn` | `com.alightcreative.blend.linearburn` |

### Lighten
| # | ID | Effect ID |
|---|----|-----------|
| 8 | `lighten` | `com.alightcreative.blend.lighten` |
| 10 | `lighter-color` | `com.alightcreative.blend.lightercolor` |
| 14 | `color-dodge` | `com.alightcreative.blend.colordodge` |
| 15 | `linear-dodge` | `com.alightcreative.blend.lineardodge` |

### Contrast
| # | ID | Effect ID |
|---|----|-----------|
| 16 | `overlay` | `com.alightcreative.blend.overlay` |
| 17 | `soft-light` | `com.alightcreative.blend.softlight` |
| 18 | `hard-light` | `com.alightcreative.blend.hardlight` |
| 19 | `soft-overlay` | `com.alightcreative.blend.softoverlay` |
| 20 | `vivid-light` | `com.alightcreative.blend.vividlight` |
| 21 | `linear-light` | `com.alightcreative.blend.linearlight` |
| 22 | `pin-light` | `com.alightcreative.blend.pinlight` |

### Inversion
| # | ID | Effect ID |
|---|----|-----------|
| 6 | `diff` | `com.alightcreative.blend.diff` |
| 7 | `exclusion` | `com.alightcreative.blend.exclusion` |
| 27 | `subtract` | `com.alightcreative.blend.subtract` |
| 28 | `divide` | `com.alightcreative.blend.divide` |

### HSL component
| # | ID | Effect ID |
|---|----|-----------|
| 23 | `hue` | `com.alightcreative.blend.hue` |
| 24 | `saturation` | `com.alightcreative.blend.saturation` |
| 25 | `color` | `com.alightcreative.blend.color` |
| 26 | `luminance` | `com.alightcreative.blend.luminance` |

## In scene XML

```xml
<shape ...>
    <blendMode value="overlay" />
</shape>
```

Default (omitted) = `normal`.

## Performance note

Modes marked "uses backing store" require an extra render pass (capture
composite below). Use sparingly on low-end devices.
