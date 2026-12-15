# Reference

Quick-lookup tables for daily use.

## Files

| File | Contents |
|------|----------|
| `param-types.md` | All `<param>` element types — element → GLSL/JS type → value format |
| `blend-modes.md` | All 29 blend modes with ordinals, IDs, effect IDs |
| `easing-types.md` | All easing classes and their serialized forms |
| `shader-uniforms.md` | Built-in GLSL uniforms and functions |
| `string-references.md` | `@am:string/` reference resolution and common keys |

## Quick lookup

### What's the color format?

`#AARRGGBB` — alpha first. See `param-types.md`.

### What easing for "ease in/out"?

```xml
e="cubicBezier 0.42 0.0 0.58 1.0"
```

See `easing-types.md` for more.

### How do I sample a texture in GLSL?

```glsl
vec4 c = texture2DCv(inputImg.texture, acScreenNorm);
```

**Always** use `texture2DCv`, not `texture2D`. See `shader-uniforms.md`.

### How is time normalized in keyframes?

`t="0.0"` = layer start, `t="1.0"` = layer end. See `easing-types.md`.

### What blend mode string for "screen"?

```xml
<blendMode value="screen" />
```

Ordinal 2. See `blend-modes.md`.
