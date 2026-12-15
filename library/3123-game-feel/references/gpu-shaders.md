# GPU shaders for feel — SwiftUI Metal effects + SKShader procedural math

The GPU is the heaviest juice tool: per-pixel effects that nothing else can
produce — a ripple spreading from a tap, a shimmer sweeping a loading state, a
chromatic-aberration glitch on a hit, an organic ink blob that breathes. Two
surfaces, complementary:

- **SwiftUI Metal fragment-shader modifiers** (`colorEffect` / `distortionEffect`
  / `layerEffect`, iOS 17+) — apply a Metal shader to *any SwiftUI view*. No
  render pipeline, no `MTKView`. This is what you reach for to add shader feel to
  a normal app screen.
- **`SKShader`** — the SpriteKit texture-FX surface (covered in
  [spritekit.md](spritekit.md)); the procedural-math toolkit below (SDF
  smooth-min, centered FBM, dual-time drift) is reusable in either an `SKShader`
  or a SwiftUI Metal shader.

> Full custom Metal render pipelines (`MTKView`, vertex shaders, compute kernels,
> triple-buffering, MetalFX upscaling) are a *performance / rendering* topic, not
> a game-feel one — see the `ios-performance` Metal render-loop reference if you
> need that. This file is only the shader effects that produce feel.

---

## SwiftUI fragment shaders — the 3 modifiers

A `[[stitchable]]` Metal function is invoked once per pixel of the view. Pick the
modifier by what the shader needs to do:

| Modifier | Shader returns | Use for |
|---|---|---|
| `.colorEffect(_)` | `half4` (a recolored pixel) | Recolor in place — tint, grayscale, invert, thermal, hue-shift, shimmer |
| `.distortionEffect(_, maxSampleOffset:)` | `float2` (the *source* position to sample) | Displacement — ripple, wave, water warp |
| `.layerEffect(_, maxSampleOffset:)` | `half4`, with `SwiftUI::Layer` access | Anything that reads *other* pixels — blur, emboss, RGB-split, loupe, pixellate, swirl. Superset of the other two. |

**The one rule people get wrong:** `maxSampleOffset` MUST be ≥ the maximum
distance any pixel can move (distortion) or be read from (layer). Too small and
sampling clips at the edges — the effect looks cut off. `.zero` is correct only
when you sample exactly the current pixel.

```swift
// Instantiate from ShaderLibrary — the call name MUST match the MSL function name.
let shader = ShaderLibrary.ripple(.float(time), .float2(origin), .color(.pink))
myView.layerEffect(shader, maxSampleOffset: CGSize(width: 100, height: 100))
```

### The MSL skeleton (and the includes everybody forgets)

```metal
// Shaders.metal
#include <metal_stdlib>
#include <SwiftUI/SwiftUI_Metal.h>   // REQUIRED for SwiftUI::Layer + the [[stitchable]] ABI
using namespace metal;

[[stitchable]] half4 myEffect(          // [[stitchable]] is mandatory — omit it and the
    float2 position,                    //   shader is invisible to ShaderLibrary
    SwiftUI::Layer layer,               // the view's rendered content (layerEffect only)
    half4 color                         // a SwiftUI Color you passed via .color(...)
) {
    return layer.sample(position);      // layer.sample(pos) must stay within maxSampleOffset
}
```

Three load-bearing facts:
1. `[[stitchable]]` is mandatory — without it `ShaderLibrary.myEffect(...)` can't
   find the function.
2. The MSL function name must exactly match the `ShaderLibrary.<name>(...)` call.
3. Argument types map Swift → MSL by the `ShaderLibrary` call you use:

| Swift call | MSL parameter type | Source Swift type |
|---|---|---|
| `.float(x)` | `float` | `Float`, `CGFloat`, `Double` |
| `.float2(p)` | `float2` | `CGPoint`, `CGSize` |
| `.color(c)` | `half4` | `Color` |
| `.boundingRect` | `float4` | (provided automatically; the view's bounds) |

The first parameters are positional and provided by SwiftUI: `position` always
first; then `SwiftUI::Layer layer` for `layerEffect`; then `half4 color` for
`colorEffect`. Your `.float(...)`/`.float2(...)` arguments follow in order.

---

## The canonical tap-ripple (WWDC24)

The reference "tap makes the view ripple outward" recipe — a `layerEffect`
displacement driven by a `keyframeAnimator` so the ripple animates once per tap.

```metal
[[stitchable]] half4 ripple(
    float2 position, SwiftUI::Layer layer,
    float2 origin, float time, float amplitude,
    float frequency, float decay, float speed
) {
    float distance = length(position - origin);
    float rippleAmount = amplitude * sin(frequency * distance - speed * time);
    rippleAmount *= exp(-decay * distance);              // fade with distance
    float2 dir = normalize(position - origin);
    half4 color = layer.sample(position + dir * rippleAmount);
    color.rgb *= 1.0 + rippleAmount * 0.02;              // subtle brightness lift
    return color;
}
```

```swift
struct RippleModifier: ViewModifier {
    var origin: CGPoint
    var elapsedTime: TimeInterval
    var amplitude = 12.0, frequency = 15.0, decay = 8.0, speed = 1200.0
    func body(content: Content) -> some View {
        content.layerEffect(
            ShaderLibrary.ripple(.float2(origin), .float(elapsedTime),
                                 .float(amplitude), .float(frequency),
                                 .float(decay), .float(speed)),
            maxSampleOffset: CGSize(width: 100, height: 100))
    }
}

struct RippleEffect: ViewModifier {
    var origin: CGPoint
    var trigger: Bool                                    // flip to fire one ripple
    var duration: TimeInterval = 1.5
    func body(content: Content) -> some View {
        content.keyframeAnimator(initialValue: 0.0, trigger: trigger) { view, t in
            view.modifier(RippleModifier(origin: origin, elapsedTime: t))
        } keyframes: { _ in LinearKeyframe(duration, duration: duration) }
    }
}

extension View {
    /// Ripple the view outward from `origin` each time `trigger` toggles.
    func rippleEffect(at origin: CGPoint, trigger: Bool) -> some View {
        modifier(RippleEffect(origin: origin, trigger: trigger))
    }
}

// Usage: tap anywhere → ripple from the touch point.
Image("photo").resizable().aspectRatio(contentMode: .fit)
    .rippleEffect(at: tapLocation, trigger: trigger)
    .onTapGesture { location in tapLocation = location; trigger.toggle() }
```

---

## Ready-to-paste effect recipes (Inferno, MIT — Paul Hudson)

Adapted from [Inferno](https://github.com/twostraws/Inferno) by Paul Hudson
(MIT License). Each is a matched MSL function + SwiftUI usage with sane starting
params. Pick by job: **shimmer → loading**, **water/ripple → feedback**,
**pixellate/swirl → transition**, **RGB-split/thermal/noise → glitch & FX**.

### Shimmer (loading states — the diagonal highlight sweep)

A diagonal brightness sweep that loops — the standard "this is loading" cue.
Works in HSL space so it brightens any color without washing it out.

```swift
TimelineView(.animation) { timeline in
    let t = startTime.distance(to: timeline.date)
    Text("Loading…").font(.largeTitle).foregroundStyle(.gray)
        .visualEffect { content, proxy in
            content.colorEffect(ShaderLibrary.shimmer(
                .float2(proxy.size),
                .float(t),
                .float(2.0),   // loop duration (s)
                .float(0.3),   // gradient width (UV)
                .float(0.8)))  // peak lightness boost
        }
}
```

The MSL `shimmer` does an RGB→HSL convert, bumps lightness inside a moving
diagonal band, and converts back. Copy the full `rgbToHSL`/`hslToRGB`/`shimmer`
trio from Inferno; the params above are the loading-skeleton defaults.

### Water distortion (ambient / feedback)

```metal
[[stitchable]] float2 water(float2 position, float2 size, float time,
                            float speed, float strength, float frequency) {
    float2 uv = position / size;
    float adjSpeed = time * speed * 0.05f, adjStrength = strength / 100.0f;
    const float TWO_PI = 6.28318530718f;
    float phase = fmod(adjSpeed * frequency, TWO_PI);   // wrap phase: avoids large trig args
    uv.x += fast::sin(frequency * uv.x + phase) * adjStrength;
    uv.y += fast::cos(frequency * uv.y + phase) * adjStrength;
    return uv * size;
}
```

```swift
TimelineView(.animation) { timeline in
    let t = startTime.distance(to: timeline.date)
    Image("photo").resizable().aspectRatio(contentMode: .fit).drawingGroup()
        .visualEffect { content, proxy in
            content.distortionEffect(ShaderLibrary.water(
                .float2(proxy.size), .float(t),
                .float(3), .float(3), .float(10)),     // speed, strength, frequency
                maxSampleOffset: .zero)
        }
}
```

### Chromatic aberration / RGB-split (glitch on a hit, accelerometer-driven)

```metal
[[stitchable]] half4 colorPlanes(float2 position, SwiftUI::Layer layer, float2 offset) {
    half4 color = layer.sample(position);
    color.r = layer.sample(position - offset * 2.0).r;  // red: double offset
    color.b = layer.sample(position - offset).b;        // blue: single offset
    return color * color.a;                             // green stays put
}
```

`.layerEffect(ShaderLibrary.colorPlanes(.float2(offset)), maxSampleOffset: .zero)`
— drive `offset` from a drag, a hit reaction, or accelerometer data for a
physical-feeling glitch. (Also in Inferno: emboss, infrared/thermal, white noise,
simpleLoupe magnifier — same pattern, copy the MSL + usage from the repo.)

### Pixellate & swirl — as transitions (`AnyTransition`)

These are `layerEffect`s parameterized on a 0→1 `amount`; wrap them in an
`AnyTransition` so a view pixellates/swirls in and out:

```metal
[[stitchable]] half4 swirl(float2 position, SwiftUI::Layer layer, float2 size,
                           float amount, float radius) {
    half2 uv = half2(position / size) - 0.5h;
    half d = length(uv);
    if (d < radius) {
        half strength = (radius - d) / radius;
        half a = amount <= 0.5 ? mix(0.0h, 1.0h, half(amount)/0.5h)   // 0→1→0 over the transition
                               : mix(1.0h, 0.0h, (half(amount)-0.5h)/0.5h);
        half angle = strength * strength * a * 8.0h * M_PI_H;
        half s = sin(angle), c = cos(angle);
        uv = half2(dot(uv, half2(c, -s)), dot(uv, half2(s, c)));
    }
    return mix(layer.sample(float2(uv + 0.5h) * size), 0.0h, amount);
}
```

```swift
// Pair with .drawingGroup() so the layer is rasterized before the shader runs.
Image(systemName: "star.fill").font(.system(size: 200)).foregroundStyle(.yellow)
    .drawingGroup()
    .transition(.swirl(radius: 0.5))     // your AnyTransition wrapping a Pixellate/Swirl modifier
```

---

## MSL performance rules (mobile GPU)

These decide whether a shader holds 60/120fps on a phone:

- **Prefer `half` over `float`.** Half precision is materially faster on mobile
  GPUs — use it for colors and anything that doesn't need 32-bit range.
- **Use `fast::sin` / `fast::cos`.** Visually indistinguishable for effects,
  much cheaper.
- **Avoid `if/else`; use `mix()` / `step()` / `smoothstep()`.** Branching
  serializes the GPU.
- **Each `layer.sample()` is expensive.** A blur that samples a 21×21 kernel is
  441 samples/pixel — keep radii small or downsample first.
- **`.drawingGroup()` before a `layerEffect` on composite content.** Rasterizes
  the subtree once so the shader runs on a flat texture, not a live view tree.
- **Precompute constants on the CPU**, pass them as `.float(...)` uniforms —
  don't recompute per pixel.
- **Honor Reduce Motion.** A constantly-animating shimmer/ripple/water effect is
  motion; gate the `TimelineView`/`keyframeAnimator` driver on
  `accessibilityReduceMotion` and show the static (un-animated) view instead.

---

## Procedural shader math (SKShader or Metal)

Concrete, named, credited helpers for organic / blobby / "alive" effects. These
are identical in GLSL (`SKShader`) and Metal MSL — drop them into either. The
plugin's `SKShader` examples cover flash/dissolve/tint but have no SDF or noise
math; this is that gap.

### Polynomial smooth-min (Inigo Quilez) — metaballs that bridge

Blends two distance fields with a smooth bridge instead of a hard `min`, so two
blobs merge with an ink-bridge neck rather than a crease:

```glsl
float smin(float a, float b, float k) {            // k = blend radius
    float h = max(k - abs(a - b), 0.0) / k;
    return min(a, b) - h * h * k * 0.25;
}
```

`k ≈ 0.02–0.045` → distinct blobs with thin ink bridges; `k ≥ 0.1` → they merge
into one lump. This is the metaball/lava-lamp primitive.

### Center-subtract FBM — crisp edges that don't drift

When noise perturbs an SDF edge, the load-bearing detail is centering the noise
around zero:

```glsl
float n = vnoise(p) - 0.5;   // the -0.5 is load-bearing
```

Nonzero-mean noise makes the edge *drift* outward over time ("always
outgassing"); subtracting `0.5` perturbs symmetrically so the edge stays put and
crisp.

### Two-layer edge displacement — drift + splatter

A single noise octave on an edge looks too uniform. Use **two**: one coarse
(coordinate scale ~8×) for slow drift, one fine (~28×) for splatter, both kicked
on beats. The combination reads as organic where one octave reads as mechanical.

### Dual-time drift — monotonic time for noise, oscillating time for positions

For organic ink/fluid/breathing motion (NOT mechanical rotation), drive the
shader from **two decoupled time values**:

- `u_time` — **monotonic** real seconds → feeds noise/FBM displacement, so the
  texture never reverses.
- `u_nodeT` — **oscillating** drift → feeds node-position `sin`/`cos` (metaball
  centers, orbit angles), so the shape traces forward *and* back, reading as
  alive rather than looping.

```swift
state.clock += dtF
// Two incommensurate frequencies (ratio ≈ 1.58) → the path never exactly repeats.
let nodeT = sinf(state.clock * 0.30) * 6.0 + sinf(state.clock * 0.19) * 3.0
```

**The gotcha (why two vars):** feeding an *oscillating* time into noise
coordinates makes the noise animate *backward* each cycle — a "videotape-rewind"
look, not organic. Keep the noise's time monotonic; only the node positions get
the oscillating time.
