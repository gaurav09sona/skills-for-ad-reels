# Scene / Project XML Schema

> Location in APK: `assets/effects/presets/*.xml` (sample project files)
> Also: export format for user projects (`.xml` files shared/saved by the app)

The `<scene>` XML is **the actual project file format** that Alight Motion
exports and imports. When you "share" a project, this is what gets written.
When you import a preset pack, the same format is loaded.

This is the most important format for AI-driven generation: if you can
produce a valid `<scene>` XML, Alight Motion will open it.

## 1. Root element

```xml
<scene
    title="My Project"
    width="1080"
    height="1080"
    exportWidth="1920"
    exportHeight="1080"
    bgcolor="#FF000000"
    totalTime="72295"
    fps="30"
    modifiedTime="1606907860082"
    amver="146"
    ffver="101"
    am="com.alightcreative.motion/3.6.0"
    amplatform="ios"
>
```

### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `title` | string | Project title |
| `width`, `height` | int (px) | Canvas dimensions |
| `exportWidth`, `exportHeight` | int (px) | Export dimensions (can differ from canvas) |
| `bgcolor` | color `#AARRGGBB` | Background color |
| `totalTime` | int (centi-frames) | Total duration in units of 1/100 second |
| `fps` | int \| float string | Frames per second (stored as string; supports `29.97` etc.) |
| `modifiedTime` | long (ms epoch) | Last-modified timestamp |
| `amver` | int | Alight Motion format version (e.g. `146`, `147`, `166`) |
| `ffver` | int | "Future format" version (for forward-compat) |
| `am` | string | App identifier + version that produced the file |
| `amplatform` | `ios` \| `android` | Originating platform |

### `amver` version history (observed)

| amver | First seen in | Notable change |
|-------|---------------|----------------|
| 146 | AM 3.6.0 | Common baseline |
| 147 | AM 3.6.0 | Minor |
| 166 | AM 3.7.0 | Preset type marker |
| 106 | AM 5.x (current) | Current internal baseline |
| 107 | AM 5.x | Preset scene type |
| 108 | AM 5.x | Multi-keyframe speed map |

When **serializing**, AM picks `max(106, 107)` for preset-type scenes, or
`max(106, 108)` if any element has >1 speed keyframe. When **deserializing**,
versions 107 and 108 are downgraded to 106 for compatibility.

## 2. `<media>` — embedded media references

```xml
<media
    uri="am-internal:///2ABD87D81AB79ED66A53B0C5BA21F88255C6F92C.jpg"
    filename="2ABD87D81AB79ED66A53B0C5BA21F88255C6F92C.JPG"
    title="Seamless Tiling; c:OST"
    type="image/jpeg"
    size="279559"
    sig="2ABD87D81AB79ED66A53B0C5BA21F88255C6F92C"
    infoUpdated="1607063764602"
/>
```

| Attribute | Description |
|-----------|-------------|
| `uri` | `am-internal:///<sig>.<ext>` for embedded; or external URL/path |
| `filename` | Original filename |
| `title` | Display title (often includes a code like `c:OST`) |
| `type` | MIME type (`image/jpeg`, `image/png`, `video/mp4`, `audio/...`) |
| `size` | File size in bytes |
| `sig` | SHA-1 signature of file content (used as cache key) |
| `infoUpdated` | ms epoch when metadata was last refreshed |

When sharing a project, media files are typically bundled inside a
`.alight` package (zip) alongside the scene XML.

## 3. Layer types

A scene contains layers. Each layer is one of:

| Tag | Description |
|-----|-------------|
| `<shape>` | Vector shape layer (circle, rect, star, etc.) |
| `<text>` | Text layer |
| `<media>` (as child) | Image / video / audio layer |
| `<group>` | Group layer (contains nested elements) |
| `<drawing>` | Brush drawing layer |
| `<color>` | Solid color layer |

All layers share common attributes (below), then type-specific children.

### Common layer attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | int | Unique within scene |
| `label` | string | Display name (often includes preset code `c:XYZ`) |
| `startTime` | int (ms) | When layer becomes visible |
| `endTime` | int (ms) | When layer stops being visible |
| `fillType` | `color` \| `media` \| `gradient` | How the layer is filled |
| `s` | string | **Shape reference** (`.circle`, `.rect`, etc.) OR blend-mode int |

**Note on `s`**: for shape layers, this is the shape ID short form (e.g.
`.star`). For media/text layers, this can be a blend-mode integer (e.g.
`30`). The runtime disambiguates by layer type.

## 4. `<shape>` layer

```xml
<shape id="5" label="My Star; c:MYSTAR" startTime="0" endTime="2000"
       fillType="color" s=".star">
    <transform>
        <location value="540.000000,540.000000" />
        <scale value="1.000000,1.000000" />
        <rotation value="0.000000" />
        <anchor value="0.000000,0.000000" />
        <opacity value="1.000000" />
    </transform>
    <fillColor value="#FF3D4CF5" />
    <property name="pointCount" type="float" value="5.000000" />
    <property name="outerRadius" type="float" value="200.000000" />
    <property name="innerRadius" type="float" value="100.000000" />
    <property name="offsetAngle" type="float" value="0.000000" />
    <path d="M ..." />
    <effect id="com.alightcreative.effects.shake2" locallyApplied="true">
        <property name="mag" type="float">
            <kf t="0.0" v="0.0" />
            <kf t="0.5" v="100.0" e="cubicBezier 0.42 0.0 0.58 1.0" />
            <kf t="1.0" v="0.0" />
        </property>
    </effect>
</shape>
```

### Children

| Element | Description |
|---------|-------------|
| `<transform>` | Layer transform (location, scale, rotation, anchor, opacity) |
| `<fillColor>` | Solid fill color (when `fillType="color"`) |
| `<fillImage>` | Media reference (when `fillType="media"`) |
| `<gradient>` | Gradient def (when `fillType="gradient"`) |
| `<stroke>` | Stroke style |
| `<property>` | Shape param value (matches shape definition's `<params>`) |
| `<path>` | Override path (SVG-like `d` attribute) |
| `<effect>` | Effect applied to this layer |
| `<group>` | Nested group |

## 5. `<text>` layer

```xml
<text id="1" label="My Caption" startTime="0" endTime="2000"
      fillType="color"
      size="48.000000"
      font="googlefonts?name=Roboto&amp;weight=400"
      wrapWidth="632"
      align="center">
    <transform><location value="540.000000,540.000000" /></transform>
    <fillColor value="#FF7F7F7F" />
    <content>Hello, world!</content>
    <effect id="com.alightcreative.effects.textprogress" locallyApplied="true">
        ...
    </effect>
</text>
```

### Text-specific attributes

| Attribute | Description |
|-----------|-------------|
| `size` | Font size in px |
| `font` | Font spec: `googlefonts?name=<name>&weight=<weight>` or local path |
| `wrapWidth` | Wrap width in px |
| `align` | `left` \| `center` \| `right` |

The `<content>` element holds the literal text. Newlines are encoded as
actual newlines in the XML, not `\n`.

## 6. `<transform>` block

```xml
<transform>
    <location value="540.000000,540.000000" />
    <scale value="1.000000,1.000000" />
    <rotation value="0.000000" />
    <anchor value="0.000000,0.000000" />
    <opacity value="1.000000" />
</transform>
```

Each child can take either a `value` (static) or contain `<kf>` children
(animated).

## 7. `<effect>` block (inside a layer)

```xml
<effect id="com.alightcreative.effects.shake2" locallyApplied="true">
    <property name="angle" type="float" value="0.000000" />
    <property name="mag" type="float">
        <kf t="0.000000" v="500.000000" e="cubicBezier 0.6618358 0.0 0.62198067 0.16363639" />
        <kf t="0.677000" v="0.000000" />
    </property>
    <property name="seed" type="float" value="0.080000" />
</effect>
```

| Attribute | Description |
|-----------|-------------|
| `id` | Effect ID (matches the `<effect id="...">` in `assets/effects/`) |
| `locallyApplied` | `true` = applied before transform; `false` = after |

Each `<property>` provides a value for one of the effect's params. The
`name` matches the param `id`. The `type` is one of:

| `type` | Value format |
|--------|--------------|
| `float` | Single number `v="0.5"` |
| `int` | Integer |
| `bool` | `0` or `1` |
| `vec2` | `"x,y"` CSV |
| `vec3` | `"x,y,z"` CSV |
| `quat` | `"x,y,z,w"` quaternion CSV |
| `color` | `#AARRGGBB` |
| `size` | Same as vec2 |

A `<property>` either has a `value` attribute (static) or contains
`<kf>` children (animated). Mixing both is undefined.

## 8. `<kf>` — keyframe

```xml
<kf t="0.500250" v="0.000000" e="cubicBezier 0.10650792 0.26363635 0.67126983 0.9909091" />
```

| Attribute | Type | Description |
|-----------|------|-------------|
| `t` | float (0..1) | **Normalized time** within the layer's `startTime`–`endTime` |
| `v` | string | Value at this time (type-dependent format) |
| `e` | string | Easing curve (see below) |

### Easing format

The `e` attribute is one of:

| Value | Description |
|-------|-------------|
| (omitted) | Linear (default) |
| `linear` | Explicit linear |
| `cubicBezier x1 y1 x2 y2` | Cubic bezier easing with control points `(x1,y1)` and `(x2,y2)` in unit space |

The `cubicBezier` form takes 4 space-separated floats, defining the two
control points of a unit bezier. `(0,0)` and `(1,1)` are the endpoints.

Common easings encoded this way:

| Name | cubicBezier |
|------|-------------|
| Ease in/out (sin-like) | `0.42 0.0 0.58 1.0` |
| Ease in (cubic) | `0.42 0.0 1.0 1.0` |
| Ease out (cubic) | `0.0 0.0 0.58 1.0` |
| Ease in/out (back) | `0.68 -0.55 0.265 1.55` |

### Multi-component keyframes

For `vec2`, `vec3`, `color`, the `v` attribute contains comma-separated
components:

```xml
<kf t="0.0" v="0.000000,0.000000" />          <!-- vec2 -->
<kf t="0.5" v="1.0,0.5,0.0" />                 <!-- vec3 / color RGB -->
<kf t="0.5" v="#FFFF8800" />                   <!-- color hex -->
```

## 9. `<gradient>` block

```xml
<gradient
    type="linear"
    startColor="#FF17467A"
    endColor="#FF00FFB5"
    start="0.000000,0.000000"
    end="1.000000,1.000000"
/>
```

| Attribute | Values | Description |
|-----------|--------|-------------|
| `type` | `linear` \| `radial` \| `sweep` | Gradient type |
| `startColor`, `endColor` | `#AARRGGBB` | Endpoint colors |
| `start`, `end` | `"x,y"` in 0..1 | Gradient endpoints in normalized space |

Multi-stop gradients use child `<color>` elements (rare; see
`presets2021a.xml`).

## 10. `<bookmark>` — timeline marker

```xml
<bookmark t="22734" />
```

A non-rendering marker on the timeline at time `t` (ms). Used for
editor navigation; ignored at export.

## 11. Minimal valid scene

The smallest scene that Alight Motion will open:

```xml
<?xml version='1.0' encoding='UTF-8' ?>
<scene title="Minimal" width="1080" height="1920"
       bgcolor="#FF000000" totalTime="2000" fps="30"
       amver="106" ffver="101"
       am="com.alightcreative.motion/5.0.0" amplatform="android">
  <shape id="1" label="Hello" startTime="0" endTime="2000"
         fillType="color" s=".rect">
    <transform>
      <location value="540.000000,960.000000" />
    </transform>
    <fillColor value="#FFFF8800" />
  </shape>
</scene>
```

## 12. Versioning & compatibility

- AM is **forward-compatible**: older files open in newer AM.
- AM is **partially backward-compatible**: newer files may use features
  older AM doesn't understand. The `ffver` (future-format version) flag
  triggers graceful skipping of unknown elements.
- If you're generating files for **wide compatibility**, target
  `amver="106"`, `ffver="101"`, and avoid multi-keyframe speed maps.

## 13. Next steps

- For effect definitions (referenced by `<effect id="...">`) → [`01-effect-xml.md`](01-effect-xml.md)
- For shape definitions (referenced by `s=".xxx"`) → [`02-shape-xml.md`](02-shape-xml.md)
- For keyframe/easing deep-dive → [`05-keyframes-easing.md`](05-keyframes-easing.md)
- For working examples → [`../examples/scenes/`](../examples/scenes/)
