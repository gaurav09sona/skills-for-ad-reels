# flutter_scene API reference

Signatures verified against `bdero/flutter_scene` `master` (package version 0.21.0). This package is
pre-1.0 and breaks between minor releases — if something here doesn't compile, check the installed
version's source before assuming the code is wrong.

## Contents

- [Imports](#imports)
- [Scene](#scene)
- [Node](#node)
- [Camera](#camera)
- [Geometry](#geometry)
- [Materials](#materials)
- [Mesh](#mesh)
- [Animation](#animation)
- [SceneView widget](#sceneview-widget)
- [Declarative widgets](#declarative-widgets)
- [Raycasting](#raycasting)
- [Lighting and environment](#lighting-and-environment)
- [Post-processing](#post-processing)
- [Instancing and performance](#instancing-and-performance)
- [Resource management](#resource-management)
- [Physics](#physics)

## Imports

```dart
import 'package:flutter_scene/scene.dart';    // core engine
import 'package:flutter_scene/physics.dart';  // physics contract (optional)
import 'package:vector_math/vector_math.dart' as vm;
```

Hide colliding names when Flutter's Material library is also imported:

```dart
import 'package:flutter/material.dart' hide BoxShape;
import 'package:flutter_scene/scene.dart' hide Material;
```

Everything public comes from `package:flutter_scene/scene.dart`. Do not import `lib/src/...` in
application code.

## Scene

```dart
final scene = Scene();

scene.add(Node child);
scene.addAll(Iterable<Node> children);
scene.addMesh(Mesh mesh);
scene.remove(Node child);
scene.removeAll();

scene.update(double deltaSeconds);   // advance with an explicit timestep
Future<void> scene.warmUp({bool includeOffscreen});
Future<void> scene.loadEnvironment(...);

static Future<void> Scene.initializeStaticResources();
```

Calling `scene.update(dt)` makes `Scene.render` skip its implicit wall-clock tick for that frame —
this is how you drive a fixed timestep.

`AntiAliasingMode` and `SceneGraph` are also exported from the same file.

## Node

A transform in the graph that can carry a mesh, children, components, and animations.

```dart
// Loading
static Future<Node> Node.fromGlbAsset(String assetPath);
static Future<Node> Node.fromGlbBytes(Uint8List bytes);
static Future<Node> Node.fromGltfBytes(...);
// loadScene(...) loads preprocessed .fsceneb packages by source path

// Hierarchy
node.add(Node child);
node.addAll(Iterable<Node> children);
node.addMesh(Mesh mesh);
node.remove(Node child);
node.removeAll();
Node? node.getChildByName(String name, {bool excludeAnimationPlayers = false});

// Transform
node.localTransform = vm.Matrix4...;

// Components (physics bodies, colliders, audio, widget textures)
node.addComponent(Component component);
node.removeComponent(Component component);

// Animation
List<Animation> node.parsedAnimations;
Animation? node.findAnimationByName(String name);
AnimationClip node.createAnimationClip(Animation animation);
void node.removeAnimationClip(AnimationClip clip);

// Rendering
node.castsShadows = false;   // exclude from shadow passes
node.combinedWorldBounds;    // world-space AABB, useful with PerspectiveCamera.forBounds
```

Transforms are `Matrix4` from `vector_math`. Compose them rather than mutating in place:

```dart
node.localTransform = vm.Matrix4.translation(position)
  * vm.Matrix4.rotationY(yaw)
  * vm.Matrix4.diagonal3Values(scale, scale, scale);
```

## Camera

```dart
PerspectiveCamera({
  double fovRadiansY = 45 * degrees2Radians,
  vm.Vector3? position,   // default (0, 0, -5)
  vm.Vector3? target,     // default origin
  vm.Vector3? up,         // default (0, 1, 0)
  double fovNear = 0.1,
  double fovFar = 1000.0,
});
```

There is also a constructor that frames a model's bounds (from `Node.combinedWorldBounds`) so it
fills the view — useful for model viewers where you don't know the model's scale ahead of time.

Note the default camera sits at **negative Z** looking toward the origin, which matches the direction
glTF models face after import. If a loaded model appears backwards, this is usually why.

## Geometry

Built-in primitives, all exported from `scene.dart`:

`CuboidGeometry`, `SphereGeometry`, `IcosphereGeometry`, `CapsuleGeometry`, `CylinderGeometry`,
`ConeGeometry` (via the primitives set), `PlaneGeometry`, `DiscGeometry`, `RingGeometry`,
`TorusGeometry`, `WedgeGeometry`.

Also available: `LineSegmentsGeometry`, `PolylineGeometry` (with `DashPattern`, `PolylineCap`,
`PolylineWidthMode`), `BillboardGeometry` (with `BillboardFacing`), and swept geometry —
`ExtrudeGeometry`, `RibbonGeometry`, `TubeGeometry`.

Procedural building blocks: `GeometryBuilder`, `MeshGeometry`, `MeshData`, `GeometryBufferArena`
(lower-overhead immutable mesh batches), and `GeometryBuilder.build({bufferArena, retainCpuData})`.

Custom vertex layouts: `setVertexLayout` plus the public `VertexAttributeDescriptor`,
`VertexBufferDescriptor`, `VertexLayoutDescriptor`.

## Materials

```dart
PhysicallyBasedMaterial({ ... });   // properties default to neutral
material.baseColorFactor = vm.Vector4(1, 0, 0, 1);
material.metallicFactor = 0.0;
material.roughnessFactor = 0.5;
material.baseColorTexture = ...;

UnlitMaterial({TextureSource? colorTexture});
```

`PhysicallyBasedMaterial` supports every ratified `KHR_materials_*` glTF extension, plus
`KHR_texture_transform` per texture and both UV0/UV1 channels.

For custom shading, `ShaderMaterial` owns both stages — pass a `vertexShader` per `MeshVariant` so
skinned and shadow passes can differ, and set uniforms/textures per `ShaderStage`. Debug builds
validate uniform blocks against shader reflection and raise named exceptions for misspelled blocks
or undersized buffers, so develop custom materials in debug.

## Mesh

```dart
Mesh(Geometry geometry, Material material);
Mesh.primitives({required List<MeshPrimitive> primitives});
Mesh clone();
```

## Animation

```dart
final anim = node.findAnimationByName('Run');
final clip = node.createAnimationClip(anim!);

clip.play();
clip.pause();
clip.stop();
clip.replay();
clip.gotoAndPlay(double time);
clip.seek(double time);
clip.advance(double deltaTime);

clip.loop = true;              // default false
clip.playing;                  // bool
clip.weight = 1.0;             // blend weight
clip.playbackTimeScale = 1.0;  // 2 = double speed, negative = reverse
clip.playbackTime;             // double, get/set
```

Clips start **paused at time 0** — you must call `play()`. Multiple clips on one node blend
automatically via an internal `AnimationPlayer`, so cross-fading is a matter of animating `weight`:

```dart
runClip.weight = blend;
jumpClip.weight = 1.0 - blend;
```

## SceneView widget

```dart
SceneView(
  Scene scene, {
  Camera? camera,
  SceneCameraBuilder? cameraBuilder,   // build a camera per frame from elapsed time
  ViewsBuilder? viewsBuilder,          // split-screen / multi-view
  bool autoTick = true,
  double? pixelRatio,
  SceneTickCallback? onTick,
  Widget? loading,
  SceneLoadingBuilder? loadingBuilder, // receives progress 0..1
  Duration revealMinDuration = Duration.zero,
  bool warmUp = false,
  bool debugWidgetInput = false,
  List<Widget> children = const [],
})
```

At most one of `camera`, `cameraBuilder`, `viewsBuilder` may be given (asserted). With none, the
view renders through `Scene.camera`, falling back to a default — so `SceneView(scene)` always renders
something.

```dart
typedef SceneTickCallback = void Function(Duration elapsed, double deltaSeconds);
```

`onTick` is not called while a loading gate is displayed, and its first call after reveal carries a
single-frame delta rather than the entire loading duration.

`pixelRatio` below 1.0 is the cheapest meaningful performance win on mobile — render at reduced
resolution and let Flutter upscale.

## Declarative widgets

```dart
SceneView.declarative(
  environment: ...,
  environmentIntensity: 1.0,
  exposure: 1.0,
  toneMapping: ToneMappingMode.pbrNeutral,
  children: [
    SceneMesh(geometry: geometry, material: material),
    SceneModel(source: AssetModelSource('assets/model.glb')),
    SceneNode(...),
  ],
)
```

Exported: `SceneNode`, `SceneMesh`, `SceneModel`, `SceneSubtree`, `SceneNodeController`,
`SceneNodeHost`, `SceneScope`, `SceneAnimationSpec`, `SceneModelSource`, `AssetModelSource`,
`MemoryModelSource`.

Scene-level props are identity-diffed; omitting a prop restores its default on a later build. Use
this style for viewers and configurators, not for per-frame game logic.

## Raycasting

```dart
SceneRaycastHit? raycastNode(...);
List<SceneRaycastHit> raycastNodeAll(...);
```

Plus `ScenePointer` for pointer input mapped into the scene. Use for click-to-select, ground checks,
and hitscan weapons.

## Lighting and environment

`SunLight`, `DirectionalLight`, point and spot lights. Directional and spot lights cast shadows;
both support `cacheStaticShadows` for static geometry.

`EnvironmentMap`, `Environment`, `EnvironmentSettings`, `EnvironmentVolume` (with `BoxVolumeBounds`,
`SphereVolumeBounds`, `blendEnvironmentVolumes`), `Skybox`, `SkyEnvironment`, `SunSky`,
`GradientSkySource`, `PhysicalSkySource`, `ShaderSkySource`.

HDR/EXR decoding: `decodeRadianceHdr`, `decodeOpenExr`, `decodeEquirectHdrImage`,
`prefilterEquirectRadiance`.

A procedural studio environment is applied by default, so imported models are lit without setup.

## Post-processing

`PostProcessSettings` with `BloomSettings`, `ColorGradingSettings`, `VignetteSettings`,
`FilmGrainSettings`, `ChromaticAberrationSettings`. Plus `PostEffect` / `PostInsertion` for custom
passes, `ToneMappingMode`, and `AntiAliasingMode`.

The stack also covers HDR tone mapping, physical camera exposure, auto eye adaptation, fog, god rays,
screen-space reflections, and depth of field with bokeh.

## Instancing and performance

```dart
instancedMesh.addInstance(color: ...);
instancedMesh.setInstanceColor(...);
instancedMesh.updateInstanceTransforms(...);   // allocation-light bulk motion
instancedMesh.cullInstances(...);              // opt-in per-instance culling
instancedMesh.sortTransparentInstances(...);   // skip unneeded particle sorting
```

Note: as of 0.21.0 instanced vertex layouts **require** `instance_color` and use an 80-byte instance
stride (was 64). This was a breaking change — code written against older versions needs updating.

Also: automatic geometry LODs, `RenderView.cullingPlanes` for application-defined frustum planes,
`Scene.warmUp(includeOffscreen:)`, and `Node.castsShadows`.

Profile with `--dart-define=FLUTTER_SCENE_PROFILE=true`, which prints 120-frame summaries of the
render graph, culling, encoding, instance packing, binding, bytes, draws, and instances.

## Resource management

```dart
final group = ResourceGroup();
group.track(someLoadFuture);   // scope a load to the group's lifetime
group.dispose();               // releases the claims it took

takeMemoryReport();            // what shared caches are pinning
releaseTexture(...);
releaseScene(...);
clearTextureCache();
clearSceneTemplateCache();
loadTexture(...);
```

`ResourceGroup` handles being disposed while a tracked load is still in flight — which is exactly what
tearing down a level mid-load does. Prefer it over manual bookkeeping.

## Physics

```dart
import 'package:flutter_scene/physics.dart';
import 'package:flutter_scene_rapier/flutter_scene_rapier.dart';

final world = PhysicsWorld(RapierWorld());
```

Backends: `RapierWorld` (`flutter_scene_rapier`), `Box3dPhysicsWorld` (`flutter_scene_box3d`), or
`BasicSimulation()` for pure-Dart queries and triggers without a full solver.

Shapes: `BoxShape`, `SphereShape`, `CapsuleShape`, `CylinderShape`, `ConvexHullShape`, `TriMeshShape`,
`HeightFieldShape`, `CompoundShape` (with `CompoundChild`).

Components: `RigidBody`, `Collider`, joints (`JointAxis`, `JointAxisConfig`, `JointAxisMotion`,
`JointMotor`, `JointMotorModel`), `KinematicCharacterController` (with `CharacterMovement`),
`PhysicsMaterial`, `CombineRule`, `BodyType`, `PoseTarget` / `SimplePoseTarget`.

For backend-specific features beyond the shared contract, downcast `PhysicsWorld.simulation` and
drive it via `RigidBody.handle` / `Collider.handles` / `Joint.handle`.
