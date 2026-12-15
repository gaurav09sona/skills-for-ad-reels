# Awesome RealityKit - Enhanced for AR Companion Development

<div align="center">
    <img src="Awesome_RealityKit_header.png" alt="header">
</div>

A comprehensive guide to Apple RealityKit framework, enhanced with patterns and code examples specifically for building AR companion experiences on iOS and visionOS.

## What's New in Enhanced Version

This skill has been enhanced from the original Awesome-RealityKit repository with:

- **Extensive Code Examples** - Production-ready Swift code for companion development
- **AR Companion Focus** - Patterns tailored for interactive virtual characters
- **AI Integration** - State machines, behavior trees, and LLM integration patterns
- **Animation Guide** - Procedural and skeletal animation techniques
- **Tracking Reference** - Body, hand, and face tracking implementations
- **Quick Start Guide** - Get a companion running in under 30 minutes

## Quick Navigation

| Resource | Description |
|----------|-------------|
| [SKILL.md](../SKILL.md) | Main skill file with comprehensive companion development guide |
| [quick_start.md](quick_start.md) | 30-minute MVP tutorial |
| [ai_patterns.md](ai_patterns.md) | State machines, behavior trees, utility AI |
| [animation_guide.md](animation_guide.md) | Animation techniques for companions |
| [tracking_reference.md](tracking_reference.md) | Body, hand, and face tracking |
| [community_resources.md](community_resources.md) | Packages, samples, and tutorials |

## Core Framework Overview

RealityKit is Apple's framework built specifically for augmented reality with:

- Photo-realistic rendering
- Native Swift APIs
- ARKit integration
- Physics-based rendering
- Transform and skeletal animations
- Spatial audio
- Rigid body physics

## Key Concepts

### Entity-Component-System (ECS)

```swift
// Entity: Container for your AR objects
let companion = Entity()

// Component: Modular behaviors
struct CompanionComponent: Component {
    var mood: Mood = .neutral
    var energy: Float = 1.0
}

// System: Logic that processes entities
class CompanionBehaviorSystem: System {
    static let query = EntityQuery(where: .has(CompanionComponent.self))

    func update(context: SceneUpdateContext) {
        for entity in context.entities(matching: Self.query) {
            // Update companion behavior
        }
    }
}
```

### Quick Setup

```swift
import SwiftUI
import RealityKit

struct ARCompanionView: View {
    var body: some View {
        ARViewContainer().edgesIgnoringSafeArea(.all)
    }
}

struct ARViewContainer: UIViewRepresentable {
    func makeUIView(context: Context) -> ARView {
        let arView = ARView(frame: .zero)

        let anchor = AnchorEntity(plane: .horizontal)
        arView.scene.addAnchor(anchor)

        Task {
            let companion = try await Entity.load(named: "Companion")
            anchor.addChild(companion)
        }

        return arView
    }
}
```

## Essential Community Packages

| Package | Purpose |
|---------|---------|
| [RealityActions](https://github.com/migueldeicaza/RealityActions) | Procedural animation framework |
| [BodyTracking](https://github.com/Reality-Dev/BodyTracking) | Body and hand tracking utilities |
| [RealityUI](https://github.com/maxxfrazer/RealityUI) | 3D UI components |
| [FocusEntity](https://github.com/maxxfrazer/FocusEntity) | AR placement indicator |
| [HandVector](https://github.com/XanderXu/HandVector) | visionOS gesture recognition |
| [GoncharKit](https://github.com/gonchar/GoncharKit) | visionOS helper utilities |
| [RealityMorpher](https://github.com/Utsira/RealityMorpher) | Blend shape animations |

## Sample Projects

### Community

- [RealityKit-Sampler](https://github.com/john-rocky/RealityKit-Sampler) - Comprehensive feature samples
- [RealityKit CardFlip](https://github.com/maxxfrazer/RealityKit-CardFlip) - Card game example
- [ImmersiveMoveAndRotate](https://github.com/simonbs/ImmersiveMoveAndRotate) - visionOS gestures
- [VisionCraft](https://github.com/Sigil-Wen/VisionCraft) - Minecraft for Vision Pro

### Apple Official

- [SwiftStrike](https://developer.apple.com/documentation/realitykit/swiftstrike_creating_a_game_with_realitykit) - Multiplayer game
- [Swift Splash](https://developer.apple.com/documentation/visionos/swift-splash) - visionOS interactive ride
- [Building an Immersive Experience](https://developer.apple.com/documentation/realitykit/building_an_immersive_experience_with_realitykit) - Underwater scene

## WWDC Sessions

### Essential Viewing

| Year | Session | Topic |
|------|---------|-------|
| 2023 | [Build spatial experiences](https://developer.apple.com/videos/play/wwdc2023/10080/) | visionOS fundamentals |
| 2021 | [Dive into RealityKit 2](https://developer.apple.com/videos/play/wwdc2021/10074/) | Framework updates |
| 2019 | [Building Apps with RealityKit](https://developer.apple.com/videos/play/wwdc2019/605/) | Core concepts |

## Platform Support

| Feature | iOS | visionOS |
|---------|-----|----------|
| Basic Entities | 13+ | 1.0+ |
| Body Tracking | 14+ | 1.0+ |
| Hand Tracking | Via Vision | Native |
| Spatial Audio | 13+ | 1.0+ |
| Custom Materials | 15+ | Limited |

---

**Original Repository:** [divalue/Awesome-RealityKit](https://github.com/divalue/Awesome-RealityKit)
**Stars:** 349 | **License:** CC0 1.0

**Enhanced by:** Metatron Agent
**Enhancement Focus:** AR Companion Development
**Skill Version:** 2.0.0-enhanced
