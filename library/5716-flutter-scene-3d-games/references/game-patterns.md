# Game patterns for flutter_scene

The engine gives you rendering, physics, and animation. It does not give you game *structure* —
pooling, spawning, state machines, input mapping. That's generic game-dev work, and it's where most
of the effort in a real project goes. These are the patterns most games need.

All examples assume:

```dart
import 'package:flutter/material.dart' hide BoxShape;
import 'package:flutter_scene/scene.dart' hide Material;
import 'package:vector_math/vector_math.dart' as vm;
```

## Contents

- [Project structure](#project-structure)
- [Scrolling worlds and object pooling](#scrolling-worlds-and-object-pooling)
- [Follow camera](#follow-camera)
- [Keyboard input](#keyboard-input)
- [Touch and swipe input](#touch-and-swipe-input)
- [Lane-based movement](#lane-based-movement)
- [Jump arcs without physics](#jump-arcs-without-physics)
- [Lightweight AABB collision](#lightweight-aabb-collision)
- [Animation state machine](#animation-state-machine)
- [HUD overlay without rebuilding the 3D view](#hud-overlay-without-rebuilding-the-3d-view)
- [Game state and pausing](#game-state-and-pausing)
- [Loading gates](#loading-gates)

## Project structure

A layout that scales past the prototype:

```
lib/
  main.dart
  game/
    game_controller.dart   // owns Scene, game state, the tick
    player.dart            // player node, movement, animation state
    spawner.dart           // what appears when
    pool.dart              // reusable node pools
    collision.dart         // overlap tests
    config.dart            // tunables: speeds, spawn rates, lane width
  ui/
    hud.dart
    game_over.dart
```

Keep tunables in one file. Games need constant retuning, and hunting magic numbers across files is
the main thing that makes iteration slow.

## Scrolling worlds and object pooling

For endless runners, racers, and anything with a scrolling world: **do not translate the player
forever**. Move the world toward a near-stationary player and recycle geometry behind the camera.
This keeps coordinates small (avoiding float precision drift) and caps object count.

```dart
class NodePool {
  NodePool(this._create, {int initialSize = 16}) {
    for (var i = 0; i < initialSize; i++) {
      _available.add(_create());
    }
  }

  final Node Function() _create;
  final List<Node> _available = [];
  final List<Node> _active = [];

  List<Node> get active => _active;

  Node acquire(Scene scene) {
    final node = _available.isNotEmpty ? _available.removeLast() : _create();
    _active.add(node);
    scene.add(node);
    return node;
  }

  void release(Node node, Scene scene) {
    _active.remove(node);
    scene.remove(node);
    _available.add(node);
  }

  void releaseAll(Scene scene) {
    for (final node in List.of(_active)) {
      release(node, scene);
    }
  }
}
```

Recycling in the tick:

```dart
void tickWorld(double dt) {
  worldZ += speed * dt;

  for (final obstacle in List.of(obstaclePool.active)) {
    final z = obstacleZ[obstacle]! - worldZ;
    if (z < despawnBehindCamera) {
      obstaclePool.release(obstacle, scene);
      obstacleZ.remove(obstacle);
      continue;
    }
    obstacle.localTransform = vm.Matrix4.translation(
      vm.Vector3(obstacleX[obstacle]!, 0, z),
    );
  }
}
```

For ground/track chunks, keep a small ring of segments and when one passes behind the camera, move it
to the far end rather than destroying it. Three to five chunks is usually enough.

**Reuse geometry and material objects across pooled nodes.** Creating a new `CuboidGeometry` per
spawn defeats the point of pooling — build them once and share.

## Follow camera

Smoothly trailing the player reads far better than a rigid attachment. Damp toward a target:

```dart
void updateCamera(double dt) {
  final desired = playerPosition + cameraOffset; // e.g. (0, 5, -10)

  // Frame-rate independent damping. Higher stiffness = tighter follow.
  final t = 1.0 - math.exp(-stiffness * dt);

  camera.position = camera.position + (desired - camera.position) * t;
  camera.target = camera.target + (playerPosition - camera.target) * t;
}
```

Use `1 - exp(-k * dt)` rather than a fixed lerp factor — a plain `lerp(a, b, 0.1)` per frame gives
different behaviour at 30fps vs 120fps.

## Keyboard input

Track held keys rather than reacting to raw events, so movement is continuous:

```dart
final Set<LogicalKeyboardKey> _held = {};

Widget build(BuildContext context) {
  return KeyboardListener(
    focusNode: _focusNode..requestFocus(),
    onKeyEvent: (event) {
      if (event is KeyDownEvent) _held.add(event.logicalKey);
      if (event is KeyUpEvent) _held.remove(event.logicalKey);
    },
    child: SceneView(scene, camera: camera, onTick: _tick),
  );
}

void _tick(Duration elapsed, double dt) {
  var move = vm.Vector3.zero();
  if (_held.contains(LogicalKeyboardKey.keyW)) move.z += 1;
  if (_held.contains(LogicalKeyboardKey.keyS)) move.z -= 1;
  if (_held.contains(LogicalKeyboardKey.keyA)) move.x -= 1;
  if (_held.contains(LogicalKeyboardKey.keyD)) move.x += 1;

  if (move.length2 > 0) {
    move.normalize();
    playerPosition += move * (moveSpeed * dt);
  }
}
```

Normalizing prevents diagonal movement being faster than axis movement — a classic bug.

## Touch and swipe input

Detect a discrete swipe direction from a drag:

```dart
GestureDetector(
  onHorizontalDragEnd: (details) {
    final v = details.primaryVelocity ?? 0;
    if (v.abs() > swipeThreshold) {
      v > 0 ? onSwipeRight() : onSwipeLeft();
    }
  },
  onVerticalDragEnd: (details) {
    final v = details.primaryVelocity ?? 0;
    if (v.abs() > swipeThreshold) {
      v > 0 ? onSwipeDown() : onSwipeUp();
    }
  },
  child: SceneView(scene, camera: camera, onTick: _tick),
)
```

Queue the input and consume it in the tick rather than mutating game state from the gesture callback
— it keeps all state changes on one timeline and makes pausing trivial.

## Lane-based movement

Snapping between discrete lanes needs no physics — just animate toward a target X:

```dart
int lane = 1;                       // 0, 1, 2
static const laneWidth = 2.0;
double get targetX => (lane - 1) * laneWidth;

void tickLane(double dt) {
  final t = 1.0 - math.exp(-laneStiffness * dt);
  playerX += (targetX - playerX) * t;
}

void moveLeft()  => lane = (lane - 1).clamp(0, 2);
void moveRight() => lane = (lane + 1).clamp(0, 2);
```

## Jump arcs without physics

A scripted arc is more predictable and tunable than a physics jump, and for most arcade games it
feels better:

```dart
bool jumping = false;
double jumpT = 0;
static const jumpDuration = 0.6;
static const jumpHeight = 2.0;

void startJump() {
  if (jumping) return;
  jumping = true;
  jumpT = 0;
}

void tickJump(double dt) {
  if (!jumping) { playerY = 0; return; }
  jumpT += dt;
  final p = (jumpT / jumpDuration).clamp(0.0, 1.0);
  playerY = math.sin(p * math.pi) * jumpHeight;   // smooth up-and-down arc
  if (p >= 1.0) { jumping = false; playerY = 0; }
}
```

Swap `sin` for a custom curve if you want a snappier rise and slower fall.

## Lightweight AABB collision

For arcade games, axis-aligned box overlap is faster and far more predictable than a physics solver:

```dart
class Aabb {
  const Aabb(this.center, this.halfExtents);
  final vm.Vector3 center;
  final vm.Vector3 halfExtents;

  bool overlaps(Aabb other) {
    return (center.x - other.center.x).abs() <= halfExtents.x + other.halfExtents.x
        && (center.y - other.center.y).abs() <= halfExtents.y + other.halfExtents.y
        && (center.z - other.center.z).abs() <= halfExtents.z + other.halfExtents.z;
  }
}
```

Shrink the player's box slightly relative to its visual mesh. Players forgive a near-miss that should
have hit; they don't forgive a hit that looked like a miss.

Only reach for `PhysicsWorld` when you actually need simulation — tumbling debris, stacking, vehicles,
ragdolls. See the physics section of `api-reference.md`.

## Animation state machine

Keep animation driven by game state rather than scattered `play()` calls:

```dart
enum PlayerState { idle, run, jump, roll, crash }

class PlayerAnimator {
  PlayerAnimator(this.node) {
    for (final entry in {
      PlayerState.idle: 'Idle',
      PlayerState.run: 'Run',
      PlayerState.jump: 'Jump',
      PlayerState.roll: 'Roll',
      PlayerState.crash: 'Death',
    }.entries) {
      final anim = node.findAnimationByName(entry.value);
      if (anim == null) continue;                 // model may lack the clip
      final clip = node.createAnimationClip(anim)
        ..loop = entry.key == PlayerState.idle || entry.key == PlayerState.run
        ..weight = 0.0;
      clip.play();
      _clips[entry.key] = clip;
    }
  }

  final Node node;
  final Map<PlayerState, AnimationClip> _clips = {};
  PlayerState _current = PlayerState.idle;

  void setState(PlayerState state) => _current = state;

  void tick(double dt) {
    // Cross-fade weights toward the current state.
    final t = 1.0 - math.exp(-12.0 * dt);
    for (final entry in _clips.entries) {
      final target = entry.key == _current ? 1.0 : 0.0;
      entry.value.weight += (target - entry.value.weight) * t;
    }
  }
}
```

Clips created on the same node blend automatically, so holding all clips playing at varying weights
is the intended approach. Null-check `findAnimationByName` — clip names vary by model and exporter,
and a missing clip should degrade rather than crash.

## HUD overlay without rebuilding the 3D view

Never `setState` from `onTick`. Use a `ValueNotifier` so only the HUD text rebuilds:

```dart
final score = ValueNotifier<int>(0);

Stack(
  children: [
    SceneView(scene, camera: camera, onTick: _tick),
    Positioned(
      top: 40, left: 20,
      child: ValueListenableBuilder<int>(
        valueListenable: score,
        builder: (_, value, __) => Text('$value',
          style: const TextStyle(fontSize: 32, color: Colors.white)),
      ),
    ),
  ],
)
```

In the tick, `score.value = newScore;` — assign only when it actually changes, since `ValueNotifier`
notifies on every assignment of a different value.

## Game state and pausing

A single enum gates the tick, which keeps pause/resume from leaking into every subsystem:

```dart
enum GamePhase { menu, playing, paused, gameOver }

void _tick(Duration elapsed, double dt) {
  if (phase != GamePhase.playing) return;   // world frozen, view still renders
  // ... all game logic
}
```

Cap the delta to avoid a huge step after a stall or backgrounding, which would otherwise tunnel
objects through each other:

```dart
final step = dt.clamp(0.0, 1.0 / 20.0);
```

## Loading gates

`SceneView` can hold the reveal until resources are ready, so the first frame isn't half-populated:

```dart
SceneView(
  scene,
  camera: camera,
  loadingBuilder: (context, progress) => Center(
    child: CircularProgressIndicator(value: progress),
  ),
  revealMinDuration: const Duration(milliseconds: 300),
  warmUp: true,      // prepare pipelines so early frames don't stutter
  onTick: _tick,
)
```

`onTick` doesn't run while the gate shows, and the first delta after reveal is a single frame rather
than the whole load — so game logic won't jump forward on start.

Scope level assets with a `ResourceGroup` so tearing down a level releases them, including when the
teardown happens mid-load.
