# Parameter Types Reference

> Complete reference for all `<param>` element types used inside
> `<effect>` and `<shape>` `<params>` blocks.

## Summary table

| Element | GLSL type | JS type | Value format | UI |
|---------|-----------|---------|--------------|----|
| `<texture>` | sampler2D struct | — | (none, runtime) | (none) |
| `<spinner>` | `float` | `number` | single number | text box + slider |
| `<slider>` | `float` | `number` | single number | slider only |
| `<switch>` | `float` (0/1) | `boolean` | `true`/`false` | toggle |
| `<point>` | `vec2` | `{x,y}` | `"x,y"` | draggable point |
| `<color>` | `vec4` | `{r,g,b,a}` | `#AARRGGBB` | color picker |
| `<selector>` | `float` (int) | `number` | int (chosen `value`) | dropdown/radio |
| `<int>` | `int` | `number` | int | text box |
| `<section>` | — | — | (none) | visual divider |

## 1. `<texture>` — input texture

```xml
<texture id="inputImg" srcType="content" />
```

| Attribute | Required | Values | Description |
|-----------|----------|--------|-------------|
| `id` | ✅ | string | GLSL uniform name |
| `srcType` | ✅ | `content` \| `comp` \| `buffer` | Texture source |

### `srcType` semantics

| Value | What it provides |
|-------|------------------|
| `content` | The current layer's pixels (after upstream effects) |
| `comp` | The composite of everything below the current layer |
| `buffer` | An intermediate render target, declared in `<passes>` |

### GLSL access

```glsl
// A texture param "inputImg" is exposed as:
struct {
    sampler2D texture;
    vec2 size;
} inputImg;

vec4 color = texture2DCv(inputImg.texture, acScreenNorm);
vec2 pxSize = inputImg.size;
```

## 2. `<spinner>` — numeric input with text box

```xml
<spinner
    id="amount"
    default="0.5"
    min="0"
    max="1"
    step="0.01"
    label="Amount"
    type="percent"
    ticks="0,0.25,0.5,0.75,1"
    snap="0,0.5,1"
    logscale="2.0"
    enabled="true"
/>
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | GLSL uniform name |
| `default` | ✅ | Default value (number) |
| `min`, `max` | ✅ | Range bounds |
| `step` | optional | Drag increment |
| `label` | optional | UI label (string ref or literal) |
| `type` | optional | `angle` \| `percent` \| `integer` — affects UI formatting |
| `ticks` | optional | CSV tick positions shown on slider |
| `snap` | optional | CSV snap positions |
| `logscale` | optional | If set, slider is logarithmic with this base |
| `enabled` | optional | `true`/`false` — disables param in UI |

### `type` semantics

| Value | Display behavior |
|-------|------------------|
| (omitted) | Plain number |
| `angle` | Degree symbol `°`, allows negative |
| `percent` | Multiplied by 100, with `%` suffix |
| `integer` | No decimals, no slider scrub |

### `logscale` behavior

When `logscale="B"` is set (B is the log base), the slider position `p`
in [0,1] maps to value `v` as:

```
v = min * pow(max/min, p)        // logarithmic
```

Useful for blur radii and frequencies where fine control is needed at
the low end.

## 3. `<slider>` — slider-only numeric

Identical attributes to `<spinner>`. Visually, no text box — just a slider.

```xml
<slider id="pointCount" default="6" min="3" max="32" step="1"
        type="integer" label="Point Count"
        ticks="3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20" />
```

## 4. `<switch>` — boolean toggle

```xml
<switch id="mono" default="false" label="Mono" />
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | GLSL uniform name |
| `default` | ✅ | `true` or `false` |
| `label` | optional | UI label |
| `enabled` | optional | `true`/`false` |

**GLSL quirk**: exposed as `float` (0.0 or 1.0), NOT `bool`. This is so
the same uniform pipeline works for all params.

```glsl
if (mono > 0.5) { /* ... */ }
```

## 5. `<point>` — 2D point

```xml
<point id="position" default="250,-250" label="Position" />
<point id="size" default="100,100" type="size" label="Size" />
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | GLSL uniform name |
| `default` | ✅ | `"x,y"` CSV (both floats) |
| `type` | optional | `size` — treats as pixel size rather than position |
| `label` | optional | UI label |

GLSL: exposed as `vec2`. JS: exposed as `params.<id>.x`, `params.<id>.y`.

## 6. `<color>` — color picker

```xml
<color id="tint" default="#FF00FF00" alpha="true" label="Tint" />
<color id="solid" default="#FFFFFFAA" alpha="false" />
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | GLSL uniform name |
| `default` | ✅ | `#AARRGGBB` (8 hex digits — **alpha first!**) |
| `alpha` | optional | Whether user can edit alpha (default `true`) |
| `label` | optional | UI label |

### Color format: `#AARRGGBB`

Alight Motion uses **alpha-first** hex, opposite to CSS's `#RRGGBBAA`.

| Format | Example | Meaning |
|--------|---------|---------|
| `#AARRGGBB` | `#FFFF8800` | Fully opaque orange |
| `#80FF8800` | — | 50% transparent orange |
| `#FF000000` | — | Fully opaque black |

GLSL: exposed as `vec4` with **premultiplied alpha** (rgb *= a).

## 7. `<selector>` — dropdown / radio

```xml
<selector id="blendMode" style="dropdown" default="2" label="Blend Mode">
    <choice label="Normal"  value="0" />
    <choice label="Multiply" value="1" />
    <choice label="Screen"  value="2" />
</selector>
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | GLSL uniform name |
| `default` | ✅ | Default `value` (string) |
| `style` | optional | `radio` (vertical) or `dropdown` |
| `label` | optional | UI label |

Children: one or more `<choice label="..." value="..." />`.

In GLSL, exposed as `float` (the integer value). Use `int(value)` to
switch on it:

```glsl
int mode = int(blendMode + 0.5);
if (mode == 0) { /* normal */ }
else if (mode == 1) { /* multiply */ }
```

## 8. `<int>` — raw integer

Rare; used by some multi-pass effects for iteration counts.

```xml
<int id="iterations" default="4" min="1" max="16" />
```

Same attributes as `<spinner>` but always integer.

## 9. `<section>` — visual divider

```xml
<section text="Advanced" />
```

Not a parameter. Just inserts a heading in the param panel. Has no
effect on GLSL uniforms or scene `<property>` elements.

## 10. `<tip>` — tooltip text

```xml
<tip text="Try values between 0.3 and 0.7 for best results." />
```

Optional; adds a tooltip to the param panel. No GLSL/JS impact.

## 11. Cross-param enable logic: `enableTargets`

Some params are conditionally enabled based on another param's value.

```xml
<selector id="mode" default="0">
    <choice label="Off" value="0" />
    <choice label="On"  value="1" />
</selector>
<spinner id="amount" default="0.5" min="0" max="1"
         enableTargets="mode=1" />
```

`enableTargets` is a CSV of `paramName=value` conditions. All conditions
must be true for the param to be enabled.

## 12. Common patterns

### 12.1 Standard blend-mode selector

Most color effects include this verbatim:

```xml
<selector id="blendMode" style="dropdown" default="2" label="@am:string/effect_param_blendmode">
    <choice label="@am:string/effect_param_normal"   value="0" />
    <choice label="@am:string/effect_param_multiply" value="1" />
    <choice label="@am:string/effect_param_screen"   value="2" />
</selector>
```

Only 3 modes here (Normal/Multiply/Screen). For full 30-mode blend mode
set, see [`07-blend-modes.md`](07-blend-modes.md).

### 12.2 Standard alpha spinner

```xml
<spinner id="alpha" default="1.0" min="0.0" max="1.0" step="0.01"
         label="@am:string/effect_param_alpha" type="percent" />
```

### 12.3 Standard color

```xml
<color id="color" default="#FFFFFFFF" label="@am:string/effect_param_color" alpha="true" />
```

### 12.4 Standard texture inputs

```xml
<texture id="inputImg" srcType="content" />
<texture id="comp"     srcType="comp" />
```

Almost every shader effect starts with these two.
