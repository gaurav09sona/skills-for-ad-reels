# Quick Reference: Shader Uniforms

## Built-in uniforms (injected by runtime)

| Name | Type | Description |
|------|------|-------------|
| `acScreenNorm` | `vec2` | Screen UV in `[0,1]` |
| `acLayerToScreen` | `mat4` | Layer→screen transform |
| `acScreenToLayer` | `mat4` | Inverse transform |
| `acTime` | `float` | Time in seconds (scene-relative) |
| `acResolution` | `vec2` | Output buffer size (px) |
| `acLayerResolution` | `vec2` | Layer size (px) |
| `acPass` | `int` | Current pass index (0-based) |

## Built-in functions

| Function | Signature | Notes |
|----------|-----------|-------|
| `texture2DCv` | `vec4 texture2DCv(sampler2D, vec2 uv)` | AM's wrapper; handles premul + Y-flip |
| `getTexSize` | `vec2 getTexSize(vec2 sizeField)` | Get tex size from `texture` param's `.size` |

**Always use `texture2DCv` instead of `texture2D`** for layer/comp/buffer
inputs. Using `texture2D` will flip output on some devices.

## Texture param access

```xml
<texture id="inputImg" srcType="content" />
```

```glsl
vec4 color = texture2DCv(inputImg.texture, acScreenNorm);
vec2 pxSize = inputImg.size;
```

## Non-texture param uniforms

| Param element | GLSL type |
|---------------|-----------|
| `<spinner>` | `float` |
| `<slider>` | `float` |
| `<switch>` | `float` (0.0 or 1.0, NOT bool!) |
| `<point>` | `vec2` |
| `<color>` | `vec4` (premultiplied alpha) |
| `<selector>` | `float` (use `int()` to convert) |
| `<int>` | `int` |

## Common patterns

### Layer-to-screen

```glsl
vec2 l2s(vec2 v) {
    return (vec4(v, 0.0, 1.0) * acLayerToScreen).xy;
}
```

### Multi-pass detection

```glsl
if (acPass == 0) { /* first pass */ }
else             { /* second pass */ }
```

### Selector switch

```glsl
int mode = int(mySelector + 0.5);
if (mode == 0) { /* ... */ }
else if (mode == 1) { /* ... */ }
```

### Switch toggle

```glsl
if (mySwitch > 0.5) { /* enabled */ }
```

## Output

```glsl
gl_FragColor = vec4(rgb * a, a);   // premultiplied
```

Output should be **premultiplied alpha**. Runtime will un-premultiply
when compositing.

## GLSL version

Effect shaders target **GLSL ES 1.00** (OpenGL ES 2.0):
- No `#version` directive (runtime prepends)
- Use `texture2D` / `texture2DCv`, NOT `texture()`
- `for` loops need constant bounds (use `break` for dynamic exit)
- `gl_FragColor` (not `fragColor`)

## Precision

```xml
<shader type="fragment" precision="high">
```

| Value | Use |
|-------|-----|
| `high` (default) | Color/effects; avoids banding |
| `medium` | Multi-pass perf-critical |
| `low` | Solid fills |

Translated to `precision highp float;` (or mediump/lowp) at top of shader.
