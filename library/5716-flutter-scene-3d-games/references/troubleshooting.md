# flutter_scene troubleshooting

Ordered roughly by how often each one bites. When a user reports "it doesn't work," check the first
three before anything else — they account for most failures.

## Build and setup

**Compile errors referencing Flutter GPU, or the package won't resolve.**
Almost always the wrong Flutter channel. `flutter_scene` requires the **master** channel; Flutter GPU
hasn't shipped to stable. The `flutter:` bound in its pubspec points at a stable release only so
pub.dev can score the package, so `pub get` succeeding proves nothing.

```sh
flutter channel master && flutter upgrade
flutter --version    # confirm a master build from 2026-06-09 or later
```

**Assets or shaders not found at runtime.**
Data assets not enabled. This is one-time, per machine:

```sh
flutter config --enable-dart-data-assets
```

**Black screen / nothing renders on desktop.**
Impeller isn't on. It's default on iOS and Android but must be enabled on macOS, Windows, and Linux:

```sh
flutter run --enable-flutter-gpu --enable-impeller
```

Web needs no flags — it uses the package's built-in WebGL2 backend under both CanvasKit and Skwasm.

**API in the docs doesn't match the installed version.**
Expected: the package is pre-1.0 and breaks between minor releases. Pin an exact version, read the
CHANGELOG when upgrading, and verify against source:

```sh
curl -s https://raw.githubusercontent.com/bdero/flutter_scene/master/packages/flutter_scene/CHANGELOG.md
```

Note the GitHub *API* rate-limits aggressively when unauthenticated, but `raw.githubusercontent.com`
serves files fine.

## Compile errors

**`Material` is ambiguous / `BoxShape` is ambiguous.**
Name collisions with Flutter's own libraries:

```dart
import 'package:flutter/material.dart' hide BoxShape;
import 'package:flutter_scene/scene.dart' hide Material;
```

**Something isn't exported (`IndexType`, `VertexFormat`, internal types).**
Check the current exports in `lib/scene.dart` — several types became public in 0.21.0. Do not work
around it by importing `package:flutter_scene/src/...`; repo examples do this with an ignore comment
because they're in-repo, but application code that does it will break on upgrade. If a genuinely
needed type isn't public, say so rather than reaching into `src`.

**Instanced rendering broke after upgrading.**
0.21.0 made instanced vertex layouts require `instance_color` and changed the instance stride from 64
to 80 bytes. This was a documented breaking change; instancing code from earlier versions needs
updating.

## Rendering problems

**Model appears backwards or the camera looks the wrong way.**
The default camera sits at negative Z (`(0, 0, -5)`) looking at the origin, matching the direction
glTF models face after import. If you moved the camera to positive Z, you're behind the model.

**Model is invisible, or fills the entire screen.**
Scale mismatch — glTF models vary wildly in unit scale. Frame it from its own bounds rather than
guessing: use `Node.combinedWorldBounds` with the `PerspectiveCamera` constructor that fits bounds,
or scale the node's transform. Also check `fovNear`/`fovFar` aren't clipping it.

**Model loads but is black or untextured.**
Textures may not have been embedded in the `.glb`. Re-export with textures embedded. Note the engine
applies a procedural studio environment by default, so a *correctly* loaded PBR model should look
reasonable with no lighting setup at all — black usually means the material or texture didn't import.

**Animation doesn't play.**
Clips start **paused at time 0**. You must call `clip.play()`, and set `clip.loop = true` for looping
animations. Also confirm the clip name: `node.findAnimationByName('Run')` returns null if the exporter
named it differently. Enumerate `node.parsedAnimations` to see what actually exists.

**Shadows missing on some objects.**
Check `node.castsShadows`. Only directional and spot lights cast shadows. If shadows look stale on
moving objects, `cacheStaticShadows` is intended for static geometry only.

## Runtime behaviour

**Game runs at different speeds on different devices.**
Movement scaled by a per-frame constant instead of `deltaSeconds`. Every rate must be multiplied by
the delta.

**Objects tunnel through each other after a stall or app backgrounding.**
One enormous delta stepped everything past collision. Clamp it:

```dart
final step = dt.clamp(0.0, 1.0 / 20.0);
```

**Stutter or jank on the first few seconds of gameplay.**
Pipeline compilation on first use. Set `warmUp: true` on `SceneView`, or call
`Scene.warmUp(includeOffscreen: true)` before gameplay starts.

**Frame rate degrades over time.**
Usually nodes accumulating because nothing releases them. Pool and recycle rather than creating per
spawn, and confirm `scene.remove()` is actually called. Check what's pinned with `takeMemoryReport()`.

**Crash when leaving a level while assets are still loading.**
Use `ResourceGroup` and `group.track(...)` — it's built to handle disposal mid-load, and `dispose()`
releases the claims it took.

## Performance

Profile before optimizing:

```sh
flutter run --dart-define=FLUTTER_SCENE_PROFILE=true
```

This prints 120-frame summaries of the render graph, culling, encoding, instance packing, binding,
bytes, draws, and instances. Read it before guessing.

In rough order of payoff:

1. **Reduce `pixelRatio`** on `SceneView` — cheapest meaningful win on mobile.
2. **Instance repeated objects** (`InstancedMesh`) instead of one node each.
3. **Disable shadow casting** on objects that don't need it (`node.castsShadows = false`).
4. **Reuse geometry and materials** across pooled nodes rather than constructing per spawn.
5. **Cut post-processing** — bloom, SSR, and depth of field are expensive; drop them on low-end.
6. **Use LODs and culling** (`RenderView.cullingPlanes`, per-instance culling).

Always profile on a real target device. Desktop performance tells you nothing about a mid-range phone.

## Ecosystem gaps

**Audio packages aren't on pub.dev.** `flutter_scene_soloud` and `flutter_scene_fmod` live in the repo
but are not published. They require a git dependency. Warn the user before designing around audio.

**The editor isn't published either.** `flutter_scene_editor` and `flutter_scene_mcp` are in
development in the repo, not on pub.dev.

Published today: `flutter_scene`, `flutter_scene_rapier`, `flutter_scene_box3d`.

## Where to look next

The example app (`examples/flutter_app`) ships ~40 feature examples and is the most reliable, current
reference. Directly relevant to games: `example_physics.dart`, `example_physics_car.dart`,
`example_shapes.dart`, `example_animation.dart`, `example_particles.dart`, `example_multiplayer.dart`,
`example_audio.dart`, `example_split_screen.dart`, `example_stress_tests.dart`.

```sh
git clone https://github.com/bdero/flutter_scene
cd flutter_scene && flutter pub get
flutter config --enable-dart-data-assets
cd examples/flutter_app
flutter create . --platforms=macos,ios,android,linux,windows,web
flutter run --enable-flutter-gpu --enable-impeller
```

Docs: <https://fscene.dev> and <https://fscene.dev/getting-started>. Discord is linked from the repo
README.
