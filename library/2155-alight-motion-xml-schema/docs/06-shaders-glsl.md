# Shaders & GLSL Reference

> GLSL conventions used inside `<shader>` blocks in effect XMLs,
> and the shared `.frag`/`.vert` files in `assets/shaders/`.

## 1. GLSL version & profile

Effect shaders target **GLSL ES 1.00** (OpenGL ES 2.0). No `#version`
directive is included in effect shader source — the runtime prepends
the appropriate one.

Shared shaders in `assets/shaders/` use `#version 100` explicitly.

```glsl
// Typical effect shader (no version directive):
void main() {
    gl_FragColor = texture2DCv(inputImg.texture, acScreenNorm);
}
```

## 2. Built-in uniforms (injected by runtime)

These are available in every fragment shader without declaration:

| Uniform | Type | Description |
|---------|------|-------------|
| `acScreenNorm` | `vec2` | Screen-space UV, range `[0, 1]` |
| `acLayerToScreen` | `mat4` | Layer-space → screen-space transform |
| `acScreenToLayer` | `mat4` | Inverse of above |
| `acTime` | `float` | Time in seconds (scene-relative) |
| `acResolution` | `vec2` | Output buffer size in pixels |
| `acPass` | `int` | Current pass index (0-based) when using `<passes>` |
| `acLayerResolution` | `vec2` | Layer's own pixel size |

## 3. Built-in functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `texture2DCv` | `vec4 texture2DCv(sampler2D, vec2 uv)` | Alight's wrapper around `texture2D`; handles premultiplied alpha and Y-flip |
| `getTexSize` | `vec2 getTexSize(vec2 sizeField)` | Returns texture size from a `texture` param's `.size` |

Use `texture2DCv` instead of `texture2D` for all layer/comp/buffer
inputs. Using raw `texture2D` will produce vertically-flipped output on
some devices.

## 4. Texture param access

A `<texture id="inputImg" />` param is exposed as a struct-like value:

```glsl
// Available without declaration:
//   sampler2D inputImg_texture;
//   vec2      inputImg_size;
//
// But the canonical access pattern is via struct:
vec4 color = texture2DCv(inputImg.texture, acScreenNorm);
vec2 pxSize = inputImg.size;
```

(At time of writing, both forms compile. The struct form is recommended
for forward compatibility.)

## 5. Non-texture param access

Each non-texture `<param>` is exposed as a uniform with its `id` as name:

```xml
<spinner id="amount" ... />
<color   id="tint"   ... />
<switch  id="invert" ... />
<point   id="offset" ... />
<selector id="mode"  ... />
```

```glsl
// In GLSL:
float amount = amount;          // float
vec4  tint   = tint;            // vec4, premultiplied alpha
float invert = invert;          // float (0.0 or 1.0), NOT bool!
vec2  offset = offset;          // vec2
float mode   = mode;            // float, even though it's an int selector
```

To switch on a selector:

```glsl
int modeInt = int(mode + 0.5);
if (modeInt == 0) { /* ... */ }
```

## 6. Output convention

Write final color to `gl_FragColor`:

```glsl
void main() {
    vec4 c = texture2DCv(inputImg.texture, acScreenNorm);
    c.rgb *= c.a;              // premultiply
    gl_FragColor = c;
}
```

**Output should be premultiplied alpha.** The runtime will un-premultiply
when compositing.

## 7. Precision qualifiers

```xml
<shader type="fragment" precision="high">...</shader>
```

| Precision | When to use |
|-----------|-------------|
| `high` (default) | Color/effects with subtle gradients; avoids banding |
| `medium` | Performance-critical multi-pass; small radius blurs |
| `low` | Simple replacements (e.g. solid color fill) |

The runtime translates this to `precision highp float;` (or mediump/lowp)
at the top of the shader.

## 8. Common GLSL patterns from real effects

### 8.1 Layer-to-screen transform

```glsl
vec2 l2s(vec2 v) {
    return (vec4(v, 0.0, 1.0) * acLayerToScreen).xy;
}
```

Used when a position param needs to be compared against screen-space
coordinates.

### 8.2 Texture size normalization

```glsl
vec2 pxToUv(vec2 px) {
    return px / acResolution;
}
```

### 8.3 Multi-pass detection

```glsl
void main() {
    if (acPass == 0) {
        // First pass: horizontal blur into xDistBuf
        gl_FragColor = blurHorizontal();
    } else {
        // Second pass: vertical blur to output
        gl_FragColor = blurVertical();
    }
}
```

### 8.4 Loop with constant bounds

GLSL ES 1.00 requires `for` loops with **constant** bounds:

```glsl
const int MAX_SAMPLES = 16;
for (int i = 0; i < MAX_SAMPLES; i++) {
    // ...
    if (float(i) >= radius) break;  // dynamic exit OK
}
```

### 8.5 Encoding/decoding float in vec2 (for multi-pass)

From `glow.xml`:

```glsl
vec2 encodeFloat(float v) {
    highp vec2 enc = fract(vec2(1.0, 255.0) * v);
    enc.x -= enc.y / 255.0;
    return enc;
}

float decodeFloat(vec2 v) {
    return dot(v, vec2(1.0, 1.0 / 255.0));
}
```

Used to pass high-precision values through low-precision render targets.

## 9. Shared shaders (`assets/shaders/`)

These 26 files are used by the renderer (not by user effects). Listed
for reference:

| File | Purpose |
|------|---------|
| `nanovg_base.frag` / `.vert` | NanoVG base shader for shape rendering |
| `solid.frag` / `.vert` | Solid color fill |
| `tex2d.frag` / `.vert` | Textured fill (basic) |
| `tex2d_ext.frag` / `.vert` | External texture (video/camera) |
| `tex2d_checker_in.frag` / `_out.frag` | Checkerboard transition |
| `tex2d_grad_linear.frag` / `_radial.frag` / `_sweep.frag` | Gradient fills with texture |
| `tex2d_invert.frag` | Inverted texture |
| `tex2d_mask.frag` | Mask texture |
| `tex2d_solid.frag` | Solid color over texture |
| `grad_linear.frag` / `_radial.frag` / `_sweep.frag` | Pure gradients |
| `checker.frag` | Checkerboard fill |
| `grid.frag` | Grid pattern |
| `points.frag` / `.vert` | Point sprite rendering |

You can read these for reference, but you **cannot declare `<shader>`
blocks that reference these files** — effects always inline their GLSL
in CDATA.

## 10. Limitations & gotchas

- **No `texture()` function** (that's GLSL 3.00+). Use `texture2D` /
  `texture2DCv`.
- **No integer attributes** in vertex shaders (ES 2.0).
- **No `switch` statements** in fragment shaders on some older GPUs.
- **Loop bounds must be constant** in `for` loops (workaround above).
- **`discard;` works** but kills performance on tile-based GPUs (most
  mobile). Avoid if possible.
- **Branching is expensive**. Prefer `mix()` over `if/else` for
  per-pixel decisions when both branches are cheap.
- **Array indexing with non-constant indices** is undefined behavior in
  GLSL ES 1.00 on some drivers.

## 11. Validation tips

Before shipping an effect:

1. **Compile on Adreno, Mali, and PowerVR** — they have different
   tolerances for undefined behavior.
2. **Test on Android 7+** (API 24+, AM's minSdk).
3. **Check for `gl_FragColor` assignment** — every code path through
   `main()` must write to it.
4. **Verify `acScreenNorm` usage** — using `(0,0)` as origin or
   `(1,1)` as origin will flip your output depending on texture
   orientation.
5. **Use `texture2DCv`, not `texture2D`** for any texture param.

## 12. Next steps

- For how shaders fit into effects → [`01-effect-xml.md`](01-effect-xml.md)
- For param-to-uniform mapping → [`04-param-types.md`](04-param-types.md)
- For working shader examples → [`../examples/effects/`](../examples/effects/)
