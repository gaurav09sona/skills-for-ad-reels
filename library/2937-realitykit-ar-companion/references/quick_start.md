# Quick Start: AR Companion MVP

This guide gets you from zero to a working AR companion in under 30 minutes.

## Prerequisites

- Xcode 15+ with iOS 17 SDK
- Physical iOS device with A12+ chip (iPhone XS or later)
- Basic Swift/SwiftUI knowledge

## Step 1: Create New Project

1. Open Xcode > File > New > Project
2. Select "Augmented Reality App"
3. Choose SwiftUI for Interface
4. Choose RealityKit for Content Technology
5. Name your project (e.g., "ARCompanion")

## Step 2: Configure Info.plist

Add camera permission:
```xml
<key>NSCameraUsageDescription</key>
<string>This app uses the camera for AR experiences</string>
```

## Step 3: Add Companion Model

### Option A: Use a Placeholder Box
```swift
// In ContentView.swift
let box = ModelEntity(
    mesh: .generateBox(size: 0.2),
    materials: [SimpleMaterial(color: .systemBlue, isMetallic: false)]
)
```

### Option B: Download a USDZ Character
- Visit [Apple AR Quick Look Gallery](https://developer.apple.com/augmented-reality/quick-look/)
- Download a character model
- Drag the .usdz file into your Xcode project

## Step 4: Basic AR View Setup

Replace your ContentView with:

```swift
import SwiftUI
import RealityKit
import ARKit

struct ContentView: View {
    var body: some View {
        ARViewContainer()
            .edgesIgnoringSafeArea(.all)
    }
}

struct ARViewContainer: UIViewRepresentable {
    func makeUIView(context: Context) -> ARView {
        let arView = ARView(frame: .zero)

        // Configure AR session
        let config = ARWorldTrackingConfiguration()
        config.planeDetection = [.horizontal]
        config.environmentTexturing = .automatic
        arView.session.run(config)

        // Create anchor on horizontal surface
        let anchor = AnchorEntity(plane: .horizontal)
        arView.scene.addAnchor(anchor)

        // Add companion
        Task {
            await addCompanion(to: anchor)
        }

        return arView
    }

    func updateUIView(_ uiView: ARView, context: Context) {}

    @MainActor
    func addCompanion(to anchor: AnchorEntity) async {
        // Option A: Box placeholder
        let companion = ModelEntity(
            mesh: .generateBox(size: 0.2),
            materials: [SimpleMaterial(color: .systemPurple, isMetallic: false)]
        )

        // Option B: Load USDZ model (uncomment if using)
        // let companion = try! await Entity.load(named: "YourModel")

        // Position slightly above ground
        companion.position = SIMD3(0, 0.1, 0)

        anchor.addChild(companion)
    }
}
```

## Step 5: Run on Device

1. Connect your iOS device
2. Select your device in Xcode's scheme selector
3. Build and run (Cmd+R)
4. Point camera at a flat surface
5. Wait for plane detection (may take a few seconds)
6. Your companion should appear!

## Step 6: Add Simple Animation

Make the companion bounce:

```swift
// Add after adding companion to anchor
let bounceAnimation = OrbitAnimation(
    duration: 1.0,
    axis: SIMD3(0, 1, 0),
    startTransform: companion.transform,
    spinClockwise: true,
    orientToPath: false,
    rotationCount: 0,
    bindTarget: .transform
)

if let animation = try? AnimationResource.generate(with: bounceAnimation) {
    companion.playAnimation(animation.repeat())
}
```

Or use a simple up-down motion:

```swift
// Animate up
companion.move(
    to: Transform(translation: SIMD3(0, 0.3, 0)),
    relativeTo: companion.parent,
    duration: 0.5
)

// After 0.5 seconds, animate back down
DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) {
    companion.move(
        to: Transform(translation: SIMD3(0, 0.1, 0)),
        relativeTo: companion.parent,
        duration: 0.5
    )
}
```

## Step 7: Add Tap Interaction

Add touch response:

```swift
struct ARViewContainer: UIViewRepresentable {
    func makeUIView(context: Context) -> ARView {
        let arView = ARView(frame: .zero)

        // ... previous setup code ...

        // Add tap gesture
        let tapGesture = UITapGestureRecognizer(
            target: context.coordinator,
            action: #selector(Coordinator.handleTap)
        )
        arView.addGestureRecognizer(tapGesture)

        return arView
    }

    func makeCoordinator() -> Coordinator {
        Coordinator()
    }

    class Coordinator {
        @objc func handleTap(_ gesture: UITapGestureRecognizer) {
            guard let arView = gesture.view as? ARView else { return }
            let location = gesture.location(in: arView)

            if let entity = arView.entity(at: location) {
                // Companion was tapped - make it jump!
                let currentPosition = entity.position

                entity.move(
                    to: Transform(translation: currentPosition + SIMD3(0, 0.2, 0)),
                    relativeTo: entity.parent,
                    duration: 0.2
                )

                DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) {
                    entity.move(
                        to: Transform(translation: currentPosition),
                        relativeTo: entity.parent,
                        duration: 0.2
                    )
                }
            }
        }
    }
}
```

## Next Steps

You now have a basic AR companion that:
- Appears on horizontal surfaces
- Has a simple animation
- Responds to taps

To enhance further, see:
- `SKILL.md` - Full companion development patterns
- `ai_patterns.md` - AI behavior implementation
- `animation_guide.md` - Advanced animation techniques
- `tracking_reference.md` - Body and hand tracking

## Common Issues

**Companion doesn't appear:**
- Ensure good lighting
- Point at a textured surface (not blank walls)
- Wait 5-10 seconds for plane detection

**Build errors:**
- Clean build folder (Cmd+Shift+K)
- Ensure deployment target is iOS 15+

**Crashes on launch:**
- Add camera permission to Info.plist
- Test on physical device, not simulator
