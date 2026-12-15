---
name: flutter-scene-3d-games
description: Build 3D games and realtime 3D apps in Flutter using the flutter_scene engine (Flutter GPU / Impeller) — covering project setup, the scene graph, the per-frame game loop, glTF model and animation loading, physics via flutter_scene_rapier, input, cameras, and asset pipeline. Use this skill whenever the user mentions flutter_scene, Flutter GPU, Impeller 3D, or asks about building a 3D game, 3D renderer, model viewer, or any realtime 3D experience in Flutter or Dart — even if they don't name the package. Also use it when they ask what 3D is possible in Flutter, or want to port a game idea (runner, racer, shooter, puzzle) to Flutter.
---

# Building 3D games with flutter_scene

`flutter_scene` is a realtime 3D engine for Flutter built on Flutter GPU and Impeller. It provides a
scene graph, PBR rendering, glTF import, skeletal animation, particles, and pluggable physics/audio.

This skill covers building a complete game with it. Work through **Setup** first — the most common
failure by far is a wrong Flutter channel, and no amount of correct game code fixes that.

## Critical constraint: read this before writing any code

`flutter_scene` requires the **Flutter `master` channel**. It depends on Flutter GPU, which has not
shipped to stable. The `flutter:` lower bound in its `pubspec.yaml` points at a stable release only
so pub.dev can resolve and score the package — that bound is *looser than the real requirement*.
Recent versions need a master build from **2026-06-09 or later** (when render-to-mip-level Flutter GPU
support landed).

Tell the user this explicitly and early. If they cannot run master, they cannot use this package, and
they should know that before investing in a design. Do not let a user discover this after writing a
game's worth of code.

The package is also **pre-1.0** and minor releases carry breaking changes. Pin an exact version in
`pubspec.yaml` and consult the CHANGELOG before upgrading. When APIs in this skill disagree with the
installed version, the installed version wins — verify against the real source rather than trusting
memory (see "Verifying against the source" at the end).

## Setup

```sh
flutter channel master && flutter upgrade
flutter config --enable-dart-data-assets   # one-time; enables build-hook asset outputs
```

`pubspec.yaml`:

```yaml
dependencies:
  flutter:
    sdk: flutter
  flutter_scene: 0.21.0          # pin exactly; pre-1.0 breaks between minors
  flutter_scene_rapier: ^0.1.0   # physics; omit if the game doesn't need it
  vector_math: ^2.1.4            # Vector3/Matrix4 used throughout
```

Run with:

```sh
flutter run --enable-flutter-gpu --enable-impeller   # native
flutter run -d chrome                                # web; uses built-in WebGL2 backend, no flags
```

Platform support: iOS and Android work with no configuration (Impeller is default). macOS, Windows,
and Linux need `--enable-impeller`. Web ships its own WebGL2 backend and works under both CanvasKit
and Skwasm.

Add `--dart-define=FLUTTER_SCENE_PROFILE=true` to print 120-frame render graph, culling, draw call,
and instance summaries. Reach for this before optimizing anything.

## Two API styles — choose deliberately

**Imperative** (`Scene` owned by the app). Build a `Scene`, mutate nodes directly each frame. This is
the right default for games, because a game loop wants to move things by writing transforms, not by
rebuilding a widget tree 60 times a second.

**Declarative** (`SceneView.declarative` with `SceneNode`/`SceneMesh`/`SceneModel` children). The view
owns the scene and widgets describe it. Good for model viewers, configurators, and mostly-static 3D
in an otherwise normal Flutter app. Avoid it for per-frame game logic.

The two compose: an app-owned `Scene` can have declarative subtrees layered over it.

## The game loop

`SceneView` drives a repaint every frame and calls `onTick` with elapsed time and a delta. This is the
game loop — all per-frame logic goes here.

```dart
import 'package:flutter/material.dart' hide BoxShape;
import 'package:flutter_scene/scene.dart' hide Material;
import 'package:vector_math/vector_math.dart' as vm;

class GameView extends StatefulWidget {
  const GameView({super.key});
  @override
  State<GameView> createState() => _GameViewState();
}

class _GameViewState extends State<GameView> {
  final Scene scene = Scene();
  final PerspectiveCamera camera = PerspectiveCamera(
    position: vm.Vector3(0, 5, -10),
    target: vm.Vector3(0, 0, 0),
  );

  @override
  Widget build(BuildContext context) {
    return SceneView(
      scene,
      camera: camera,
      onTick: (elapsed, deltaSeconds) {
        // All game logic: input, movement, spawning, collision, scoring.
        // Mutate node transforms directly. Do NOT call setState here.
      },
    );
  }
}
```

Two rules that matter:

- **Never call `setState` inside `onTick`.** The view already repaints every frame. Mutate the scene
  graph directly. Use `setState` only for 2D HUD state that genuinely changed (score, game-over), and
  even then prefer a `ValueNotifier` + `ValueListenableBuilder` so the 3D view isn't rebuilt.
- **Use `deltaSeconds`, never a fixed per-frame constant.** Frame rates vary across devices; movement
  scaled by a constant makes the game run at different speeds on different hardware.

`onTick` is paused while a loading gate is showing, and its first call after reveal carries a
single-frame delta rather than the whole load duration — so you don't get a giant delta spike.

If you need a fixed timestep (deterministic physics, replays), accumulate `deltaSeconds` and call
`scene.update(fixedStep)` yourself in a while-loop; `Scene.render` then skips its implicit wall-clock
tick for that frame.

## Core API

Detailed signatures live in `references/api-reference.md` — read it when writing real code. The
essentials:

**Scene graph.** `Scene()` is the root. `scene.add(node)`, `scene.remove(node)`, `scene.removeAll()`.
`Node` is a transform that may carry a `Mesh` and children: `node.add(child)`, `node.addMesh(mesh)`,
`node.getChildByName(name)`, and `node.localTransform = Matrix4...` to move it.

**Loading models.** `Node.fromGlbAsset(path)` and `Node.fromGlbBytes(bytes)` for runtime glTF; both
return `Future<Node>`. `loadScene(...)` loads preprocessed `.fsceneb` packages, which is faster and
what you want for shipped content.

**Geometry.** Built-in primitives (`CuboidGeometry`, `SphereGeometry`, `CapsuleGeometry`,
`CylinderGeometry`, `IcosphereGeometry`, `PlaneGeometry`, `TorusGeometry`, and more) let you grey-box
an entire game before any art exists. Strongly prefer this for the first playable.

**Materials.** `Mesh(geometry, material)`. `PhysicallyBasedMaterial(...)` with `baseColorFactor`,
`metallicFactor`, `roughnessFactor`; `UnlitMaterial(colorTexture:)` for flat/stylized looks. A
built-in procedural studio environment means models look reasonable with zero lighting setup — do
not spend time on lighting until the game plays well.

**Camera.** `PerspectiveCamera(fovRadiansY:, position:, target:, up:, fovNear:, fovFar:)`. Mutate
`position`/`target` in `onTick` for follow cameras.

**Animation.** `node.findAnimationByName(name)` → `node.createAnimationClip(animation)` → an
`AnimationClip` with `play()`, `pause()`, `stop()`, `loop`, `weight`, `playbackTimeScale`, `seek()`.
Clips created on the same node blend automatically, which is how you cross-fade run→jump.

**Picking.** `raycastNode` / `raycastNodeAll` return `SceneRaycastHit`s — use for click-to-select,
shooting, and ground checks.

## Game patterns

`references/game-patterns.md` has worked implementations of the patterns most games need: object
pooling and chunk recycling (endless runners), follow/chase cameras, keyboard and touch input,
lightweight AABB collision vs. full physics, spawning systems, and HUD overlays. Read it when
implementing any of those — they're generic game-dev structure that the engine does not provide.

The single most important one: **for scrolling/endless games, move the world past a near-stationary
player and recycle geometry**, rather than translating the player forever into unbounded coordinates.

## Physics

Physics is an optional, pluggable contract — import it separately:

```dart
import 'package:flutter_scene/physics.dart';
import 'package:flutter_scene_rapier/flutter_scene_rapier.dart';

final world = PhysicsWorld(RapierWorld());
```

Backends: `flutter_scene_rapier` (Rapier, prebuilt native binaries + wasm) or `flutter_scene_box3d`.
`BasicSimulation()` is a pure-Dart option for queries and triggers without a full solver.

Shapes include `BoxShape`, `SphereShape`, `CapsuleShape`, `CylinderShape`, `ConvexHullShape`,
`TriMeshShape`, `HeightFieldShape`, `CompoundShape`. `RigidBody`, `Collider`, joints, and
`KinematicCharacterController` are the components you attach to nodes.

Guidance: use `KinematicCharacterController` for player characters (predictable, no fighting the
solver) and dynamic `RigidBody`s for objects meant to tumble. For simple arcade games, skip physics
entirely — hand-rolled AABB overlap tests are faster and far more predictable than a full solver.

## Assets

- **Models**: glTF binary `.glb`. Import at runtime, or pre-convert to `.fsceneb` at build time via
  build hooks for faster loads.
- **Animations**: bundled as clips inside the character's `.glb`.
- **Textures**: embedded PBR maps work; KTX2 with mip chains (`.fstex`) for production.
- **Environments**: HDR/EXR for image-based lighting — optional, there's a built-in studio default.
- **Audio**: `flutter_scene_soloud` / `flutter_scene_fmod` exist in the repo but are **not yet
  published to pub.dev**, so they need a git dependency. Treat audio as a later milestone and warn
  the user rather than writing code against an unavailable package.

Free sources worth suggesting: Mixamo (rigged characters with run/jump/roll clips), Kenney.nl (CC0
low-poly packs), Poly Haven (HDRIs, PBR textures).

**Generated files** (`.shaderbundle`, `.fsceneb`, `.fstex`) are engine-coupled build intermediates.
Keep source assets in version control; never commit generated files and never list them in
`flutter.assets`. Add them to `.gitignore`.

## Gotchas

**Name collisions with Flutter.** `flutter_scene`'s `Material` collides with Flutter's Material
widget, and its physics `BoxShape` collides with Flutter's painting `BoxShape`. Hide the conflicts:

```dart
import 'package:flutter/material.dart' hide BoxShape;
import 'package:flutter_scene/scene.dart' hide Material;
```

**Don't reach into `lib/src`.** Some repo examples do (with an ignore comment) because they're
in-repo. Application code should stay on the public API from `package:flutter_scene/scene.dart`; if
something you need isn't exported, say so rather than importing private paths that will break.

**Resource lifetime.** Use `ResourceGroup` to scope loads to a level; `dispose()` releases the claims
it took. For memory pressure, `takeMemoryReport()` shows what shared caches are pinning, and
`releaseTexture` / `releaseScene` / `clearTextureCache` / `clearSceneTemplateCache` free them. Tearing
down a level mid-load is a real case the engine handles — use groups rather than manual bookkeeping.

**Performance.** Reach for `InstancedMesh` for many copies of the same object (coins, trees, bullets),
automatic geometry LODs for distant detail, `Node.castsShadows = false` to keep meshes out of shadow
passes, and `Scene.warmUp()` to prepare pipelines before gameplay so the first frames don't stutter.
Profile with the `FLUTTER_SCENE_PROFILE` define before optimizing.

## Recommended build order

Games fail from scope, not from engine limits. Push for this sequence:

1. Grey-box with primitive geometry — no art, no physics. Get the core loop playable.
2. Add input and camera. Confirm it *feels* right; this is where the game is won or lost.
3. Add collision (AABB first, physics only if genuinely needed).
4. Swap primitives for real `.glb` models and animation.
5. Add particles, post-processing, audio, and polish last.

## Verifying against the source

This package moves fast and is pre-1.0. When an API here doesn't match what's installed, check the
real source rather than guessing — `raw.githubusercontent.com` serves files directly and isn't subject
to the GitHub API rate limit:

```sh
curl -s https://raw.githubusercontent.com/bdero/flutter_scene/master/packages/flutter_scene/lib/scene.dart
curl -s https://raw.githubusercontent.com/bdero/flutter_scene/master/packages/flutter_scene/CHANGELOG.md
```

The example app at `examples/flutter_app` ships ~40 feature examples and is the most reliable
reference for current API. Files like `example_physics.dart`, `example_physics_car.dart`,
`example_shapes.dart`, `example_animation.dart`, `example_particles.dart`, and
`example_multiplayer.dart` map directly onto common game needs. Point users there, and read them
before writing non-trivial code.

Docs and community: <https://fscene.dev>, and a Discord linked from the repo README.
