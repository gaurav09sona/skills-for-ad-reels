# Animation Guide for AR Companions

Complete reference for character animation in RealityKit.

## Table of Contents
1. [Loading and Playing Animations](#loading-and-playing-animations)
2. [Procedural Animation with RealityActions](#procedural-animation)
3. [Animation Blending and Transitions](#animation-blending)
4. [Skeletal Animation](#skeletal-animation)
5. [Morph Targets (Blend Shapes)](#morph-targets)
6. [Physics-Based Animation](#physics-based-animation)

---

## Loading and Playing Animations

### Basic Animation Playback

```swift
// Load entity with embedded animations
let character = try await Entity.load(named: "Character")

// List all available animations
for animation in character.availableAnimations {
    print("Animation: \(animation.name ?? "unnamed")")
}

// Play first animation
if let animation = character.availableAnimations.first {
    character.playAnimation(animation)
}

// Play with options
let controller = character.playAnimation(
    animation,
    transitionDuration: 0.3,  // Blend time
    separateAnimatedValue: false,
    startsPaused: false
)
```

### Animation Playback Control

```swift
class AnimationController {
    var entity: Entity
    var currentController: AnimationPlaybackController?

    // Play animation by name
    func play(_ name: String, loop: Bool = false) {
        // Stop current animation
        currentController?.stop()

        // Find animation
        guard let animation = entity.availableAnimations.first(where: {
            $0.name?.lowercased().contains(name.lowercased()) == true
        }) else {
            print("Animation '\(name)' not found")
            return
        }

        // Configure and play
        let resource = loop ? animation.repeat() : animation
        currentController = entity.playAnimation(resource)
    }

    // Pause/Resume
    func pause() {
        currentController?.pause()
    }

    func resume() {
        currentController?.resume()
    }

    // Speed control
    func setSpeed(_ speed: Float) {
        currentController?.speed = speed
    }

    // Seek to specific time
    func seek(to time: TimeInterval) {
        currentController?.time = time
    }

    // Check completion
    var isComplete: Bool {
        currentController?.isComplete ?? true
    }
}
```

### Animation Events and Callbacks

```swift
func playWithCallback(_ animation: AnimationResource, on entity: Entity) async {
    let controller = entity.playAnimation(animation)

    // Wait for completion
    while !controller.isComplete {
        try? await Task.sleep(nanoseconds: 16_000_000)  // ~60fps check
    }

    print("Animation completed!")
}

// Or use a subscription
class AnimationObserver {
    var cancellables = Set<AnyCancellable>()

    func observeAnimation(_ entity: Entity) {
        entity.scene?.publisher(for: AnimationEvents.PlaybackCompleted.self, on: entity)
            .sink { event in
                print("Animation completed: \(event.playbackController)")
            }
            .store(in: &cancellables)
    }
}
```

---

## Procedural Animation with RealityActions

Using the RealityActions library for code-driven animation.

### Setup

```swift
import RealityActions

// Register at app startup
ActionManagerSystem.registerSystem()
```

### Basic Actions

```swift
// Move
entity.start(MoveBy(duration: 1.0, delta: SIMD3(0, 0.5, 0)))
entity.start(MoveTo(duration: 1.0, position: SIMD3(1, 0, 1)))

// Rotate
entity.start(RotateBy(duration: 1.0, deltaAngles: SIMD3(0, .pi, 0)))
entity.start(RotateTo(duration: 1.0, orientation: targetQuaternion))

// Scale
entity.start(ScaleBy(duration: 0.5, scale: 1.5))
entity.start(ScaleTo(duration: 0.5, scale: SIMD3(2, 2, 2)))

// Fade (requires material with opacity)
entity.start(FadeTo(duration: 0.5, opacity: 0.5))
entity.start(FadeIn(duration: 0.3))
entity.start(FadeOut(duration: 0.3))
```

### Combining Actions

```swift
// Sequence - run one after another
entity.start(Sequence(
    MoveTo(duration: 0.5, position: point1),
    RotateBy(duration: 0.3, deltaAngles: SIMD3(0, .pi, 0)),
    MoveTo(duration: 0.5, position: point2)
))

// Spawn - run simultaneously
entity.start(Spawn(
    MoveBy(duration: 1.0, delta: SIMD3(0, 1, 0)),
    RotateBy(duration: 1.0, deltaAngles: SIMD3(0, .pi * 2, 0)),
    ScaleBy(duration: 1.0, scale: 1.5)
))

// Repeat
entity.start(Repeat(
    RotateBy(duration: 1.0, deltaAngles: SIMD3(0, .pi, 0)),
    times: 3
))

// Repeat forever
entity.start(RepeatForever(
    Sequence(
        ScaleTo(duration: 0.5, scale: SIMD3(1.1, 1.1, 1.1)),
        ScaleTo(duration: 0.5, scale: SIMD3(1.0, 1.0, 1.0))
    )
))
```

### Easing Functions

```swift
// Apply easing to any action
entity.start(EaseIn(MoveBy(duration: 1.0, delta: SIMD3(0, 1, 0))))
entity.start(EaseOut(MoveBy(duration: 1.0, delta: SIMD3(0, 1, 0))))
entity.start(EaseInOut(MoveBy(duration: 1.0, delta: SIMD3(0, 1, 0))))

// Bounce effects
entity.start(EaseBounceOut(MoveBy(duration: 1.0, delta: SIMD3(0, 1, 0))))

// Elastic effects
entity.start(EaseElasticOut(ScaleTo(duration: 1.0, scale: SIMD3(2, 2, 2))))

// Back effects (overshoot)
entity.start(EaseBackOut(MoveTo(duration: 0.5, position: target)))
```

### Delays and Callbacks

```swift
// Delay
entity.start(Sequence(
    DelayTime(duration: 2.0),
    MoveBy(duration: 0.5, delta: SIMD3(0, 1, 0))
))

// Callback
entity.start(Sequence(
    MoveTo(duration: 1.0, position: target),
    CallFunc { [weak self] in
        self?.onArrived()
    }
))
```

### Async/Await Support

```swift
// Wait for action to complete
await entity.run(MoveTo(duration: 1.0, position: target))
print("Movement complete!")

// Chain actions
await entity.run(MoveBy(duration: 0.5, delta: SIMD3(0, 1, 0)))
await entity.run(RotateBy(duration: 0.3, deltaAngles: SIMD3(0, .pi, 0)))
await entity.run(MoveBy(duration: 0.5, delta: SIMD3(0, -1, 0)))
```

---

## Animation Blending and Transitions

### Cross-Fade Between Animations

```swift
class AnimationBlender {
    var entity: Entity
    var currentController: AnimationPlaybackController?

    func crossFadeTo(_ animationName: String, duration: TimeInterval = 0.3) {
        guard let animation = findAnimation(named: animationName) else { return }

        // New animation with blend
        currentController = entity.playAnimation(
            animation,
            transitionDuration: duration,
            startsPaused: false
        )
    }

    private func findAnimation(named name: String) -> AnimationResource? {
        entity.availableAnimations.first {
            $0.name?.contains(name) == true
        }
    }
}
```

### Animation Layers (Additive Animation)

```swift
// Play base animation
let idleController = entity.playAnimation(idleAnimation.repeat())

// Add upper body animation on top
let waveController = entity.playAnimation(
    waveAnimation,
    separateAnimatedValue: true  // Adds to existing animation
)
```

---

## Skeletal Animation

### Accessing Bone Transforms

```swift
// Find specific joint
func findJoint(named name: String, in entity: Entity) -> Entity? {
    if entity.name == name {
        return entity
    }
    for child in entity.children {
        if let found = findJoint(named: name, in: child) {
            return found
        }
    }
    return nil
}

// Example: Make head look at target
func lookAt(target: SIMD3<Float>, companion: Entity) {
    guard let headJoint = findJoint(named: "head", in: companion) else { return }

    let headWorldPos = headJoint.position(relativeTo: nil)
    let direction = normalize(target - headWorldPos)
    let rotation = simd_quatf(from: SIMD3(0, 0, 1), to: direction)

    headJoint.orientation = rotation
}
```

### IK (Inverse Kinematics) - Basic Implementation

```swift
class SimpleIK {
    // Two-bone IK for arm reaching
    func solveArmIK(
        shoulder: Entity,
        elbow: Entity,
        hand: Entity,
        target: SIMD3<Float>,
        upperArmLength: Float,
        lowerArmLength: Float
    ) {
        let shoulderPos = shoulder.position(relativeTo: nil)
        let targetDir = target - shoulderPos
        let targetDist = min(length(targetDir), upperArmLength + lowerArmLength - 0.01)

        // Calculate elbow angle using law of cosines
        let elbowAngle = acos(
            (upperArmLength * upperArmLength + lowerArmLength * lowerArmLength - targetDist * targetDist)
            / (2 * upperArmLength * lowerArmLength)
        )

        // Apply rotations (simplified)
        // Full implementation requires proper axis handling
    }
}
```

---

## Morph Targets (Blend Shapes)

Using RealityMorpher for facial expressions and deformations.

> Note: Not compatible with visionOS (requires CustomMaterial)

### Setup

```swift
import RealityMorpher

// Prepare model with morph targets exported from 3D software
// Common blend shapes: smile, frown, blink, mouthOpen, etc.
```

### Applying Blend Shapes

```swift
class FacialAnimator {
    var faceEntity: Entity

    // Set individual blend shape weight
    func setExpression(shape: String, weight: Float) {
        faceEntity.setMorphWeight(named: shape, weight: weight)
    }

    // Preset expressions
    func smile() {
        setExpression(shape: "smile", weight: 1.0)
        setExpression(shape: "eyeSmile", weight: 0.5)
        setExpression(shape: "cheekPuff", weight: 0.3)
    }

    func sad() {
        setExpression(shape: "frown", weight: 0.8)
        setExpression(shape: "browDown", weight: 0.5)
        setExpression(shape: "eyeDroop", weight: 0.3)
    }

    func surprised() {
        setExpression(shape: "eyeWide", weight: 1.0)
        setExpression(shape: "mouthOpen", weight: 0.7)
        setExpression(shape: "browUp", weight: 0.8)
    }

    func blink() async {
        setExpression(shape: "eyeClosed", weight: 1.0)
        try? await Task.sleep(nanoseconds: 100_000_000)  // 0.1 seconds
        setExpression(shape: "eyeClosed", weight: 0.0)
    }

    func resetFace() {
        // Reset all blend shapes to 0
        for shapeName in ["smile", "frown", "eyeWide", "mouthOpen", "browUp", "browDown", "eyeClosed"] {
            setExpression(shape: shapeName, weight: 0.0)
        }
    }
}
```

### Animated Blend Shapes

```swift
func animateExpression(from: String, to: String, duration: TimeInterval) async {
    let steps = 30
    let stepDuration = duration / Double(steps)

    for i in 0...steps {
        let t = Float(i) / Float(steps)

        // Fade out 'from'
        setExpression(shape: from, weight: 1.0 - t)

        // Fade in 'to'
        setExpression(shape: to, weight: t)

        try? await Task.sleep(nanoseconds: UInt64(stepDuration * 1_000_000_000))
    }
}
```

---

## Physics-Based Animation

### Secondary Motion (Jiggle Physics)

```swift
class SecondaryMotion {
    var restPosition: SIMD3<Float>
    var currentPosition: SIMD3<Float>
    var velocity: SIMD3<Float> = .zero

    var stiffness: Float = 50.0   // Spring strength
    var damping: Float = 5.0      // Oscillation decay
    var mass: Float = 1.0

    func update(deltaTime: Float, parentVelocity: SIMD3<Float>) -> SIMD3<Float> {
        // Spring force toward rest position
        let displacement = currentPosition - restPosition
        let springForce = -stiffness * displacement

        // Damping force
        let dampingForce = -damping * velocity

        // Inertia from parent movement
        let inertiaForce = -parentVelocity * mass

        // Total acceleration
        let acceleration = (springForce + dampingForce + inertiaForce) / mass

        // Integrate
        velocity += acceleration * deltaTime
        currentPosition += velocity * deltaTime

        return currentPosition
    }
}

// Apply to companion's ears, tail, etc.
class JigglyCompanion {
    var companion: Entity
    var earL: Entity?
    var earR: Entity?
    var earMotion = SecondaryMotion()

    var lastPosition: SIMD3<Float> = .zero

    func update(deltaTime: Float) {
        let currentPos = companion.position(relativeTo: nil)
        let velocity = (currentPos - lastPosition) / deltaTime
        lastPosition = currentPos

        // Update secondary motion
        let earOffset = earMotion.update(deltaTime: deltaTime, parentVelocity: velocity)

        // Apply to ear entities
        earL?.position = earOffset
        earR?.position = SIMD3(-earOffset.x, earOffset.y, earOffset.z)
    }
}
```

### Ragdoll-Like Effects

```swift
// Make companion go limp
func enableRagdoll(_ entity: Entity) {
    // Add physics body
    var physics = PhysicsBodyComponent(
        massProperties: .default,
        mode: .dynamic
    )
    entity.components.set(physics)

    // Generate collision shape
    entity.generateCollisionShapes(recursive: true)
}

// Return to animated state
func disableRagdoll(_ entity: Entity) {
    entity.components.remove(PhysicsBodyComponent.self)
}
```

---

## Common Animation Patterns for Companions

### Idle Variations

```swift
class IdleAnimator {
    var companion: Entity
    var animations: [AnimationResource] = []
    var currentIndex = 0

    func setupIdleVariations() {
        // Collect all idle animations
        animations = companion.availableAnimations.filter {
            $0.name?.lowercased().contains("idle") == true
        }
    }

    func playRandomIdle() {
        guard !animations.isEmpty else { return }

        currentIndex = Int.random(in: 0..<animations.count)
        companion.playAnimation(animations[currentIndex])
    }
}
```

### Breathing Animation

```swift
func addBreathingAnimation(_ entity: Entity) {
    entity.start(RepeatForever(
        Sequence(
            EaseInOut(ScaleTo(duration: 2.0, scale: SIMD3(1.02, 1.05, 1.02))),
            EaseInOut(ScaleTo(duration: 2.0, scale: SIMD3(1.0, 1.0, 1.0)))
        )
    ))
}
```

### Tail Wagging

```swift
func addTailWag(_ tailEntity: Entity) {
    tailEntity.start(RepeatForever(
        Sequence(
            EaseInOut(RotateBy(duration: 0.3, deltaAngles: SIMD3(0, 0.3, 0))),
            EaseInOut(RotateBy(duration: 0.3, deltaAngles: SIMD3(0, -0.6, 0))),
            EaseInOut(RotateBy(duration: 0.3, deltaAngles: SIMD3(0, 0.3, 0)))
        )
    ))
}
```

### Eye Tracking

```swift
class EyeTracker {
    var leftEye: Entity?
    var rightEye: Entity?
    var maxRotation: Float = 0.3  // radians

    func lookAt(target: SIMD3<Float>, companionPosition: SIMD3<Float>) {
        guard let leftEye = leftEye, let rightEye = rightEye else { return }

        let direction = normalize(target - companionPosition)

        // Calculate rotation (simplified - assumes forward is Z)
        let yaw = atan2(direction.x, direction.z)
        let pitch = asin(direction.y)

        // Clamp rotation
        let clampedYaw = max(-maxRotation, min(maxRotation, yaw))
        let clampedPitch = max(-maxRotation, min(maxRotation, pitch))

        let rotation = simd_quatf(
            angle: clampedYaw,
            axis: SIMD3(0, 1, 0)
        ) * simd_quatf(
            angle: clampedPitch,
            axis: SIMD3(1, 0, 0)
        )

        leftEye.orientation = rotation
        rightEye.orientation = rotation
    }
}
```

### Random Blinking

```swift
class BlinkController {
    var facialAnimator: FacialAnimator
    var blinkInterval: ClosedRange<Double> = 2.0...6.0
    var isBlinking = false

    func startBlinking() {
        Task {
            while true {
                let delay = Double.random(in: blinkInterval)
                try? await Task.sleep(nanoseconds: UInt64(delay * 1_000_000_000))

                if !isBlinking {
                    await blink()
                }
            }
        }
    }

    private func blink() async {
        isBlinking = true
        await facialAnimator.blink()
        isBlinking = false
    }
}
```
