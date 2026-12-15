# Community Resources for RealityKit Development

A curated collection of open-source packages, sample projects, and learning resources for building AR companions with RealityKit.

## Essential Packages

### Animation & Actions

**RealityActions**
- **Repository:** [github.com/migueldeicaza/RealityActions](https://github.com/migueldeicaza/RealityActions)
- **Purpose:** Cocos2D-style action framework for procedural animations
- **Key Features:**
  - MoveBy, RotateBy, ScaleBy actions
  - Sequence and parallel action execution
  - Easing functions (EaseIn, EaseOut, EaseBounce, EaseElastic)
  - RepeatForever for looping animations
  - Async/await support
- **Installation:**
  ```swift
  .package(url: "https://github.com/migueldeicaza/RealityActions.git", from: "1.0.0")
  ```
- **Quick Start:**
  ```swift
  ActionManagerSystem.registerSystem()
  entity.start(MoveBy(duration: 1.0, delta: SIMD3(0, 1, 0)))
  ```

**RealityMorpher**
- **Repository:** [github.com/Utsira/RealityMorpher](https://github.com/Utsira/RealityMorpher)
- **Purpose:** Morph target / blend shape animations
- **Key Features:**
  - Facial expression animations
  - Character deformation
  - Keyframe animation support (iOS 17+)
- **Limitations:** Not compatible with visionOS (requires CustomMaterial)
- **Use Case:** Companion facial expressions and reactions

---

### Body & Hand Tracking

**BodyTracking**
- **Repository:** [github.com/Reality-Dev/BodyTracking](https://github.com/Reality-Dev/BodyTracking)
- **Purpose:** Simplified body tracking for RealityKit
- **Key Features:**
  - 3D and 2D body positioning
  - Hand tracking
  - Face tracking with geometry morphing
  - People occlusion
- **Requirements:** iOS 15+, A12 chip, Swift 5.5
- **Quick Start:**
  ```swift
  let character = try await RKLoader.loadBodyTrackedEntityAsync(named: "Character")
  let bodyAnchor = AnchorEntity(.body)
  scene.addAnchor(bodyAnchor)
  bodyAnchor.addChild(character)
  ```

**HandVector**
- **Repository:** [github.com/XanderXu/HandVector](https://github.com/XanderXu/HandVector)
- **Purpose:** Hand gesture recognition for visionOS
- **Key Features:**
  - Cosine similarity gesture matching
  - 8 built-in gesture templates
  - FingerShape analysis (curl, pinch, spread)
  - macOS companion app for simulator testing
- **Requirements:** visionOS 1.0+, Xcode 15.2+
- **Use Case:** Companion responds to hand gestures on Vision Pro

---

### UI & Interaction

**RealityUI**
- **Repository:** [github.com/maxxfrazer/RealityUI](https://github.com/maxxfrazer/RealityUI)
- **Purpose:** 3D UI components for AR/VR
- **Components:**
  - RUISwitch (toggle control)
  - RUIStepper (increment/decrement)
  - RUISlider (value selection)
  - RUIButton (action trigger)
- **Features:**
  - Drag gestures with constraints
  - Turn gestures for rotation
  - Tap gestures
  - Spin and shake animations
- **Quick Start:**
  ```swift
  RealityUI.registerComponents()
  RealityUI.enableGestures(.all, on: arView)
  ```

**FocusEntity**
- **Repository:** [github.com/maxxfrazer/FocusEntity](https://github.com/maxxfrazer/FocusEntity)
- **Purpose:** AR placement indicator
- **Use Case:** Show users where companion will be placed
- **Quick Start:**
  ```swift
  let focusSquare = FocusEntity(on: arView, focus: .classic)
  // Automatically tracks AR scene
  ```

---

### Geometry & Materials

**RealityGeometries**
- **Repository:** [github.com/maxxfrazer/RealityGeometries](https://github.com/maxxfrazer/RealityGeometries)
- **Purpose:** Additional geometry types for RealityKit
- **Shapes:** Custom meshes beyond built-in primitives
- **Use Case:** Create unique companion body parts

**Euclid**
- **Repository:** [github.com/nicklockwood/Euclid](https://github.com/nicklockwood/Euclid)
- **Purpose:** Procedural 3D geometry
- **Features:**
  - Extrusion of 2D paths
  - CSG (Constructive Solid Geometry) operations
  - Boolean operations (union, subtract, intersect)
- **Use Case:** Generate custom companion accessories

**ShaderGraphCoder**
- **Repository:** [github.com/praeclarum/ShaderGraphCoder](https://github.com/praeclarum/ShaderGraphCoder)
- **Purpose:** Write RealityKit shaders in Swift
- **Use Case:** Custom visual effects for companions

---

### visionOS Utilities

**GoncharKit**
- **Repository:** [github.com/gonchar/GoncharKit](https://github.com/gonchar/GoncharKit)
- **Purpose:** RealityKit helper functions for visionOS
- **Features:**
  - Outline mesh generation
  - Double-sided materials
  - Skeleton visualization
  - Animation and particle control
  - Distance calculations
  - Hierarchy navigation
  - Collision shape generation
- **Use Case:** Essential utilities for visionOS companion development

**ImmersiveMoveAndRotate**
- **Repository:** [github.com/simonbs/ImmersiveMoveAndRotate](https://github.com/simonbs/ImmersiveMoveAndRotate)
- **Purpose:** Gesture handling example for visionOS
- **Demonstrates:**
  - DragGesture for entity movement
  - RotateGesture3D for rotation
  - Axis constraints
- **Use Case:** Reference implementation for companion manipulation

---

## Sample Projects

### Learning & Reference

**RealityKit-Sampler**
- **Repository:** [github.com/john-rocky/RealityKit-Sampler](https://github.com/john-rocky/RealityKit-Sampler)
- **Samples:**
  - Put the Box - Basic entity placement
  - Gigant Robots - USDZ and animations
  - Big Monitor - Video textures
  - Building Blocks - Ray casting and collisions
  - Speech Balloon - Face tracking
  - Special Move - Body tracking
  - Face Cropper - Facial detection
  - AR Hockey - Multiplayer collaboration
  - Hand Interaction - Vision framework gestures
- **Use Case:** Learn fundamental RealityKit patterns

### visionOS Projects

**VisionCraft**
- **Repository:** [github.com/Sigil-Wen/VisionCraft](https://github.com/Sigil-Wen/VisionCraft)
- **Description:** Minecraft clone for Vision Pro
- **Demonstrates:** Voxel rendering, spatial interaction

**BeatmapVisionPro**
- **Repository:** [github.com/fabio914/BeatmapVisionPro](https://github.com/fabio914/BeatmapVisionPro)
- **Description:** Beat Saber map visualizer
- **Demonstrates:** Rhythm-based entity movement

**HandsWidth**
- **Repository:** [github.com/FlipByBlink/HandsWidth](https://github.com/FlipByBlink/HandsWidth)
- **Description:** Hand tracking measurement app
- **Demonstrates:** Precise hand tracking usage

---

## Official Apple Resources

### Documentation

- [RealityKit Overview](https://developer.apple.com/augmented-reality/realitykit/)
- [RealityKit API Documentation](https://developer.apple.com/documentation/realitykit)
- [Understanding RealityKit's Modular Architecture](https://developer.apple.com/documentation/visionos/understanding-the-realitykit-modular-architecture)
- [Entity Component System Guide](https://developer.apple.com/documentation/realitykit/implementing-systems-for-entities-in-a-scene)
- [Loading Entities from Files](https://developer.apple.com/documentation/realitykit/loading-entities-from-a-file)
- [Custom Materials with Metal](https://developer.apple.com/documentation/realitykit/modifying-realitykit-rendering-using-custom-materials)
- [Physics Simulation Optimization](https://developer.apple.com/documentation/realitykit/designing-scene-hierarchies-for-efficient-physics-simulation)
- [Performance Improvement Guide](https://developer.apple.com/documentation/realitykit/improving-the-performance-of-a-realitykit-app)
- [Accessibility in AR](https://developer.apple.com/documentation/realitykit/improving-the-accessibility-of-realitykit-apps)

### Sample Apps

- [Building an Immersive Experience](https://developer.apple.com/documentation/realitykit/building_an_immersive_experience_with_realitykit) - Underwater scene with post-processing
- [SwiftStrike](https://developer.apple.com/documentation/realitykit/swiftstrike_creating_a_game_with_realitykit) - Multiplayer AR game
- [Swift Splash](https://developer.apple.com/documentation/visionos/swift-splash) - Interactive visionOS ride
- [Diorama](https://developer.apple.com/documentation/visionos/diorama) - Reality Composer Pro scenes
- [Hello World](https://developer.apple.com/documentation/visionos/world) - visionOS educational app

---

## WWDC Sessions

### 2023 (visionOS Launch)

| Session | Description |
|---------|-------------|
| [Build spatial experiences with RealityKit](https://developer.apple.com/videos/play/wwdc2023/10080/) | RealityKit fundamentals for visionOS |
| [Enhance your spatial computing app with RealityKit](https://developer.apple.com/videos/play/wwdc2023/10081/) | Advanced 3D content techniques |
| [Explore rendering for spatial computing](https://developer.apple.com/videos/play/wwdc2023/10095/) | Rendering and visual effects |
| [Meet RealityKit Trace](https://developer.apple.com/videos/play/wwdc2023/10099/) | Performance profiling tool |
| [Explore materials in Reality Composer Pro](https://developer.apple.com/videos/play/wwdc2023/10202/) | Material authoring workflow |
| [Build great games for spatial computing](https://developer.apple.com/videos/play/wwdc2023/10096/) | Game development patterns |

### 2021 (RealityKit 2)

| Session | Description |
|---------|-------------|
| [Dive into RealityKit 2](https://developer.apple.com/videos/play/wwdc2021/10074/) | Major framework updates |
| [Explore advanced rendering with RealityKit 2](https://developer.apple.com/videos/play/wwdc2021/10075/) | Custom materials and effects |

### 2019-2020 (Foundation)

| Session | Description |
|---------|-------------|
| [Introducing RealityKit and Reality Composer](https://developer.apple.com/videos/play/wwdc2019/603/) | Framework introduction |
| [Building Apps with RealityKit](https://developer.apple.com/videos/play/wwdc2019/605/) | Practical game development |
| [Building Collaborative AR Experiences](https://developer.apple.com/videos/play/wwdc2019/610/) | Multiplayer AR |
| [What's new in RealityKit](https://developer.apple.com/videos/play/wwdc2020/10612/) | 2020 updates |

---

## Tutorials & Articles

### Getting Started

- [Getting started with RealityKit](https://maxxfrazer.medium.com/getting-started-with-realitykit-3b401d6f6f) - Medium series by Max Frazer
- [Introduction to RealityKit on iOS](https://betterprogramming.pub/introduction-to-realitykit-on-ios-entities-gestures-and-ray-casting-8f6633c11877) - Entities, gestures, ray casting
- [Create your first AR app with RealityKit and SwiftUI](https://medium.com/twinkl-educational-publishers/create-your-first-ar-app-with-realitykit-and-swiftui-7c5d1388b5)
- [Building an AR app with RealityKit](https://www.ralfebert.com/ios/realitykit-dice-tutorial/) - Dice game tutorial
- [CodingXR RealityKit Series](https://codingxr.com/?tag=realitykit) - Multiple tutorials

### Advanced Topics

- [How to animate AR objects with SwiftUI and RealityKit](https://medium.com/twinkl-educational-publishers/how-to-animate-ar-objects-with-swiftui-and-realitykit-b14730c4fad9)
- [Applying collision events in RealityKit](https://betterprogramming.pub/realitykit-on-ios-part-2-applying-collision-events-d64b6e10421f)
- [VisionOS Development Tips and Tricks](https://hackernoon.com/visionos-development-tips-and-tricks-for-building-apple-vision-pro-apps)
- [RealityKit chapter from Kodeco book](https://www.kodeco.com/books/apple-augmented-reality-by-tutorials/v1.0/chapters/9-realitykit)

### Reference Materials

- [Evolution of Metal, ARKit, and RealityKit](https://github.com/ynagatomo/evolution-Metal-ARKit-RealityKit-sheet) - Framework evolution chart
- [Awesome visionOS](https://github.com/stevenpaulhoward/awesome-visionos) - Additional visionOS resources

---

## Tools

### Reality Composer Pro
- Included with Xcode 15+
- Visual scene design for visionOS
- Material editing
- Animation timeline
- Particle system editor

### Reality Composer (iOS/iPadOS)
- App Store download
- Create .reality files
- Add behaviors and triggers
- Audio integration
- AR Quick Look export

### RealityKit Trace
- Instruments template for RealityKit performance
- GPU and CPU profiling
- Draw call analysis
- Memory tracking

---

## Community Forums

- [Apple Developer Forums - RealityKit](https://developer.apple.com/forums/tags/realitykit)
- [Apple Developer Forums - visionOS](https://developer.apple.com/forums/tags/visionos)
- [r/RealityKit](https://reddit.com/r/realitykit)
- [r/VisionPro](https://reddit.com/r/visionpro)
- [Swift Forums - AR/VR](https://forums.swift.org/c/related-projects/ar-vr)
