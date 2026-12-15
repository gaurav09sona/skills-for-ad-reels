# App Internals (from jadx decompilation)

> Notes on the Java/Kotlin parser internals, derived from jadx-decompiled
> source of `com.alightcreative.app.motion.*`.
>
> **Disclaimer**: The decompiled code is heavily obfuscated (R8/ProGuard
> with random short names). This document records **only the structural
> facts** needed to understand the XML format. No proprietary algorithm
> source is reproduced.

## 1. Package structure

Top-level packages under `com.alightcreative`:

| Package | Purpose |
|---------|---------|
| `app.motion.activities` | UI activities (editor, effect browser, export) |
| `app.motion.scene` | Scene model, serializer, element types |
| `app.motion.scene.serializer` | XML read/write (`SceneSerializerKt`) |
| `app.motion.scene.visualeffect` | Effect runtime (EffectType, EffectRenderPass) |
| `app.motion.scene.liveshape` | Shape instance + handle logic |
| `app.motion.scene.scripting` | JS engine for `<script>` blocks |
| `app.motion.easing` | Easing curve classes |
| `app.motion.persist` | On-disk project persistence |
| `app.export` | MP4/PNG/GIF export pipeline |
| `app.backup` | Cloud backup / restore |
| `gl` | OpenGL ES render layer |
| `nanovg` | NanoVG fork for vector shape rendering |
| `importer.xml` | XML import pipeline |
| `importer.projectpackage` | `.alight` package format |
| `monetization` | Subscription / IAP |
| `template` | Template project management |

## 2. Scene serialization

### 2.1 `SceneSerializerKt` (in `scene.serializer`)

Key public functions (from Kotlin metadata):

| Function | Signature | Purpose |
|----------|-----------|---------|
| `serializeScene` | `(Scene, pretty, uriInfoMap, updateModifiedTime, includeExternalMedia, templateLink) → String` | Serialize scene to XML string |
| `unserializeScene` | `(String, isPackage, noUpgrade, noDowngrade) → Scene` | Parse XML to scene object |
| `writeScene` | `(namespace, XmlSerializer, modifiedTime) → Unit` | Low-level XmlSerializer driver |
| `readScene` | `(XmlPullParser, String, boolean, boolean) → Scene` | Low-level XmlPullParser driver |
| `fpsStringFromFPHS` | `(Int) → String` | Convert "frames per hundred seconds" to FPS string |
| `getSerializedFormatVersion` | `(Scene) → Int` | Pick the right `amver` for the scene's features |

### 2.2 Format versioning

The runtime supports three internal format versions:

| amver | Trigger |
|-------|---------|
| 106 | Default baseline |
| 107 | Scene type is `PRESET` |
| 108 | Any `SceneElement` has >1 keyframe in its `speedMap` |

When **deserializing**, both 107 and 108 are downgraded to 106 for
compatibility (via `getDeserializedSceneVersion`):

```kotlin
private fun getDeserializedSceneVersion(i: Int): Int =
    if (i == 107 || i == 108) 106 else i
```

So when **generating** XML for max compatibility, always use `amver="106"`.

### 2.3 FPS encoding

FPS is stored as **frames-per-hundred-seconds** (FPHS) integer. The string
form is derived by `fpsStringFromFPHS`:

| FPHS | fps string |
|------|------------|
| 3000 | `30` |
| 2997 | `29.97` |
| 2400 | `24` |
| 6000 | `60` |
| 2500 | `25` |

When generating XML, you can write either an integer (`fps="30"`) or a
float string (`fps="29.97"`). The parser accepts both.

## 3. Scene element types

### 3.1 `SceneElementType` enum (7 values)

| Constant | XML tag | Has transform | Has visual content | Has fill | Has text |
|----------|---------|---------------|--------------------|---------|----------|
| `Shape` | `shape` | ✓ | ✓ | color/image/video/gradient | — |
| `Drawing` | `drawing` | ✓ | ✓ | — | — |
| `Scene` | `scene` (nested) | ✓ | ✓ | — | — |
| `Text` | `text` | ✓ | ✓ | color | ✓ |
| `Audio` | `audio` | — | — | — | — |
| `Camera` | `camera` | ✓ | — | — | — |
| `NullObject` | `null` | ✓ | — | — | — |

Each enum constant has an `ISceneElementType` impl with boolean flags:
`hasTransform`, `hasVisualContent`, `hasFillColor`, `hasFillImage`,
`hasFillVideo`, `hasFillGradient`, `hasFillType`, `hasOutline`,
`hasStroke`, `hasVolume`, `hasBorderAndShadow`, `hasText`,
`isRenderable`, `hasSourceMedia`, `hasNestedScene`, `hasVisualEffects`,
`hasBlendingMode`, `hasGain`, `hasOpacity`.

This means: an `audio` element cannot have a `<fillColor>` (parser will
reject). A `text` element must have `<content>` (parser will reject
without it). Etc.

### 3.2 `SceneType` enum (3 values)

| Constant | Label | Description |
|----------|-------|-------------|
| `SCENE` | `scene` | A full project |
| `ELEMENT` | `element` | A single exported element (rare) |
| `PRESET` | `preset` | A preset pack |

When serializing, `PRESET` triggers `amver=107` (or 108 if speed maps
need it).

## 4. Easing class hierarchy

### 4.1 `Easing` interface

```kotlin
interface Easing {
    fun interpolate(t: Float): Float
    fun serializeToString(): String
    fun getHandles(): List<EasingHandle>
    fun copyWithUpdatedHandle(id: String, position: Vector2D): Easing
}
```

`serializeToString()` is what gets written into the `e="..."` attribute.

### 4.2 Known implementations

| Class | Serialized form | Parameters |
|-------|----------------|------------|
| `LinearEasing` | `linear` | (none) |
| `CubicBezierEasing` | `cubicBezier x1 y1 x2 y2` | p1x, p1y, p2x, p2y |
| `BounceEasing` | (custom) | firstStepLength=0.3, bounciness=0.8 (defaults) |
| `ElasticEasing` | (custom) | (params TBD) |
| `ElasticStepEasing` | (custom) | stepLength=0.2, magnitude=0.5 (defaults) |
| `StepEasing` | (custom) | (params TBD) |
| `CyclicEasing` | (custom) | wraps another easing |
| `ReversedEasing` | (custom) | wraps another easing |
| `RandomEasing` | (custom) | (params TBD) |
| `SplittableEasing` | (interface) | marker for splittable (bezier) |

### 4.3 CubicBezierEasing specifics

Built-in presets (from `Companion`):

```kotlin
EASE_IN     = CubicBezierEasing(0.42f, 0.0f, 1.0f,  1.0f)
EASE_OUT    = CubicBezierEasing(0.0f,  0.0f, 0.58f, 1.0f)
EASE_IN_OUT = CubicBezierEasing(0.42f, 0.0f, 0.58f, 1.0f)
```

Interpolation uses a Newton-Raphson root finder on `calcBezier(t, p1x, p2x)`
to solve `t` for a given x, then evaluates `calcBezier(t, p1y, p2y)` for
the y value. The `a`, `b`, `c` coefficient functions are the cubic
polynomial coefficients:

```
a = (1 - 3*p2) + 3*p1           // t^3 coefficient
b = 3*p2 - 6*p1                 // t^2 coefficient
c = 3*p1                        // t coefficient
calcBezier(t) = ((a*t + b)*t + c) * t
```

### 4.4 BounceEasing parameters

`BounceEasing(firstStepLength, bounciness)`:
- `firstStepLength` (default 0.3): fraction of duration for first bounce
- `bounciness` (default 0.8): how much energy is retained per bounce

### 4.5 ElasticStepEasing parameters

`ElasticStepEasing(stepLength, magnitude)`:
- `stepLength` (default 0.2): width of each elastic oscillation
- `magnitude` (default 0.5): amplitude of oscillation

## 5. Effect runtime

### 5.1 `EffectType` enum (3 values)

| Constant | Description |
|----------|-------------|
| `SHADER` | Effect defined by GLSL `<shader>` block |
| `DRAWING` | Effect that modifies brush stroke data |
| `TEXT` | Effect that operates on text glyphs |

Almost all 320 effect XMLs are `SHADER`. `DRAWING` and `TEXT` are
special-case types with custom render paths (no `<shader>` block).

### 5.2 `EffectRenderPass` data class

```kotlin
data class EffectRenderPass(
    val target: String,      // buffer name, matches <pass target="...">
    val blend: String,       // blend mode id ("normal", "screen", ...)
    val innerEffect: String, // effect id to apply in this pass
    val src: String          // source texture name
)
```

This is the runtime representation of `<passes><pass .../></passes>`.

### 5.3 `EffectAffinity`

Holds effect-to-GPU affinity hints (which effects can run on which GPU
type). Not serialized; runtime-only.

### 5.4 `EffectDigestKt`

Computes a content-based digest (hash) of an effect XML for cache
invalidation. The digest is used as a key into the compiled-shader
cache.

### 5.5 `EffectPreset` and `EffectPresetTiming`

A `preset` is a (effect ID, saved param values, optional timing)
tuple. Stored separately from effect definitions.

## 6. Shape runtime

### 6.1 `ShapeInstanceDesc`

Runtime representation of a `<shape>` layer instance. Holds:
- Reference to the shape definition (`com.alightcreative.shapes.xxx`)
- Current param values (from `<property>` children)
- Resolved handle positions (from calling `getHandles()`)
- Cached path (from calling `getPath()`)

### 6.2 Script engine

`ACScriptParserKt` parses `<script lang="js">` blocks. The JS engine
is **Javet** (a Node.js/V8 wrapper for Java). Confirmed by import:
`com.caoccao.javet.values.reference.builtin.V8ValueBuiltInSymbol`.

Shape scripts run in a sandboxed V8 context with:
- No `require`, no `import`
- No file system access
- No network access
- Standard `Math`, `JSON`, `Array`, `Object`
- Time-limited execution (prevents infinite loops)

## 7. Android manifest highlights

```xml
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
<uses-permission android:name="android.permission.READ_MEDIA_IMAGES" />
<uses-permission android:name="android.permission.READ_MEDIA_AUDIO" />
<uses-permission android:name="android.permission.READ_MEDIA_VIDEO" />
<!-- + RECORD_AUDIO, CAMERA, INTERNET, VIBRATE, BILLING, etc. -->
```

Notable declarations:

| Element | Purpose |
|---------|---------|
| `minSdk=24` (Android 7.0) | Minimum supported |
| `targetSdk=36` (Android 16) | Compiled against |
| `package=com.alightcreative.motion` | App ID |
| `requiredSplitTypes=base__abi,base__density` | App bundle (splits) |
| `compileSdkVersion=36` | Build SDK |

The APK analyzed is the **base split** — it does NOT contain `lib/`
(native libraries). Those are in separate ABI splits (`arm64-v8a`,
`armeabi-v7a`, `x86_64`) downloaded per-device.

## 8. Asset loading pipeline

When AM starts, it:

1. Mounts `assets/effects/`, `assets/shapes/`, `assets/shaders/` from the APK
2. Indexes all `*.xml` in `assets/effects/` into an `EffectLibrary`
3. Indexes all `*.xml` in `assets/shapes/` into a `ShapeLibrary`
4. Loads `assets/effects/presets/*.xml` as preset packs
5. Compiles each effect's `<shader>` source on first use (cached by `EffectDigest`)

User-installed effects (from `.alight` packages) are stored in app-private
storage and merged into the same libraries at startup.

## 9. String reference system

Many `name` / `label` / `desc` attributes use `@am:string/<key>` — a
reference into AM's string resources. The `@am:` prefix is AM's
namespace; the actual strings live in `res/values/strings.xml` (decompiled
via apktool).

Example resolution:

```
@am:string/effect_bend_name  →  res/values/strings.xml:
                                  <string name="effect_bend_name">Bend</string>
```

When generating XML, you can use either:
- `@am:string/...` (resolved at runtime, locale-aware)
- A literal string (e.g. `name="My Effect"`)

Literal strings are not localized but always work.

## 10. Build / version info

| Property | Value |
|----------|-------|
| Package | `com.alightcreative.motion` |
| Version name | `5.0.273.1028425` |
| Version code | `1028425` |
| minSdk | 24 (Android 7.0) |
| targetSdk | 36 (Android 16) |
| compileSdk | 36 |
| Platform build | Android 16 |
| Native code | (in separate ABI splits, not in base APK) |
| DEX files | 10 (classes.dex through classes10.dex) |
| Total DEX size | ~77 MB |

## 11. Tools used

| Tool | Version | Purpose |
|------|---------|---------|
| apktool | 2.9.3 | Resource + smali decompile |
| jadx | 1.5.0 | Java/Kotlin source decompile |
| Python stdlib `xml.etree` | 3.12 | Schema analysis & cataloging |

## 12. Next steps

- For the formats themselves: [`01-effect-xml.md`](01-effect-xml.md),
  [`02-shape-xml.md`](02-shape-xml.md), [`03-scene-project-xml.md`](03-scene-project-xml.md)
- For the catalogs: [`../catalog/`](../catalog/)
- For the XSD schemas: [`../schemas/`](../schemas/)
