# Shape XML Schema

> Location in APK: `assets/shapes/*.xml`
> Count analyzed: **20 shape definitions**

The `<shape>` XML defines a vector shape (circle, rectangle, star, etc.)
that can be placed as a layer in a scene. Shapes are referenced from
`<scene>` files via the `s=".shapeName"` attribute on `<shape>` elements.

## 1. Root element

```xml
<shape
    id="com.alightcreative.shapes.star"
    name="@am:string/shape_star"
>
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | Globally-unique shape ID, reverse-DNS style. The short form (`.star`) is what scene files use in the `s` attribute. |
| `name` | ✅ | Display name (usually `@am:string/...` ref) |

## 2. `<params>` block — shape parameters

Same parameter element vocabulary as `<effect>` (see
[`01-effect-xml.md`](01-effect-xml.md#3-params-block--user-facing-parameters)).

Common param types in shapes: `<slider>`, `<spinner>`, `<point>`,
`<color>`, `<switch>`, `<selector>`.

Example (from `star.xml`):

```xml
<params>
    <slider id="pointCount" default="5" min="3" max="32" step="1"
            type="integer" label="@am:string/effect_param_num_points"
            ticks="3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32" />
    <spinner id="outerRadius" min="0" max="2000" default="100" step="1"
             label="@am:string/effect_param_radius_out" />
    <spinner id="innerRadius" min="0" max="2000" default="50" step="1"
             label="@am:string/effect_param_radius_in" />
    <spinner id="offsetAngle" min="-3600" max="3600" default="0" step="1"
             label="@am:string/effect_param_angle"
             ticks="45,90,135,180,225,270" type="angle" />
</params>
```

## 3. `<handle>` block — interactive resize handles

Handles are the small grips shown on the canvas when a shape layer is
selected. Each handle binds to one parameter.

```xml
<handle id="in"  param="innerRadius" type="radius" icon="grip" />
<handle id="out" param="outerRadius" type="radius" icon="grip" />
<handle id="a"   param="offsetAngle" type="angle"  icon="grip" />
```

| Attribute | Required | Description |
|-----------|----------|-------------|
| `id` | ✅ | Handle identifier (matches key returned by `getHandles()`) |
| `param` | ✅ | Which param this handle edits |
| `type` | ✅ | `x` \| `y` \| `xy` \| `radius` \| `angle` |
| `icon` | optional | Grip icon (`grip` is the default) |
| `invert` | optional | For x/y types: `x`, `y`, or `xy` — inverts axis |
| `lock-ratio` | optional | For `xy` types: keeps x=y while dragging |

### Example: rect.xml handles

```xml
<handle id="e"  param="size" type="x" />
<handle id="w"  param="size" type="x" invert="x" />
<handle id="n"  param="size" type="y" invert="y" />
<handle id="s"  param="size" type="y" />
<handle id="se" param="size" type="xy" lock-ratio="true" />
<handle id="ne" param="size" type="xy" invert="y" lock-ratio="true" />
<handle id="sw" param="size" type="xy" invert="x" lock-ratio="true" />
<handle id="nw" param="size" type="xy" invert="xy" lock-ratio="true" />
```

The 8 cardinal/intercardinal handles match standard design-tool
conventions.

## 4. `<script lang="js">` — procedural path generation

The shape's outline is **not** declared statically. Instead, a JavaScript
function `getPath(params)` returns a list of bezier segments that the
runtime renders via NanoVG.

```xml
<script lang="js"><![CDATA[

    function getHandles(params) {
        return {
            n:  [0, -params.size.y],
            s:  [0,  params.size.y],
            e:  [ params.size.x, 0],
            w:  [-params.size.x, 0],
            ne: [ params.size.x, -params.size.y],
            se: [ params.size.x,  params.size.y],
            nw: [-params.size.x, -params.size.y],
            sw: [-params.size.x,  params.size.y]
        };
    }

    function getPath(params) {
        let width  = params.size.x;
        let height = params.size.y;
        let cw = 0.551915024494 * width;
        let ch = 0.551915024494 * height;
        return [
            { in:[-cw,-height], p:[0,-height], out:[cw,-height] },
            { in:[width,-ch],   p:[width,0],   out:[width,ch]   },
            { in:[cw,height],   p:[0,height],  out:[-cw,height] },
            { in:[-width,ch],   p:[-width,0],  out:[-width,-ch] },
            {closed:true}
        ];
    }

]]></script>
```

### `getHandles(params)` — returns handle screen positions

Returns an object whose keys match `handle id`s. Each value is a
`[x, y]` pixel offset from the layer's transform origin.

Called every frame during editing (not during export).

### `getPath(params)` — returns the bezier path

Returns an **array of segment objects**:

```js
[
    { in: [x,y], p: [x,y], out: [x,y] },   // bezier segment
    { in: [x,y], p: [x,y], out: [x,y] },   // ...
    { closed: true }                         // terminator
]
```

| Field | Type | Description |
|-------|------|-------------|
| `p` | `[x, y]` | Anchor point (the on-curve point) |
| `in` | `[x, y]` | Incoming bezier control handle (relative to `p`) |
| `out` | `[x, y]` | Outgoing bezier control handle (relative to `p`) |
| `closed` | `true` | If present, closes the path. Must be the last element. |

The `0.551915024494` magic number in circle.xml is the standard
**circle-as-4-beziers** kappa constant (`(4/3)*tan(π/8)`).

### JavaScript runtime environment

- Standard ES5+ JavaScript (no Promises, no async)
- No `window`, `document`, or DOM
- `Math`, `JSON`, basic array/object literals all work
- Cannot access external state — pure function of `params`

## 5. Complete example: a minimal triangle shape

```xml
<shape id="com.example.triangle" name="Triangle">

    <params>
        <point id="size" label="Size" default="100,100" type="size" />
    </params>

    <handle id="e" param="size" type="x" />
    <handle id="w" param="size" type="x" invert="x" />
    <handle id="n" param="size" type="y" invert="y" />
    <handle id="s" param="size" type="y" />

    <script lang="js"><![CDATA[
        function getHandles(params) {
            return {
                n: [0, -params.size.y],
                s: [0,  params.size.y],
                e: [ params.size.x, 0],
                w: [-params.size.x, 0]
            };
        }

        function getPath(params) {
            let w = params.size.x;
            let h = params.size.y;
            return [
                { in:[0,0],    p:[0, -h],  out:[0,0]   },
                { in:[0,0],    p:[w,  h],  out:[0,0]   },
                { in:[0,0],    p:[-w, h],  out:[0,0]   },
                { closed: true }
            ];
        }
    ]]></script>

</shape>
```

## 6. All 20 built-in shapes

| Short name | Full ID | Description |
|------------|---------|-------------|
| `.arc` | `com.alightcreative.shapes.arc` | Arc / pie wedge |
| `.arrow` | `com.alightcreative.shapes.arrow` | Arrow |
| `.calloutrr` | `com.alightcreative.shapes.calloutrr` | Callout (rounded-rect body) |
| `.circle` | `com.alightcreative.shapes.circle` | Circle (4-bezier approximation) |
| `.line` | `com.alightcreative.shapes.line` | Line |
| `.moon` | `com.alightcreative.shapes.moon` | Crescent moon |
| `.multifoil` | `com.alightcreative.shapes.multifoil` | Multi-foil (trefoil, quatrefoil, etc.) |
| `.penta` | `com.alightcreative.shapes.penta` | Pentagon |
| `.pie` | `com.alightcreative.shapes.pie` | Pie wedge |
| `.plus` | `com.alightcreative.shapes.plus` | Plus / cross |
| `.poly` | `com.alightcreative.shapes.poly` | Regular polygon (n sides) |
| `.quad` | `com.alightcreative.shapes.quad` | Quadrilateral (4 free points) |
| `.rect` | `com.alightcreative.shapes.rect` | Rectangle |
| `.roundrect` | `com.alightcreative.shapes.roundrect` | Rounded rectangle |
| `.stamp` | `com.alightcreative.shapes.stamp` | Stamp (custom path) |
| `.star` | `com.alightcreative.shapes.star` | Star (n points, inner/outer radius) |
| `.teardrop` | `com.alightcreative.shapes.teardrop` | Teardrop |
| `.testshape` | `com.alightcreative.shapes.testshape` | Dev test shape |
| `.triangle` | `com.alightcreative.shapes.triangle` | Triangle |
| `.wideline` | `com.alightcreative.shapes.wideline` | Wide line (variable-width stroke) |

## 7. How shapes are used in scenes

In a `<scene>` file, a shape layer looks like this:

```xml
<shape id="5" label="My Star" startTime="0" endTime="2000"
       fillType="color" s=".star">
    <transform>
        <location value="540.000000,540.000000" />
    </transform>
    <fillColor value="#FFFF8800" />
    <property name="pointCount" type="float" value="5.000000" />
    <property name="outerRadius" type="float" value="200.000000" />
    <property name="innerRadius" type="float" value="100.000000" />
    <property name="offsetAngle" type="float" value="0.000000" />
</shape>
```

Note: in scenes, **all property values are stored as `type="float"`**,
even if the shape definition declares them as `integer`. The runtime
casts at the JS boundary.

See [`03-scene-project-xml.md`](03-scene-project-xml.md) for the full
scene schema.

## 8. Next steps

- For how shape layers appear in scenes → [`03-scene-project-xml.md`](03-scene-project-xml.md)
- For the param element vocabulary → [`04-param-types.md`](04-param-types.md)
- For the full shape catalog → [`../catalog/shapes.md`](../catalog/shapes.md)
