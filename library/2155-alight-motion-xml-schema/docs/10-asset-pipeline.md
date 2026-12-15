# Asset Pipeline & Loading

> How Alight Motion loads, indexes, and caches XML assets at runtime.

## 1. First-launch asset indexing

When AM starts for the first time (or after an update):

1. **APK asset mount**: Android's `AssetManager` exposes `assets/` from
   the APK as a read-only filesystem.

2. **Effect library scan**: `EffectLibrary` walks `assets/effects/` and
   parses every `*.xml` file. Each is registered by its `id`.

3. **Shape library scan**: `ShapeLibrary` walks `assets/shapes/` and
   parses every `*.xml` file. Each is registered by its `id`.

4. **Shader cache pre-warm**: All `assets/shaders/*.frag` and `*.vert`
   are read but not compiled yet (lazy compilation).

5. **Preset pack load**: All `assets/effects/presets/*.xml` are
   parsed as `<scene>` files and registered as preset packs.

6. **String table load**: `res/values/strings.xml` (and locale variants)
   are loaded for `@am:string/...` resolution.

7. **User-installed effects merge**: App-private storage is scanned for
   `.alight` packages containing user effects. Their `id`s are merged
   into the same `EffectLibrary` (user effects shadow built-ins on
   `id` collision).

## 2. Lazy compilation

Effects are NOT compiled to GLSL programs until first use. This keeps
startup fast (320 effects × ~5ms compile = 1.6s saved).

The compilation cache is keyed on `EffectDigest` — a content hash of:
- Effect XML source (normalized)
- GLSL source code
- Param declarations
- Pass configuration

If an effect's XML changes (e.g. user installs a newer version), the
digest changes and the cache miss triggers recompilation.

## 3. Effect resolution in scenes

When a `<scene>` file references an effect:

```xml
<effect id="com.alightcreative.effects.shake2" ...>
```

The runtime:

1. Looks up `com.alightcreative.effects.shake2` in `EffectLibrary`
2. If not found: skips the `<effect>` block with a warning (scene still loads)
3. If found: instantiates an `EffectInstance` with:
   - Reference to the `EffectDef`
   - Per-instance param values (from `<property>` children)
4. On first render: compiles the GLSL (if not cached)
5. On every render frame:
   - Updates uniforms (`acTime`, `acResolution`, param values)
   - Binds textures (`inputImg`, `comp`, `xDistBuf`)
   - Executes `<passes>` in order
   - Reads back final pixel buffer

## 4. Shape resolution

When a scene references a shape:

```xml
<shape s=".star" ...>
```

The runtime:

1. Resolves `.star` → `com.alightcreative.shapes.star` (prepends
   `com.alightcreative.shapes.`)
2. Looks up the `ShapeDef` in `ShapeLibrary`
3. Creates a `ShapeInstanceDesc` with:
   - Reference to `ShapeDef`
   - Param values from `<property>` children
4. Calls `getHandles(params)` to position resize grips (editor only)
5. Calls `getPath(params)` to get bezier segments
6. Hands the path to NanoVG for rasterization

The path is **recomputed every frame** if any param is animated. For
static params, the path is cached.

## 5. Media resolution

When a scene references media:

```xml
<media uri="am-internal:///2ABD87D81AB79ED66A53B0C5BA21F88255C6F92C.jpg" ...>
```

The runtime:

1. Parses the URI scheme:
   - `am-internal:///<sig>.<ext>` → look up in app's media cache by signature
   - `file:///...` → read from filesystem
   - `https://...` → download (cached by URL)
2. If using `sig`: checks if `<sig>.<ext>` exists in cache dir
3. If missing: extracts from the `.alight` package (which is a ZIP)
4. Decodes based on MIME type:
   - `image/jpeg` / `image/png` / `image/webp` → `BitmapFactory`
   - `video/mp4` → `MediaExtractor` + `MediaCodec`
   - `audio/...` → `MediaExtractor`

## 6. Project package format (`.alight`)

When a user shares or saves a project, AM writes a **project package**
with extension `.alight`. Internally this is a ZIP archive containing:

```
my-project.alight/
├── scene.xml              # The <scene> XML
├── manifest.json          # Package metadata
├── media/
│   ├── <sig1>.jpg         # Embedded media files
│   ├── <sig2>.mp4
│   └── ...
└── fonts/
    └── <fontname>.ttf     # Embedded fonts (if non-system)
```

The `am-internal:///` URI scheme references files inside this ZIP by
their signature. At load time, AM extracts the media to app-private
storage and the scene XML references them by signature.

The `manifest.json` contains:

```json
{
  "version": 1,
  "createdAt": 1606907860082,
  "amVersion": "5.0.273.1028425",
  "sceneFile": "scene.xml",
  "mediaCount": 3,
  "fontCount": 1
}
```

## 7. Editor save format

When the user hits "Save" in the editor, AM writes:

- `<project_id>.xml` to app-private storage — the current scene
- `<project_id>.meta.json` — metadata (thumbnail, last-modified, tags)
- `<project_id>.media/` — referenced media files (copied if external)

The XML format is identical to the export format. No proprietary
encoding.

## 8. Export pipeline

When exporting to MP4/PNG/GIF:

1. Render each frame:
   - For each layer in scene order:
     - Apply locally-applied effects (in declaration order)
     - Apply layer transform
     - Apply layer-level blend mode with composite-below
   - Composite result into output buffer
2. Encode output buffer with `MediaCodec` (H.264/AVC for MP4)
3. For PNG: write each frame as a separate file
4. For GIF: use bundled `giflib` (in `com.alightcreative.giflib`)

Export dimensions are taken from `exportWidth` / `exportHeight` scene
attributes (which can differ from `width` / `height`).

## 9. Backup format

Cloud backup (Google Drive / Firebase) uploads a ZIP of:

- All user-saved project XMLs
- All user-installed effect/shape XMLs
- A `backup_manifest.json` listing everything

Backup does NOT include built-in effect XMLs (those are in the APK and
reinstalled with the app).

## 10. Caching layers

| Cache | Location | Lifetime | Invalidation |
|-------|----------|----------|--------------|
| Compiled GLSL shaders | App-private | Persistent | Effect digest change |
| Decoded media | App-private | Session | Source file mtime change |
| Effect library index | Memory | Session | Always rebuilt on startup |
| Shape library index | Memory | Session | Always rebuilt on startup |
| String table | Memory | Session | Locale change |
| Project thumbnails | App-private | Persistent | Project mtime change |

## 11. Performance characteristics

From analyzing the code paths:

- **Effect compilation**: ~5–20ms per effect on modern phones (one-time)
- **Scene parse**: ~50–500ms for typical scenes (XMLPullParser)
- **Frame render**: 5–50ms per frame depending on effect count
- **Path recomputation**: 0.1–1ms per shape (JS execution overhead)

For AI-generated scenes targeting real-time playback:
- Keep effect count <20 per layer
- Avoid multi-pass effects (>2 passes) on more than 3 layers
- Prefer static shape params over animated ones (path caching)

## 12. Validation hooks

The runtime performs these checks at scene load:

- Every `<effect id="...">` resolves to a known effect (else skipped)
- Every `s=".xxx"` resolves to a known shape (else layer skipped)
- Every `<media uri="...">` resolves to a loadable file (else layer shows red)
- Every `<property name="..." type="..." value="...">` matches an
  existing param on the referenced effect/shape (else ignored)
- Keyframe `t` values are strictly increasing (else parser throws)

Invalid layers don't crash the scene — they're skipped with a log
warning. This makes the format **forgiving** for AI generation: small
errors produce partial output rather than total failure.

## 13. Next steps

- For the format specs: [`01-effect-xml.md`](01-effect-xml.md),
  [`02-shape-xml.md`](02-shape-xml.md), [`03-scene-project-xml.md`](03-scene-project-xml.md)
- For Java internals: [`09-app-internals.md`](09-app-internals.md)
- For the catalogs: [`../catalog/`](../catalog/)
