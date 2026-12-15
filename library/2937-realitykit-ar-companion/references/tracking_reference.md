# Body and Hand Tracking Reference

Complete guide to implementing body and hand tracking for AR companion interaction.

## Table of Contents
1. [Body Tracking Overview](#body-tracking-overview)
2. [Hand Tracking for iOS](#hand-tracking-ios)
3. [Hand Tracking for visionOS](#hand-tracking-visionos)
4. [Face Tracking](#face-tracking)
5. [Gesture Recognition](#gesture-recognition)
6. [Companion Interaction Patterns](#companion-interaction)

---

## Body Tracking Overview

Body tracking enables companions to respond to user movement and posture.

### Requirements
- Device with A12 chip or newer
- iOS 14+ / visionOS 1.0+
- User must be visible in camera frame

### Basic Setup with BodyTracking Package

```swift
import RKLoader

class BodyTrackingManager {
    var arView: ARView
    var bodyAnchor: AnchorEntity?
    var trackedEntity: BodyTrackedEntity?

    init(arView: ARView) {
        self.arView = arView
    }

    func startTracking() async throws {
        // Load body-tracked character
        let character = try await RKLoader.loadBodyTrackedEntityAsync(
            named: "TrackedCharacter"
        )
        trackedEntity = character

        // Create anchor that follows detected body
        bodyAnchor = AnchorEntity(.body)
        arView.scene.addAnchor(bodyAnchor!)
        bodyAnchor?.addChild(character)
    }

    func stopTracking() {
        trackedEntity?.removeFromParent()
        bodyAnchor?.removeFromParent()
        trackedEntity = nil
        bodyAnchor = nil
    }
}
```

### Accessing Joint Positions

```swift
extension BodyTrackingManager {
    func getJointPosition(joint: ARSkeleton.JointName) -> SIMD3<Float>? {
        guard let bodyAnchor = arView.session.currentFrame?.anchors
            .compactMap({ $0 as? ARBodyAnchor }).first else {
            return nil
        }

        let skeleton = bodyAnchor.skeleton
        guard let jointIndex = skeleton.definition.index(for: joint) else {
            return nil
        }

        let transform = skeleton.jointModelTransforms[jointIndex]
        return SIMD3(transform.columns.3.x, transform.columns.3.y, transform.columns.3.z)
    }

    // Common joint names
    // .head, .leftHand, .rightHand, .leftFoot, .rightFoot
    // .spine7 (chest), .hips, .leftShoulder, .rightShoulder
}
```

### Body Tracking for Companion Awareness

```swift
class BodyAwareCompanion {
    var companion: Entity
    var lastKnownUserPosition: SIMD3<Float>?
    var lastKnownUserFacing: SIMD3<Float>?

    func updateFromBodyTracking(_ bodyAnchor: ARBodyAnchor) {
        let skeleton = bodyAnchor.skeleton

        // Get user's position (from hips)
        if let hipsIndex = skeleton.definition.index(for: .hips_joint) {
            let hipsTransform = skeleton.jointModelTransforms[hipsIndex]
            lastKnownUserPosition = SIMD3(
                hipsTransform.columns.3.x,
                hipsTransform.columns.3.y,
                hipsTransform.columns.3.z
            )
        }

        // Get user's facing direction (from spine)
        if let spineIndex = skeleton.definition.index(for: .spine_7_joint) {
            let spineTransform = skeleton.jointModelTransforms[spineIndex]
            lastKnownUserFacing = SIMD3(
                spineTransform.columns.2.x,
                spineTransform.columns.2.y,
                spineTransform.columns.2.z
            )
        }

        updateCompanionBehavior()
    }

    private func updateCompanionBehavior() {
        guard let userPos = lastKnownUserPosition else { return }

        // Companion looks at user
        let lookDir = normalize(userPos - companion.position)
        companion.look(at: userPos, from: companion.position, relativeTo: nil)

        // Maintain comfortable distance
        let distance = length(userPos - companion.position)
        if distance > 3.0 {
            moveCompanionCloser(to: userPos)
        } else if distance < 0.5 {
            moveCompanionAway(from: userPos)
        }
    }
}
```

---

## Hand Tracking for iOS

Using Vision framework for hand detection on iOS.

### Basic Hand Detection

```swift
import Vision

class HandTracker {
    private var handPoseRequest = VNDetectHumanHandPoseRequest()

    func processFrame(_ pixelBuffer: CVPixelBuffer) -> [HandLandmark]? {
        let handler = VNImageRequestHandler(cvPixelBuffer: pixelBuffer)

        do {
            try handler.perform([handPoseRequest])
        } catch {
            return nil
        }

        guard let observation = handPoseRequest.results?.first else {
            return nil
        }

        return extractLandmarks(from: observation)
    }

    private func extractLandmarks(from observation: VNHumanHandPoseObservation) -> [HandLandmark] {
        var landmarks: [HandLandmark] = []

        // Get all finger tips
        let fingerTips: [VNHumanHandPoseObservation.JointName] = [
            .thumbTip, .indexTip, .middleTip, .ringTip, .littleTip
        ]

        for jointName in fingerTips {
            if let point = try? observation.recognizedPoint(jointName),
               point.confidence > 0.5 {
                landmarks.append(HandLandmark(
                    name: jointName.rawValue.rawValue,
                    position: CGPoint(x: point.location.x, y: point.location.y),
                    confidence: Float(point.confidence)
                ))
            }
        }

        return landmarks
    }
}

struct HandLandmark {
    var name: String
    var position: CGPoint
    var confidence: Float
}
```

### Pinch Gesture Detection

```swift
extension HandTracker {
    func detectPinch(from observation: VNHumanHandPoseObservation) -> (isPinching: Bool, position: CGPoint?) {
        guard let thumbTip = try? observation.recognizedPoint(.thumbTip),
              let indexTip = try? observation.recognizedPoint(.indexTip),
              thumbTip.confidence > 0.5 && indexTip.confidence > 0.5 else {
            return (false, nil)
        }

        let distance = hypot(
            thumbTip.location.x - indexTip.location.x,
            thumbTip.location.y - indexTip.location.y
        )

        let isPinching = distance < 0.05  // Threshold
        let midpoint = CGPoint(
            x: (thumbTip.location.x + indexTip.location.x) / 2,
            y: (thumbTip.location.y + indexTip.location.y) / 2
        )

        return (isPinching, isPinching ? midpoint : nil)
    }
}
```

### Integration with ARView

```swift
class ARHandInteraction: NSObject, ARSessionDelegate {
    var arView: ARView
    var handTracker = HandTracker()
    var onPinchDetected: ((SIMD3<Float>) -> Void)?

    func session(_ session: ARSession, didUpdate frame: ARFrame) {
        let pixelBuffer = frame.capturedImage

        guard let landmarks = handTracker.processFrame(pixelBuffer) else { return }

        // Check for pinch
        if let observation = try? VNDetectHumanHandPoseRequest().results?.first {
            let (isPinching, position) = handTracker.detectPinch(from: observation)

            if isPinching, let screenPos = position {
                // Convert 2D screen position to 3D world position
                if let worldPos = raycastFromHand(screenPos) {
                    onPinchDetected?(worldPos)
                }
            }
        }
    }

    private func raycastFromHand(_ screenPoint: CGPoint) -> SIMD3<Float>? {
        let viewPoint = CGPoint(
            x: screenPoint.x * arView.bounds.width,
            y: (1 - screenPoint.y) * arView.bounds.height
        )

        let results = arView.raycast(
            from: viewPoint,
            allowing: .estimatedPlane,
            alignment: .any
        )

        return results.first?.worldTransform.translation
    }
}
```

---

## Hand Tracking for visionOS

Using HandVector for gesture recognition on Vision Pro.

### Setup

```swift
import HandVector

class VisionOSHandTracking: ObservableObject {
    @Published var leftHandGesture: DetectedGesture = .none
    @Published var rightHandGesture: DetectedGesture = .none
    @Published var leftHandPosition: SIMD3<Float>?
    @Published var rightHandPosition: SIMD3<Float>?

    private var handTracking = HandTracking()

    enum DetectedGesture {
        case none
        case thumbsUp
        case thumbsDown
        case pointAt
        case wave
        case pinch
        case fist
        case openPalm
    }
}
```

### Processing Hand Updates

```swift
extension VisionOSHandTracking {
    func processHandAnchor(_ anchor: HandAnchor, chirality: HandAnchor.Chirality) {
        let handInfo = handTracking.generateHandInfo(from: anchor)

        // Get hand position (wrist)
        let position = anchor.originFromAnchorTransform.translation

        // Detect gestures
        let gesture = detectGesture(handInfo: handInfo)

        // Update published values
        DispatchQueue.main.async {
            switch chirality {
            case .left:
                self.leftHandGesture = gesture
                self.leftHandPosition = position
            case .right:
                self.rightHandGesture = gesture
                self.rightHandPosition = position
            }
        }
    }

    private func detectGesture(handInfo: HandInfo?) -> DetectedGesture {
        guard let info = handInfo else { return .none }

        // Check cosine similarity against built-in gestures
        if let thumbsUpSimilarity = info.similarity(of: .fiveFingers, to: .thumbsUp),
           thumbsUpSimilarity > 0.85 {
            return .thumbsUp
        }

        if let thumbsDownSimilarity = info.similarity(of: .fiveFingers, to: .thumbsDown),
           thumbsDownSimilarity > 0.85 {
            return .thumbsDown
        }

        // Check finger shape for pinch
        if let fingerShape = info.fingerShape {
            if fingerShape.pinchDistance < 0.02 {
                return .pinch
            }

            // Check for fist (all fingers curled)
            if fingerShape.overallCurl > 0.8 {
                return .fist
            }

            // Check for open palm (all fingers extended)
            if fingerShape.overallCurl < 0.2 && fingerShape.spread > 0.5 {
                return .openPalm
            }
        }

        // Check for pointing (index extended, others curled)
        if let fingerShape = info.fingerShape {
            let indexExtended = fingerShape.indexCurl < 0.3
            let othersCurled = fingerShape.middleCurl > 0.6 &&
                              fingerShape.ringCurl > 0.6 &&
                              fingerShape.littleCurl > 0.6

            if indexExtended && othersCurled {
                return .pointAt
            }
        }

        return .none
    }
}
```

### Using Hand Tracking in RealityView

```swift
import SwiftUI
import RealityKit

struct HandTrackingCompanionView: View {
    @StateObject var handTracking = VisionOSHandTracking()

    var body: some View {
        RealityView { content in
            // Add companion entity
            let companion = try! await Entity.load(named: "Companion")
            content.add(companion)
        } update: { content in
            // Update companion based on hand gestures
            handleGestureUpdate(content: content)
        }
        .task {
            await startHandTracking()
        }
    }

    private func startHandTracking() async {
        let session = ARKitSession()
        let handTracking = HandTrackingProvider()

        do {
            try await session.run([handTracking])

            for await update in handTracking.anchorUpdates {
                switch update.event {
                case .added, .updated:
                    self.handTracking.processHandAnchor(
                        update.anchor,
                        chirality: update.anchor.chirality
                    )
                case .removed:
                    break
                }
            }
        } catch {
            print("Hand tracking error: \(error)")
        }
    }

    private func handleGestureUpdate(content: RealityViewContent) {
        // React to gestures
        if handTracking.rightHandGesture == .thumbsUp {
            // Make companion happy
        } else if handTracking.rightHandGesture == .wave {
            // Make companion wave back
        }
    }
}
```

---

## Face Tracking

For companions that respond to user expressions.

### Basic Face Tracking Setup

```swift
import ARKit

class FaceTrackingManager: NSObject, ARSessionDelegate {
    var arView: ARView?
    var onExpressionDetected: ((FacialExpression) -> Void)?

    struct FacialExpression {
        var smile: Float      // 0-1
        var eyebrowRaise: Float
        var eyeWink: Float
        var mouthOpen: Float
        var tongueOut: Float
    }

    func startFaceTracking() {
        guard ARFaceTrackingConfiguration.isSupported else {
            print("Face tracking not supported")
            return
        }

        let config = ARFaceTrackingConfiguration()
        config.maximumNumberOfTrackedFaces = 1
        arView?.session.run(config)
        arView?.session.delegate = self
    }

    func session(_ session: ARSession, didUpdate anchors: [ARAnchor]) {
        for anchor in anchors {
            guard let faceAnchor = anchor as? ARFaceAnchor else { continue }
            processBlendShapes(faceAnchor.blendShapes)
        }
    }

    private func processBlendShapes(_ blendShapes: [ARFaceAnchor.BlendShapeLocation: NSNumber]) {
        let expression = FacialExpression(
            smile: (blendShapes[.mouthSmileLeft]?.floatValue ?? 0 +
                   blendShapes[.mouthSmileRight]?.floatValue ?? 0) / 2,
            eyebrowRaise: (blendShapes[.browInnerUp]?.floatValue ?? 0),
            eyeWink: blendShapes[.eyeBlinkRight]?.floatValue ?? 0,
            mouthOpen: blendShapes[.jawOpen]?.floatValue ?? 0,
            tongueOut: blendShapes[.tongueOut]?.floatValue ?? 0
        )

        onExpressionDetected?(expression)
    }
}
```

### Companion Responds to Expressions

```swift
class ExpressionResponsiveCompanion {
    var companion: Entity
    var facialAnimator: FacialAnimator

    func onUserExpression(_ expression: FaceTrackingManager.FacialExpression) {
        // Mirror user's smile
        if expression.smile > 0.5 {
            facialAnimator.smile()
            playSound("happy_chirp")
        }

        // React to surprise
        if expression.eyebrowRaise > 0.7 && expression.mouthOpen > 0.5 {
            facialAnimator.surprised()
            playAnimation("curious_tilt")
        }

        // React to wink
        if expression.eyeWink > 0.8 {
            playAnimation("wink_back")
        }

        // React to tongue
        if expression.tongueOut > 0.5 {
            playAnimation("playful_jump")
        }
    }
}
```

---

## Gesture Recognition

Custom gesture detection patterns.

### Touch-Based Gestures

```swift
class GestureRecognizer {
    var arView: ARView
    var companion: Entity

    func setupGestures() {
        // Tap
        let tap = UITapGestureRecognizer(target: self, action: #selector(handleTap))
        arView.addGestureRecognizer(tap)

        // Double tap
        let doubleTap = UITapGestureRecognizer(target: self, action: #selector(handleDoubleTap))
        doubleTap.numberOfTapsRequired = 2
        arView.addGestureRecognizer(doubleTap)
        tap.require(toFail: doubleTap)

        // Long press
        let longPress = UILongPressGestureRecognizer(target: self, action: #selector(handleLongPress))
        arView.addGestureRecognizer(longPress)

        // Pan (drag)
        let pan = UIPanGestureRecognizer(target: self, action: #selector(handlePan))
        arView.addGestureRecognizer(pan)

        // Pinch (scale)
        let pinch = UIPinchGestureRecognizer(target: self, action: #selector(handlePinch))
        arView.addGestureRecognizer(pinch)

        // Rotation
        let rotation = UIRotationGestureRecognizer(target: self, action: #selector(handleRotation))
        arView.addGestureRecognizer(rotation)
    }

    @objc func handleTap(_ gesture: UITapGestureRecognizer) {
        let location = gesture.location(in: arView)

        if isOnCompanion(location) {
            companion.onTapped()
        } else {
            // Tap elsewhere - maybe tell companion to go there
            if let worldPosition = raycastPosition(from: location) {
                companion.goTo(worldPosition)
            }
        }
    }

    @objc func handleDoubleTap(_ gesture: UITapGestureRecognizer) {
        let location = gesture.location(in: arView)
        if isOnCompanion(location) {
            companion.onDoubleTapped()  // Play special action
        }
    }

    @objc func handleLongPress(_ gesture: UILongPressGestureRecognizer) {
        let location = gesture.location(in: arView)
        if isOnCompanion(location) {
            switch gesture.state {
            case .began:
                companion.onPetStart()
            case .ended, .cancelled:
                companion.onPetEnd()
            default:
                break
            }
        }
    }

    @objc func handlePan(_ gesture: UIPanGestureRecognizer) {
        // Drag companion
        let location = gesture.location(in: arView)

        switch gesture.state {
        case .began:
            if isOnCompanion(location) {
                companion.onDragStart()
            }
        case .changed:
            if let worldPos = raycastPosition(from: location) {
                companion.position = worldPos
            }
        case .ended:
            companion.onDragEnd()
        default:
            break
        }
    }

    @objc func handlePinch(_ gesture: UIPinchGestureRecognizer) {
        // Scale companion
        let scale = Float(gesture.scale)
        companion.scale *= SIMD3(repeating: scale)
        gesture.scale = 1.0
    }

    @objc func handleRotation(_ gesture: UIRotationGestureRecognizer) {
        // Rotate companion
        let rotation = Float(gesture.rotation)
        companion.orientation *= simd_quatf(angle: rotation, axis: SIMD3(0, 1, 0))
        gesture.rotation = 0
    }

    private func isOnCompanion(_ point: CGPoint) -> Bool {
        if let hitEntity = arView.entity(at: point) {
            return hitEntity == companion || hitEntity.isDescendant(of: companion)
        }
        return false
    }

    private func raycastPosition(from point: CGPoint) -> SIMD3<Float>? {
        arView.raycast(from: point, allowing: .estimatedPlane, alignment: .horizontal)
            .first?.worldTransform.translation
    }
}
```

### Swipe Gesture Recognition

```swift
class SwipeGestureHandler {
    var onSwipe: ((SwipeDirection) -> Void)?

    enum SwipeDirection {
        case up, down, left, right
    }

    func setup(on view: UIView) {
        for direction in [UISwipeGestureRecognizer.Direction.up, .down, .left, .right] {
            let swipe = UISwipeGestureRecognizer(target: self, action: #selector(handleSwipe))
            swipe.direction = direction
            view.addGestureRecognizer(swipe)
        }
    }

    @objc func handleSwipe(_ gesture: UISwipeGestureRecognizer) {
        let direction: SwipeDirection
        switch gesture.direction {
        case .up: direction = .up
        case .down: direction = .down
        case .left: direction = .left
        case .right: direction = .right
        default: return
        }
        onSwipe?(direction)
    }
}
```

---

## Companion Interaction Patterns

### Petting System

```swift
class PettingSystem {
    var companion: Entity
    var petDuration: TimeInterval = 0
    var happinessBuildup: Float = 0

    func onPetStart() {
        playAnimation("enjoy_pet")
    }

    func onPetContinue(deltaTime: TimeInterval) {
        petDuration += deltaTime
        happinessBuildup = min(1.0, Float(petDuration) / 5.0)

        // Increase enjoyment sounds as petting continues
        if petDuration > 2.0 && Int(petDuration * 2) % 2 == 0 {
            playSound("happy_purr")
        }
    }

    func onPetEnd() {
        if petDuration > 3.0 {
            playAnimation("happy_dance")
            increaseAffection(by: 0.1)
        }
        petDuration = 0
        happinessBuildup = 0
    }
}
```

### Feeding System

```swift
class FeedingSystem {
    var companion: Entity
    var hungerLevel: Float = 0.5  // 0 = full, 1 = hungry

    func update(deltaTime: Double) {
        hungerLevel = min(1.0, hungerLevel + 0.001 * Float(deltaTime))

        if hungerLevel > 0.8 {
            playRandomHungryBehavior()
        }
    }

    func feed() {
        hungerLevel = 0

        // Play eating animation sequence
        playAnimation("notice_food")
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.0) {
            self.playAnimation("eating")
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 3.0) {
            self.playAnimation("satisfied")
        }
    }
}
```

### Playing Fetch

```swift
class FetchGame {
    var companion: Entity
    var arView: ARView
    var ballEntity: Entity?

    func throwBall(toward direction: SIMD3<Float>) {
        // Create ball
        let ball = ModelEntity(
            mesh: .generateSphere(radius: 0.05),
            materials: [SimpleMaterial(color: .red, isMetallic: false)]
        )
        ball.position = companion.position + SIMD3(0, 0.5, -0.3)

        // Add physics
        ball.physicsBody = PhysicsBodyComponent(
            massProperties: .init(mass: 0.1),
            mode: .dynamic
        )
        ball.collision = CollisionComponent(shapes: [.generateSphere(radius: 0.05)])

        // Add to scene
        arView.scene.addAnchor(AnchorEntity(world: ball.position))

        // Apply throw force
        ball.physicsBody?.applyImpulse(direction * 2, at: .zero, relativeTo: nil)

        ballEntity = ball

        // Companion watches ball
        companion.look(at: ball.position, from: companion.position, relativeTo: nil)

        // After delay, companion fetches
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) {
            self.companionFetch()
        }
    }

    func companionFetch() {
        guard let ball = ballEntity else { return }

        playAnimation("run")

        // Move toward ball
        let moveAction = MoveTo(duration: 2.0, position: ball.position)
        companion.start(moveAction)

        // When arrived, pick up ball
        DispatchQueue.main.asyncAfter(deadline: .now() + 2.0) {
            self.pickUpBall()
        }
    }

    func pickUpBall() {
        ballEntity?.removeFromParent()
        ballEntity = nil

        playAnimation("carry_ball")

        // Return to start position
        // ...
    }
}
```

### Hide and Seek

```swift
class HideAndSeekGame {
    var companion: Entity
    var isHiding = false
    var hideSpots: [SIMD3<Float>] = []

    func startHiding() {
        isHiding = true

        // Find a hide spot
        guard let spot = hideSpots.randomElement() else { return }

        // Companion looks excited
        playAnimation("excited")

        DispatchQueue.main.asyncAfter(deadline: .now() + 1.0) {
            // Run to hide spot
            self.companion.move(to: Transform(translation: spot),
                               relativeTo: nil,
                               duration: 2.0)

            // Shrink to "hide"
            DispatchQueue.main.asyncAfter(deadline: .now() + 2.0) {
                self.companion.scale = SIMD3(repeating: 0.3)
            }
        }
    }

    func onUserLooksAtCompanion() {
        if isHiding {
            // Found!
            isHiding = false
            companion.scale = SIMD3(repeating: 1.0)
            playAnimation("surprised")
            playSound("giggle")
        }
    }
}
```
