# Quick Reference: Easing Types

## Serialization

The `e="..."` attribute on `<kf>` describes the curve INTO the next keyframe.

### Values

| `e` value | Curve |
|-----------|-------|
| (omitted) | Linear |
| `linear` | Linear (explicit) |
| `cubicBezier x1 y1 x2 y2` | Cubic bezier, 4 floats in unit space |

## Common easings (cubicBezier)

| Name | cubicBezier |
|------|-------------|
| Ease in/out | `0.42 0.0 0.58 1.0` |
| Ease in | `0.42 0.0 1.0 1.0` |
| Ease out | `0.0 0.0 0.58 1.0` |
| Ease in back | `0.6 -0.28 0.735 0.045` |
| Ease out back | `0.175 0.885 0.32 1.275` |
| Ease in/out back | `0.68 -0.55 0.265 1.55` |
| Ease in elastic | `0.895 0.03 0.685 0.22` |
| Anticipate | `0.5 -0.5 0.5 1.0` |

## Built-in (CubicBezierEasing constants)

From `CubicBezierEasing.Companion`:

```kotlin
EASE_IN     = (0.42, 0.0, 1.0,  1.0)
EASE_OUT    = (0.0,  0.0, 0.58, 1.0)
EASE_IN_OUT = (0.42, 0.0, 0.58, 1.0)
```

## Other easing classes (in `com.alightcreative.app.motion.easing`)

These have custom serialized forms (not just `cubicBezier`):

| Class | Params | Defaults |
|-------|--------|----------|
| `LinearEasing` | — | — |
| `BounceEasing` | firstStepLength, bounciness | 0.3, 0.8 |
| `ElasticEasing` | (TBD) | — |
| `ElasticStepEasing` | stepLength, magnitude | 0.2, 0.5 |
| `StepEasing` | (TBD) | — |
| `CyclicEasing` | wraps another easing | — |
| `ReversedEasing` | wraps another easing | — |
| `RandomEasing` | (TBD) | — |

> Note: Custom non-cubicBezier easings serialize to AM-specific strings
> that may not be stable across versions. For AI generation, prefer
> `cubicBezier x1 y1 x2 y2`.

## Time normalization

`<kf t="...">` uses normalized time:
- `t="0.0"` = layer startTime
- `t="1.0"` = layer endTime
- `t="0.5"` = halfway

Real time = `startTime + t × (endTime - startTime)`.

## Rules

- `t` values must be **strictly increasing** within a property
- First kf should have `t="0.0"`, last should have `t="1.0"`
- `e` on the **last** keyframe is ignored
- Empty `<property>` (no value, no kf) is invalid
- `<property>` cannot mix `value="..."` attribute and `<kf>` children
