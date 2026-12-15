# Quick Reference: String References

## `@am:string/<name>` references

Many `name`, `label`, `desc` attributes use `@am:string/<key>` — a
reference into AM's string resources.

### Resolution

```
@am:string/effect_bend_name
  →  res/values/strings.xml:
       <string name="effect_bend_name">Bend</string>
```

The actual strings live in `res/values/strings.xml` (and locale variants
like `res/values-ja/strings.xml`).

### Common prefixes

| Prefix | Example | Used for |
|--------|---------|----------|
| `effect_<name>_name` | `effect_bend_name` | Effect display name |
| `effect_<name>_desc` | `effect_bend_desc` | Effect description |
| `effect_param_<x>` | `effect_param_radius` | Standard param labels |
| `effect_section_<x>` | `effect_section_advanced` | Section headers |
| `shape_<name>` | `shape_circle` | Shape display name |
| `effect_param_blendmode` | (same) | Blend mode label |
| `effect_param_normal` | (same) | "Normal" blend mode |
| `effect_param_multiply` | (same) | "Multiply" blend mode |
| `effect_param_screen` | (same) | "Screen" blend mode |

### Using in your XML

You can use either:

```xml
<!-- String reference (locale-aware) -->
<effect name="@am:string/effect_bend_name" ... />

<!-- Literal (always works, not localized) -->
<effect name="Bend" ... />
```

For AI generation, **literal strings are recommended** unless you know
the exact `@am:string/` key exists in the target AM version.

## Standard param label keys (frequently used)

| Key | English value |
|-----|---------------|
| `effect_param_radius` | Radius |
| `effect_param_alpha` | Alpha |
| `effect_param_amount` | Amount |
| `effect_param_angle` | Angle |
| `effect_param_color` | Color |
| `effect_param_position` | Position |
| `effect_param_size` | Size |
| `effect_param_offset` | Offset |
| `effect_param_brightness` | Brightness |
| `effect_param_contrast` | Contrast |
| `effect_param_saturation` | Saturation |
| `effect_param_hue` | Hue |
| `effect_param_speed` | Speed |
| `effect_param_seed` | Seed |
| `effect_param_scale` | Scale |
| `effect_param_rotation` | Rotation |
| `effect_param_intensity` | Intensity |
| `effect_param_strength` | Strength |
| `effect_param_normal` | Normal |
| `effect_param_multiply` | Multiply |
| `effect_param_screen` | Screen |
| `effect_param_blendmode` | Blend Mode |
| `effect_param_mono` | Mono |
| `effect_param_freeze` | Freeze |
| `effect_param_extremes` | Extremes |
| `effect_param_overshoot` | Overshoot |
| `effect_param_num_points` | Points |
| `effect_param_left` | Left |
| `effect_param_right` | Right |
| `effect_param_top` | Top |
| `effect_param_bottom` | Bottom |
| `effect_param_origin` | Origin |
| `effect_param_radius_out` | Outer Radius |
| `effect_param_radius_in` | Inner Radius |
| `effect_param_hardness` | Hardness |
| `effect_section_advanced` | Advanced |

## Other resource references

Less commonly used:

| Prefix | Use |
|--------|-----|
| `@am:color/<name>` | Color resource |
| `@am:drawable/<name>` | Drawable resource |
| `@am:dimen/<name>` | Dimension resource |

These are rare in effect XMLs.
