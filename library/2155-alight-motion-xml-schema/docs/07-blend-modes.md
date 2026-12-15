# Blend Modes Reference

> Complete reference for all 29 blend modes used in Alight Motion scenes.

## 1. Overview

Blend modes determine how a layer's pixels are combined with the
pixels below it. Alight Motion supports 29 blend modes, each
identified by:

- An **ordinal** (integer 0–28) — used in some internal storage
- A **string id** (e.g. `"multiply"`) — used in scene XML `<blendMode>` elements
- An **effect ID** (e.g. `com.alightcreative.blend.multiply`) — used by
  the runtime to dispatch to the right GLSL shader

## 2. Full table (extracted from `BlendingMode.java`)

| Ordinal | String ID | Effect ID | Uses backing store | Notes |
|---------|-----------|-----------|--------------------|-------|
| 0 | `normal` | — | no | Default |
| 1 | `multiply` | `com.alightcreative.blend.colormultiply` | yes | |
| 2 | `screen` | — | no | Hardcoded |
| 3 | `mask` | — | no | Stencil-style mask |
| 4 | `clipping-mask` | — | no | Like Photoshop clipping mask |
| 5 | `exclude` | — | no | Inverse mask |
| 6 | `diff` | `com.alightcreative.blend.diff` | yes | |
| 7 | `exclusion` | `com.alightcreative.blend.exclusion` | yes | |
| 8 | `lighten` | `com.alightcreative.blend.lighten` | yes | |
| 9 | `darken` | `com.alightcreative.blend.darken` | yes | |
| 10 | `lighter-color` | `com.alightcreative.blend.lightercolor` | yes | |
| 11 | `darker-color` | `com.alightcreative.blend.darkercolor` | yes | |
| 12 | `color-burn` | `com.alightcreative.blend.colorburn` | yes | |
| 13 | `linear-burn` | `com.alightcreative.blend.linearburn` | yes | |
| 14 | `color-dodge` | `com.alightcreative.blend.colordodge` | yes | |
| 15 | `linear-dodge` | `com.alightcreative.blend.lineardodge` | yes | |
| 16 | `overlay` | `com.alightcreative.blend.overlay` | yes | |
| 17 | `soft-light` | `com.alightcreative.blend.softlight` | yes | |
| 18 | `hard-light` | `com.alightcreative.blend.hardlight` | yes | |
| 19 | `soft-overlay` | `com.alightcreative.blend.softoverlay` | yes | AM-specific |
| 20 | `vivid-light` | `com.alightcreative.blend.vividlight` | yes | |
| 21 | `linear-light` | `com.alightcreative.blend.linearlight` | yes | |
| 22 | `pin-light` | `com.alightcreative.blend.pinlight` | yes | |
| 23 | `hue` | `com.alightcreative.blend.hue` | yes | HSL blend |
| 24 | `saturation` | `com.alightcreative.blend.saturation` | yes | HSL blend |
| 25 | `color` | `com.alightcreative.blend.color` | yes | HSL blend (hue+sat) |
| 26 | `luminance` | `com.alightcreative.blend.luminance` | yes | HSL blend |
| 27 | `subtract` | `com.alightcreative.blend.subtract` | yes | |
| 28 | `divide` | `com.alightcreative.blend.divide` | yes | |

## 3. "Uses backing store" meaning

When `usesBackingStore = true`, the runtime must **capture the composite
below the current layer into a separate texture** before running the
blend shader. This is more expensive but required for blends that
sample both top and bottom colors per-pixel (multiply, overlay, etc.).

Blend modes with `usesBackingStore = false` (Normal, Screen, Mask,
ClippingMask, Exclude) can be rendered directly without an intermediate
buffer — they're cheaper.

**Practical implication**: a scene with 20 overlay-blended layers will
be notably slower to render than 20 normal-blended layers.

## 4. Using blend modes in scenes

In a `<scene>` XML, blend mode is set via the `s` attribute on a layer:

```xml
<shape id="5" label="Glow" s=".plus" startTime="0" endTime="2000" fillType="color">
    ...
</shape>
```

Wait — `s=".plus"` is a shape reference, not a blend mode. The
relationship is:

### 4.1 For shape layers: `s` = shape short-name

```xml
<shape s=".rect" ... />      <!-- rectangle shape -->
<shape s=".circle" ... />    <!-- circle shape -->
<shape s=".star" ... />      <!-- star shape -->
```

See [`02-shape-xml.md`](02-shape-xml.md) for the shape catalog.

### 4.2 For all layer types: `<blendMode>` child

Blend mode is set via a `<blendMode>` child element on any layer
(shape, text, media, group):

```xml
<shape id="5" label="My Layer" startTime="0" endTime="2000"
       fillType="color" s=".rect">
    <blendMode value="overlay" />
    <fillColor value="#FFFF8800" />
</shape>
```

### 4.3 Implicit default

If no `<blendMode>` is specified, the layer uses **`normal`** (ordinal 0).

## 5. Effect-side blend mode selector

Many color/effects (e.g. `lensflare.xml`, `bloom.xml`) include their own
3-mode blend selector for how the effect's output is combined with the
layer:

```xml
<selector id="blendMode" style="dropdown" default="2" label="@am:string/effect_param_blendmode">
    <choice label="@am:string/effect_param_normal"   value="0" />
    <choice label="@am:string/effect_param_multiply" value="1" />
    <choice label="@am:string/effect_param_screen"   value="2" />
</selector>
```

This is **independent** of the layer's `<blendMode>`. The effect's
internal blend happens first (within the layer's pixel buffer), then
the layer's blend mode combines the result with what's below.

## 6. GLSL implementations

Each blend mode that has a `blendEffect` ID (all except Normal, Screen,
Mask, ClippingMask, Exclude) has a corresponding XML file in
`assets/effects/blend-*.xml`. These contain the actual GLSL.

### 6.1 Multiply (colormultiply)

```glsl
vec3 result = top * bot;
```

### 6.2 Screen

```glsl
vec3 result = 1.0 - (1.0 - top) * (1.0 - bot);
```

### 6.3 Overlay

```glsl
vec3 t = smoothstep(0.5, 0.5, bot);
vec3 result =
    t * (1.0 - (1.0 - 2.0 * (bot - 0.5)) * (1.0 - top)) +
    (1.0 - t) * (2.0 * bot * top);
```

### 6.4 Diff

```glsl
vec3 result = abs(top - bot);
```

### 6.5 Exclusion

```glsl
vec3 result = top + bot - 2.0 * top * bot;
```

### 6.6 Lighten / Darken

```glsl
vec3 result = max(top, bot);   // lighten
vec3 result = min(top, bot);   // darken
```

### 6.7 Hard light

```glsl
vec3 t = smoothstep(0.5, 0.5, top);
vec3 result =
    t * (1.0 - (1.0 - 2.0 * (top - 0.5)) * (1.0 - bot)) +
    (1.0 - t) * (2.0 * top * bot);
```

### 6.8 Soft light (Adobe formula)

```glsl
// Approximate Photoshop soft light
vec3 result = mix(
    bot + 2.0 * top * bot - bot * bot,
    1.0 - 2.0 * (1.0 - top) * (1.0 - bot),
    step(0.5, top)
);
```

### 6.9 Color burn / dodge

```glsl
// Color burn
vec3 result = 1.0 - (1.0 - bot) / max(top, vec3(0.001));
result = mix(vec3(0.0), result, step(0.0, top));

// Color dodge
vec3 result = bot / max(1.0 - top, vec3(0.001));
result = mix(vec3(1.0), result, step(1.0, top));
```

### 6.10 HSL blends (hue, saturation, color, luminance)

These convert both colors to HSL, swap one channel, convert back:

```glsl
// hue: take hue of top, sat/lum of bot
// saturation: take sat of top, hue/lum of bot
// color: take hue+sat of top, lum of bot
// luminance: take lum of top, hue/sat of bot
```

Implementation lives in `assets/effects/blend-hue.xml`,
`blend-saturation.xml`, `blend-color.xml`, `blend-luminance.xml`.

## 7. Selection guide

| You want... | Use |
|-------------|-----|
| Simplest combination | `normal` |
| Darken image | `multiply` / `darken` / `darker-color` / `color-burn` / `linear-burn` |
| Brighten image | `screen` / `lighten` / `lighter-color` / `color-dodge` / `linear-dodge` |
| High-contrast overlay | `overlay` / `soft-light` / `hard-light` / `soft-overlay` / `vivid-light` / `linear-light` / `pin-light` |
| Inversion / difference | `diff` / `exclusion` / `subtract` / `divide` |
| Color grading | `hue` / `saturation` / `color` / `luminance` |
| Masking | `mask` / `clipping-mask` / `exclude` |

## 8. Compatibility notes

- All 29 blend modes work on Android 7+ (API 24+, AM's minSdk).
- HSL-based modes (23–26) are noticeably slower on older GPUs.
- `clipping-mask` and `mask` use stencil buffer — only one active at a
  time per layer stack level.

## 9. Source

This table was extracted from
`com.alightcreative.app.motion.scene.BlendingMode` in the decompiled
APK. See [`09-app-internals.md`](09-app-internals.md) for the Java
enum source.
