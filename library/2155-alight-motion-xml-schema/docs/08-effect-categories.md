# Effect Categories Reference

> All 12 effect categories used in the `category="..."` attribute of `<effect>`.

## Summary

| Category | Count | Description |
|----------|-------|-------------|
| `distort` | 46 | Geometric distortions (bend, warp, twirl, etc.) |
| `color` | 44 | Color adjustments (brightness, contrast, hue, etc.) |
| `procedural` | 39 | Generated patterns (clouds, noise, lens flare, etc.) |
| `blur` | 30 | Blurs and defocus (box, gaussian, motion, etc.) |
| `3d` | 26 | 3D-space effects (sphere, displacement, etc.) |
| `transform` | 25 | Layer transforms (move, scale, rotate, etc.) |
| `drawing` | 18 | Edge/outline effects (glow, stroke, etc.) |
| `matte` | 16 | Masking and keying (chroma, luma, etc.) |
| `opacity` | 11 | Opacity-related (fade, blink, etc.) |
| `repeat` | 7 | Repetition (tile, mirror, etc.) |
| `text` | 6 | Text-specific (typewriter, decode, etc.) |
| `other` | 3 | Misc |

Total: **281** categorized effects + **44** without `category` attribute
(blend modes, internal helpers). **315 effects total** in the catalog
(`catalog/effects.md`).

## 1. `distort` — Geometric distortions

Effects that move pixels around without changing colors.

| File | Effect ID | Notes |
|------|-----------|-------|
| `bend.xml` | `com.alightcreative.effects.bendwarp` | Bend layer along an arc |
| `warpblur.xml` | — | Blur + warp combined |
| `vortexblur.xml` | — | Spiral/vortex distortion |
| `wavewarp.xml` / `wavewarp2.xml` | — | Sinusoidal warp |
| `fisheye.xml` | — | Lens distortion |
| `twirl.xml` | — | Circular twist |
| `mirror.xml` / `mirror2.xml` | — | Mirror reflection |
| `kaleidoscope.xml` / `kaleidoscope2.xml` / `kaleidoscope3.xml` | — | Kaleidoscope split |
| `pinch.xml` | — | Pinch/bulge |
| `polar.xml` | — | Rect ↔ polar coords |
| `ripple.xml` | — | Water ripple |
| `spherize.xml` | — | Spherical projection |
| (28 more) | | |

**Common params**: `amount`, `radius`, `center`, `angle`, `scale`.

## 2. `color` — Color adjustments

Effects that modify pixel colors without moving them.

| File | Effect ID | Notes |
|------|-----------|-------|
| `brightness/` (folder) | — | Brightness/contrast variants |
| `coloradj.xml` | — | General color adjust |
| `colorbalance.xml` | — | White balance |
| `colorize.xml` | — | Tint to single color |
| `colortemperature.xml` | — | Warm/cool |
| `colortint.xml` | — | Color tint |
| `colortune.xml` / `colortune2.xml` | — | Color grading wheels |
| `channelmap.xml` / `channelmaphsv.xml` | — | Channel remap |
| `hsv/` (folder) | — | HSV adjust |
| `invert.xml` | — | Invert colors |
| `threshold.xml` | — | Binarize |
| `posterize.xml` | — | Reduce color steps |
| `gradient-map.xml` | — | Map luminance to gradient |

**Common params**: `amount`, `temperature`, `tint`, `saturation`,
`brightness`, `contrast`, `hue`.

## 3. `procedural` — Generated patterns

Effects that generate pixels from scratch (not just modifying input).

| File | Effect ID | Notes |
|------|-----------|-------|
| `clouds.xml` / `clouds2.xml` / `clouds3.xml` | — | Perlin noise clouds |
| `blocknoise.xml` / `blocknoise2.xml` | — | Block noise |
| `lensflare.xml` | `com.alightcreative.effects.lensflare` | Lens flare |
| `volumetric-clouds.xml` | — | Volumetric clouds |
| `starfield.xml` | — | Star field |
| `fractalwarp.xml` | — | Fractal warp |
| `voronoi.xml` / `voronoi2.xml` | — | Voronoi cells |
| `marble.xml` | — | Marble texture |
| `wood.xml` | — | Wood grain |
| `fire.xml` | — | Fire effect |

**Common params**: `seed`, `scale`, `speed`, `complexity`, `color`.

## 4. `blur` — Blurs

| File | Effect ID | Notes |
|------|-----------|-------|
| `boxblur.xml` / `boxblur2.xml` / `boxblur3.xml` | — | Box blur (multi-pass) |
| `gaussian.xml` | — | Gaussian blur |
| `lensblur.xml` / `lensblur2.xml` | — | Lens defocus |
| `motionblur.xml` | — | Motion blur |
| `zoomblur.xml` / `zoomblur2.xml` / `zoomblur3.xml` | — | Zoom blur |
| `radialblur.xml` | — | Radial blur |
| `tiltshift.xml` | — | Tilt-shift (depth of field) |
| `prismblur.xml` | — | Prism blur (rainbow) |

**Common params**: `radius`, `angle`, `quality`, `samples`.

Most blurs are **multi-pass** (use `<passes>` with horizontal+vertical
separation for performance).

## 5. `3d` — 3D effects

Effects operating in 3D space (often using `<orient>` params).

| File | Effect ID | Notes |
|------|-----------|-------|
| `s3d/` (folder, 17 effects) | — | Stereo 3D processing |
| `360-reorient-sphere.xml` | — | 360° sphere reorient |
| `vr/` (folder, 2 effects) | — | VR projection |
| `displacement/` | — | Displacement map |
| `volumetric/` | — | Volumetric lighting |

**Common params**: `<orient>` (3D orientation), `<xyz>` (3D position),
`depth`, `perspective`.

## 6. `transform` — Layer transforms

Effects that change a layer's transform (often used in presets for
"Transition In/Out" animations).

| File | Effect ID | Notes |
|------|-----------|-------|
| `move/` (folder, 3 effects) | — | Position move with anticipation |
| `transform.xml` | `com.alightcreative.effects.transform` | Master transform |
| `shake.xml` / `shake2.xml` | — | Camera shake |
| `wobble.xml` | — | Wobble |
| `bounce.xml` | — | Bounce |
| `wiggle.xml` | — | Random wiggle |
| `chromatic/` (folder) | — | RGB split |

**Common params**: `position`, `scale`, `rotation`, `anchor`, `alpha`.

## 7. `drawing` — Edge/outline effects

| File | Effect ID | Notes |
|------|-----------|-------|
| `glow.xml` | `com.alightcreative.glow` | Outer glow |
| `bloom.xml` | — | Bloom |
| `stroke/` (folder) | — | Outline stroke |
| `outline/` (folder) | — | Edge outline |
| `edge.xml` | — | Edge detection |
| `neon.xml` | — | Neon glow |
| `shadow.xml` | — | Drop shadow |

## 8. `matte` — Masking & keying

| File | Effect ID | Notes |
|------|-----------|-------|
| `chromakey/` (folder) | — | Green screen |
| `matte.xml` | — | Solid matte |
| `keylight.xml` | — | Color key |
| `luma.xml` | — | Luminance key |

## 9. `opacity` — Opacity effects

| File | Effect ID | Notes |
|------|-----------|-------|
| `blink.xml` / `blink2.xml` | — | Blink (opacity oscillation) |
| `fade.xml` | — | Fade in/out |
| `checker-dissolve.xml` | — | Dissolve via checkerboard |

## 10. `repeat` — Repetition

| File | Effect ID | Notes |
|------|-----------|-------|
| `repeat/` (folder) | — | Grid repeat |
| `tile.xml` | — | Tiling |
| `mirror-repeat.xml` | — | Mirror repeat |

## 11. `text` — Text-specific effects

| File | Effect ID | Notes |
|------|-----------|-------|
| `text/` (folder) | — | Text effects |
| `counter.xml` | `com.alightcreative.effects.counter` | Number counter |
| `textprogress.xml` | `com.alightcreative.effects.textprogress` | Text reveal |

These have `EffectType.TEXT` (not `SHADER`).

## 12. `other` — Misc

| File | Effect ID | Notes |
|------|-----------|-------|
| (varies) | — | Internal helpers |

## 13. Effects without a `category`

The 44 effects without a `category="..."` attribute are mostly:

- **Blend mode effects** (`blend-*.xml`, 24 of them) — invoked by the
  `BlendingMode` enum, not user-facing
- **Internal helpers** (`internal-*.xml`, 7 of them) — building blocks
  for compound effects
- **RGB utilities** (`rgb-*.xml`) — channel manipulation

These don't appear in the user-facing Effects browser.

## 14. Choosing a category for new effects

When writing your own effect XML:

- **Geometric pixel-moving?** → `distort`
- **Color-only change?** → `color`
- **Generates pixels from nothing?** → `procedural`
- **Softens / averages pixels?** → `blur`
- **Operates in 3D space?** → `3d`
- **Modifies transform?** → `transform`
- **Edge / outline / glow?** → `drawing`
- **Masking / keying?** → `matte`
- **Opacity / visibility?** → `opacity`
- **Repeats / tiles?** → `repeat`
- **Operates on text glyphs?** → `text`
- **None of the above?** → `other`

The `category` only affects UI grouping — it has no runtime semantic.
