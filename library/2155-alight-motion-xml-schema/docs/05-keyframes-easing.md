# Keyframes & Easing Reference

> How animated values are encoded inside `<property>` elements in scenes.

## 1. Static vs animated properties

A `<property>` can be either:

**Static** — single value, no time variation:

```xml
<property name="amount" type="float" value="0.500000" />
```

**Animated** — multiple keyframes over time:

```xml
<property name="amount" type="float">
    <kf t="0.000000" v="0.000000" />
    <kf t="0.500000" v="1.000000" e="cubicBezier 0.42 0.0 0.58 1.0" />
    <kf t="1.000000" v="0.000000" />
</property>
```

A `<property>` element either has a `value` attribute OR contains `<kf>`
children — never both.

## 2. `<kf>` attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| `t` | float | ✅ | **Normalized time** in `[0, 1]` |
| `v` | string | ✅ | Value at this time (type-dependent format) |
| `e` | string | optional | Easing curve **into** the next keyframe |

### Time normalization

`t` is normalized to the layer's `startTime`–`endTime` window:

```
t_real = startTime + t * (endTime - startTime)
```

So `t="0.0"` = layer start, `t="1.0"` = layer end, `t="0.5"` = halfway.

A keyframe at `t="0.5"` with layer `startTime="0"` `endTime="2000"` is
at real time 1000ms.

### Value format by property type

| Property `type` | `<kf v="...">` format | Example |
|-----------------|-----------------------|---------|
| `float` | single number | `v="0.500000"` |
| `int` | integer | `v="42"` |
| `bool` | `0` or `1` | `v="1"` |
| `vec2` | `"x,y"` CSV | `v="100.000000,200.000000"` |
| `vec3` | `"x,y,z"` CSV | `v="1.0,0.5,0.0"` |
| `quat` | `"x,y,z,w"` CSV | `v="0.0,0.0,0.0,1.0"` |
| `color` | `#AARRGGBB` | `v="#FFFF8800"` |
| `size` | `"w,h"` CSV (same as vec2) | `v="100.0,100.0"` |

### Hex case

`#AARRGGBB` values may use lowercase or uppercase hex, but the parser is
case-insensitive. Generated files typically use uppercase.

## 3. Easing

The `e` attribute on a `<kf>` describes the **interpolation curve from
this keyframe to the next one**. (The last keyframe's `e` is ignored.)

### 3.1 Implicit linear

If `e` is omitted, interpolation is linear:

```xml
<kf t="0.0" v="0.0" />   <!-- linear into next -->
<kf t="1.0" v="1.0" />   <!-- ignored -->
```

### 3.2 Explicit linear

```xml
<kf t="0.0" v="0.0" e="linear" />
<kf t="1.0" v="1.0" />
```

### 3.3 Cubic bezier

The general form is `cubicBezier x1 y1 x2 y2` with 4 space-separated
floats. The four numbers define two control points in unit space
`(0,0)`→`(1,1)`:

```
e="cubicBezier 0.42 0.0 0.58 1.0"
```

- `(x1, y1)` = first control point (controls the start tangent)
- `(x2, y2)` = second control point (controls the end tangent)
- `(0, 0)` and `(1, 1)` are the implicit endpoints

This matches the CSS `cubic-bezier()` timing function exactly.

### 3.4 Common easings

| Name | cubicBezier | Graph |
|------|-------------|-------|
| Linear | (none) | straight line |
| Ease | `0.25 0.1 0.25 1.0` | gentle S-curve |
| Ease in | `0.42 0.0 1.0 1.0` | start slow, end fast |
| Ease out | `0.0 0.0 0.58 1.0` | start fast, end slow |
| Ease in/out | `0.42 0.0 0.58 1.0` | smooth S-curve |
| Ease in quad | `0.55 0.085 0.68 0.53` | quadratic in |
| Ease out quad | `0.25 0.46 0.45 0.94` | quadratic out |
| Ease in/out quad | `0.455 0.03 0.515 0.955` | quadratic S |
| Ease in cubic | `0.55 0.055 0.675 0.19` | cubic in |
| Ease out cubic | `0.215 0.61 0.355 1.0` | cubic out |
| Ease in/out cubic | `0.645 0.045 0.355 1.0` | cubic S |
| Ease in back | `0.6 -0.28 0.735 0.045` | overshoot below |
| Ease out back | `0.175 0.885 0.32 1.275` | overshoot above |
| Ease in/out back | `0.68 -0.55 0.265 1.55` | overshoot both ends |
| Ease in elastic | `0.895 0.03 0.685 0.22` | elastic pull-back |
| Anticipate | `0.5 -0.5 0.5 1.0` | wind-up before move |

### 3.5 Reverse-engineered real values

From `presets2021a.xml` (a real preset file):

```xml
e="cubicBezier 0.42 0.0 0.58 1.0"     <!-- ease in/out -->
e="cubicBezier 0.3780193 0.8363636 0.33816424 1.0"   <!-- custom ease out -->
e="cubicBezier 0.0 0.57272726 0.58 1.0"              <!-- custom ease in/out -->
e="cubicBezier 0.10650792 0.26363635 0.67126983 0.9909091"   <!-- near-linear -->
e="cubicBezier 0.6618358 0.0 0.62198067 0.16363639"          <!-- ease in -->
e="cubicBezier 0.08597886 0.48787883 0.58 1.0"               <!-- ease out, mild -->
```

The presence of "weird" fractions (0.8363636, 0.16363639) suggests the
AM UI lets users drag bezier control points freely; these are not
snapped to standard named easings.

## 4. Multi-component keyframe interpolation

For `vec2`, `vec3`, `color`, etc., each component is interpolated
**independently** using the same `e` curve. They share the same `t`
values across all components.

This means a color keyframe from `#FF000000` to `#FFFFFFFF` with
`e="cubicBezier 0.42 0 0.58 1"` interpolates R, G, B, and A all on the
same S-curve, in straight (non-premultiplied) space.

## 5. Looped animation pattern

To loop a value (e.g. rotation), simply end where you began:

```xml
<property name="rotation" type="float">
    <kf t="0.000000" v="0.000000" />
    <kf t="1.000000" v="360.000000" e="linear" />
</property>
```

For ping-pong loops:

```xml
<property name="amount" type="float">
    <kf t="0.000000" v="0.000000" />
    <kf t="0.500000" v="1.000000" e="cubicBezier 0.42 0 0.58 1" />
    <kf t="1.000000" v="0.000000" e="cubicBezier 0.42 0 0.58 1" />
</property>
```

## 6. Staggered keyframes (rhythm)

Multiple properties can share timing but offset values to create rhythm:

```xml
<!-- Layer 1 -->
<property name="location" type="vec2">
    <kf t="0.000000" v="0.000000,540.000000" />
    <kf t="0.500000" v="540.000000,540.000000" e="cubicBezier 0.42 0 0.58 1" />
</property>

<!-- Layer 2 starts when layer 1 ends -->
<property name="location" type="vec2">
    <kf t="0.000000" v="540.000000,540.000000" />
    <kf t="0.500000" v="1080.000000,540.000000" e="cubicBezier 0.42 0 0.58 1" />
</property>
```

(Use different layer `startTime` values to sequence these visually.)

## 7. Speed maps (advanced)

Some scenes encode **per-layer speed** as a property with multiple
keyframes. When >1 speed keyframe exists, AM bumps the format version to
`amver="108"`.

```xml
<property name="speed" type="float">
    <kf t="0.000000" v="1.000000" />
    <kf t="0.500000" v="0.500000" e="cubicBezier 0.42 0 0.58 1" />
    <kf t="1.000000" v="2.000000" />
</property>
```

This effectively speeds up/slows down the layer's own timeline. Use
sparingly — older AM versions will skip this.

## 8. Validation rules

- All `<kf>` in a `<property>` must have **strictly increasing** `t`
  values (equality is not allowed).
- First keyframe's `t` should be `0.0`, last should be `1.0`. Values
  outside `[0, 1]` are clipped by the runtime.
- `e` on the **last** keyframe is ignored.
- An empty `<property>` (no `value`, no `<kf>`) is invalid.

## 9. JSON equivalent (for mental model)

If you're coming from Lottie / Bodymovin, here's the mapping:

| Alight Motion | Lottie |
|---------------|--------|
| `<kf t="0.5" v="100" />` | `{t: 0.5, s: 100, e: [...]}` |
| `e="linear"` | `i: {x: [0.5], y: [0.5]}, o: {x: [0.5], y: [0.5]}` |
| `e="cubicBezier x1 y1 x2 y2"` | `i: {x: [x2], y: [y2]}, o: {x: [x1], y: [y1]}` |

Note the **swapped order**: AM's first control point is the "out" tangent
of the current keyframe; Lottie's `o` is also the out tangent. They
match if you read AM's `(x1,y1)` as Lottie's `o: {x, y}` and AM's
`(x2,y2)` as Lottie's `i: {x, y}`.
