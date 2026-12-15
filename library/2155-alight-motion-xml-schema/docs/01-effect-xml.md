# Effect XML Schema

> Location in APK: `assets/effects/*.xml`
> Count analyzed: **320 effect definitions**

The `<effect>` XML defines a single visual effect (blur, glow, distortion,
color adjustment, etc.) that can be applied to a layer. Effects are
referenced from inside `<scene>` files via their `id` (e.g.
`com.alightcreative.effects.shake2`).

## 1. Root element

```xml
<effect
    id="com.alightcreative.effects.lensflare"
    name="@am:string/effect_lensflare_name"
    desc="@am:string/effect_lensflare_desc"
    category="procedural"
    tags="procedural,raster,membersOnly"
    thumb="thumb/lensflare.webp"
    internal="true|false"
    experimental="true|false"
    deprecated="true|false"
>
```

### Required attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | string | Globally-unique effect ID, reverse-DNS style. **This is what `<scene>` files reference.** |
| `name` | string-ref \| literal | Display name. Usually a `@am:string/...` reference. |
| `category` | enum | One of: `3d`, `blur`, `color`, `distort`, `drawing`, `matte`, `opacity`, `other`, `procedural`, `repeat`, `text`, `transform` |

### Optional attributes

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `desc` | string-ref | — | Longer description shown in UI |
| `tags` | csv | — | Comma-separated tags for search/filter |
| `thumb` | path | — | Thumbnail image (relative to `assets/effects/thumb/`) |
| `internal` | bool | false | If true, effect is built-in (not user-installed) |
| `experimental` | bool | false | Hidden behind dev flag |
| `deprecated` | bool | false | Hidden from new projects |
| `overdraw` | bool | false | Whether effect overdraws layer bounds |

## 2. Optional `<strings>` block (inline localization)

Most effects use `@am:string/...` references, but some embed strings directly:

```xml
<strings>
  <locale lang="en">
    <string name="name">Glow</string>
    <string name="desc">Adds an outer glow around edges.</string>
  </locale>
  <locale lang="ja">
    <string name="name">グロー</string>
  </locale>
</strings>
```

## 3. `<params>` block — user-facing parameters

The `<params>` element contains child elements, each defining one user-adjustable
parameter. The element name **is** the parameter type.

### 3.1 `<texture>` — input image/buffer

```xml
<texture id="inputImg" srcType="content" />
<texture id="comp" srcType="comp" />
<texture id="xDistBuf" srcType="buffer" />
```

| Attribute | Values | Description |
|-----------|--------|-------------|
| `id` | string | GLSL uniform name (accessible as `inputImg.texture`, `inputImg.size`) |
| `srcType` | `content` \| `comp` \| `buffer` | Where the texture comes from |

- `content` = the layer's own pixels
- `comp` = the composition below the layer
- `buffer` = an intermediate render target (used for multi-pass)

### 3.2 `<spinner>` — numeric input with text box

```xml
<spinner
    id="amount"
    default="0"
    min="-180"
    max="180"
    step="0.1"
    label="@am:string/effect_param_angle"
    type="angle"
    ticks="-90,-45,0,45,90"
    snap="-135,-90,-45,0,45,90,135"
    logscale="1.5"
/>
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | Param name (used in GLSL & scene `<property>`) |
| `default` | ✅ | Default value |
| `min`, `max` | ✅ | Range bounds |
| `step` | optional | UI increment |
| `label` | optional | Display label |
| `type` | optional | `angle` \| `percent` \| `integer` (affects UI formatting) |
| `ticks` | optional | CSV tick marks shown on slider |
| `snap` | optional | CSV snap points |
| `logscale` | optional | If set, slider uses logarithmic scale with given base |

### 3.3 `<slider>` — slider-only numeric input

```xml
<slider
    id="pointCount"
    default="6"
    min="3"
    max="32"
    step="1"
    type="integer"
    label="@am:string/effect_param_num_points"
    ticks="3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20"
/>
```

Same attributes as `<spinner>`. Visually, `<slider>` shows only the slider
(no editable text box).

### 3.4 `<switch>` — boolean toggle

```xml
<switch id="mono" default="false" label="@am:string/effect_param_mono" />
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | Param name |
| `default` | ✅ | `true` or `false` |
| `label` | optional | Display label |

In GLSL, the value is exposed as `float` (0.0 or 1.0), **not** `bool`.

### 3.5 `<point>` — 2D point

```xml
<point id="position" default="250,-250" label="@am:string/effect_param_position" />
<point id="size" default="100,100" type="size" label="..." />
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | Param name |
| `default` | ✅ | `"x,y"` CSV |
| `type` | optional | `size` (treats values as pixel size, not position) |
| `label` | optional | Display label |

In GLSL, exposed as `vec2`.

### 3.6 `<color>` — color picker

```xml
<color id="color" default="#FF2D1EF6" label="@am:string/effect_param_color" alpha="false" />
<color id="tint"  default="#FFFFFFAA" alpha="true" />
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | Param name |
| `default` | ✅ | `#AARRGGBB` (8 hex digits — alpha first!) |
| `alpha` | optional | Whether user can pick alpha (default `true`) |
| `label` | optional | Display label |

**Color format is `#AARRGGBB`**, not `#RRGGBBAA`. This catches many
generators off guard.

In GLSL, exposed as `vec4` (premultiplied alpha).

### 3.7 `<selector>` — dropdown / radio group

```xml
<selector id="originType" default="3" style="radio" label="@am:string/effect_param_origin">
    <choice label="@am:string/effect_param_left"   value="0" />
    <choice label="@am:string/effect_param_right"  value="1" />
    <choice label="@am:string/effect_param_top"    value="2" />
    <choice label="@am:string/effect_param_bottom" value="3" />
</selector>
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | Param name |
| `default` | ✅ | Default `value` (string-form int) |
| `style` | optional | `radio` or `dropdown` |
| `label` | optional | Display label |

Children: one or more `<choice label="..." value="..." />`.

In GLSL, exposed as `float` (the integer value cast to float).

### 3.8 `<section>` — visual divider (not a param)

```xml
<section text="@am:string/effect_section_advanced" />
```

Inserts a heading in the parameter panel. Has no GLSL side.

### 3.9 `<int>` — raw integer (rare)

```xml
<int id="iterations" default="4" min="1" max="16" />
```

Used by a handful of multi-pass effects (e.g. `boxblur3.xml`).

## 4. `<passes>` block — multi-pass rendering

Some effects need multiple render passes (e.g. separable blur). Each pass
writes to a buffer declared as `<texture srcType="buffer">`:

```xml
<passes>
    <pass target="xDistBuf" />   <!-- Pass 1: write to xDistBuf -->
    <pass />                      <!-- Pass 2: write to default target -->
</passes>
```

The shader's `main()` runs **once per pass**. Inside the shader, you can
detect the current pass via the `acPass` uniform (an `int`).

## 5. `<shader>` block — GLSL source

```xml
<shader type="fragment" precision="high"><![CDATA[

    void main() {
        vec4 texColor = texture2DCv(inputImg.texture, acScreenNorm);
        gl_FragColor = texColor;
    }

]]></shader>
```

| Attribute | Values | Description |
|-----------|--------|-------------|
| `type` | `fragment` \| `vertex` | Shader stage. Fragment is by far the most common. |
| `precision` | `high` \| `medium` \| `low` | GLSL precision qualifier. Defaults to `high`. |

### Built-in uniforms and functions

These are injected by the Alight Motion runtime; you can use them without
declaration:

| Name | Type | Description |
|------|------|-------------|
| `acScreenNorm` | `vec2` | Screen-normalized UV (0..1) |
| `acLayerToScreen` | `mat4` | Layer-space → screen-space matrix |
| `acTime` | `float` | Time in seconds (for animated effects) |
| `acResolution` | `vec2` | Output resolution in pixels |
| `acPass` | `int` | Current pass index (0-based) |
| `texture2DCv(sampler, vec2)` | `vec4` | Alight's texture sampling helper (handles premul) |
| `getTexSize(vec2)` | `vec2` | Returns texture size for a `texture` param's `.size` |

Each `<texture id="X">` param is exposed in GLSL as a struct-like value
with `.texture` (sampler2D) and `.size` (vec2).

Each non-texture param is exposed as a uniform of its corresponding type
(`float`, `vec2`, `vec4`, etc.), named by its `id`.

## 6. Effect `<script>` block (rare)

A few effects (notably `omino`-style) embed JavaScript for procedural
property updates:

```xml
<script lang="js"><![CDATA[
    function update(props, time) {
        return { amount: Math.sin(time * props.speed) * props.mag };
    }
]]></script>
```

Same JS engine as `<shape>` scripts (see `02-shape-xml.md`).

## 7. Complete example: a minimal effect

```xml
<?xml version='1.0' encoding='UTF-8' ?>
<effect id="com.example.myeffect" name="My Effect" category="color">

    <params>
        <texture id="inputImg" srcType="content" />
        <spinner id="amount" default="0.5" min="0" max="1" step="0.01"
                 label="Amount" type="percent" />
        <color id="tint" default="#FF00FF00" alpha="true" label="Tint" />
        <switch id="invert" default="false" label="Invert" />
    </params>

    <shader type="fragment" precision="high"><![CDATA[
        void main() {
            vec4 c = texture2DCv(inputImg.texture, acScreenNorm);
            if (invert > 0.5) c = vec4(1.0) - c;
            c.rgb = mix(c.rgb, c.rgb * tint.rgb, amount);
            c.a *= tint.a;
            gl_FragColor = c;
        }
    ]]></shader>

</effect>
```

## 8. Reference: all observed top-level tags inside `<effect>`

| Tag | Frequency | Purpose |
|-----|-----------|---------|
| `<params>` | 314 | Parameter declarations |
| `<shader>` | 307 | GLSL source |
| `<strings>` | 121 | Inline localization |
| `<passes>` | 49 | Multi-pass config |
| `<script>` | 45 | JS for procedural updates |
| `<tip>` | 30 | UI tooltip text |

(Frequencies from the 320 effect files analyzed.)

## 9. Next steps

- For the project/scene format that *uses* these effects → [`03-scene-project-xml.md`](03-scene-project-xml.md)
- For full param-type reference → [`04-param-types.md`](04-param-types.md)
- For GLSL details → [`06-shaders-glsl.md`](06-shaders-glsl.md)
- For the full effect catalog → [`../catalog/effects.md`](../catalog/effects.md)
