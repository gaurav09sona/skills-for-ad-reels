# AI Patterns for AR Companions

This reference covers AI behavior patterns specifically designed for AR companion characters.

## Table of Contents
1. [State Machine Pattern](#state-machine-pattern)
2. [Behavior Tree Pattern](#behavior-tree-pattern)
3. [Utility AI Pattern](#utility-ai-pattern)
4. [Emotion System](#emotion-system)
5. [Integration with LLMs](#integration-with-llms)

---

## State Machine Pattern

The simplest approach for predictable companion behavior.

### Basic Implementation

```swift
enum CompanionState {
    case idle
    case following
    case playing
    case resting
    case curious
    case responding
}

class CompanionStateMachine {
    var currentState: CompanionState = .idle
    var stateTimer: Double = 0
    var companion: Entity

    func update(deltaTime: Double, context: AIContext) {
        stateTimer += deltaTime

        switch currentState {
        case .idle:
            updateIdle(context: context)
        case .following:
            updateFollowing(context: context)
        case .playing:
            updatePlaying(context: context)
        case .resting:
            updateResting(context: context)
        case .curious:
            updateCurious(context: context)
        case .responding:
            updateResponding(context: context)
        }
    }

    private func updateIdle(context: AIContext) {
        // Random look-around behavior
        if stateTimer > 3.0 {
            lookAtRandomPoint()
            stateTimer = 0
        }

        // Transition conditions
        if context.userDistance > 2.0 {
            transition(to: .following)
        } else if context.hasNewStimulus {
            transition(to: .curious)
        } else if context.energy < 0.2 {
            transition(to: .resting)
        }
    }

    private func updateFollowing(context: AIContext) {
        moveToward(context.userPosition, speed: 0.5)

        if context.userDistance < 1.0 {
            transition(to: .idle)
        }
    }

    private func transition(to newState: CompanionState) {
        // Exit current state
        onExitState(currentState)

        // Enter new state
        currentState = newState
        stateTimer = 0
        onEnterState(newState)
    }

    private func onEnterState(_ state: CompanionState) {
        switch state {
        case .idle:
            playAnimation("idle", loop: true)
        case .following:
            playAnimation("walk", loop: true)
        case .playing:
            playAnimation("play", loop: true)
        case .resting:
            playAnimation("sleep", loop: true)
        case .curious:
            playAnimation("look", loop: false)
        case .responding:
            break // Set by trigger
        }
    }
}

struct AIContext {
    var userPosition: SIMD3<Float>
    var userDistance: Float
    var energy: Float
    var hasNewStimulus: Bool
    var detectedGesture: HandGesture?
}
```

---

## Behavior Tree Pattern

More flexible for complex, nested decision-making.

### Node Types

```swift
// Base protocol for all behavior nodes
protocol BehaviorNode {
    func evaluate(context: BehaviorContext) -> BehaviorResult
}

enum BehaviorResult {
    case success   // Task completed
    case failure   // Task failed
    case running   // Task in progress
}

// Context passed through the tree
struct BehaviorContext {
    var companion: Entity
    var userPosition: SIMD3<Float>
    var energy: Float
    var mood: Mood
    var deltaTime: Double
    var memory: [String: Any]  // For blackboard pattern
}
```

### Composite Nodes

```swift
// Sequence: All children must succeed
class SequenceNode: BehaviorNode {
    var children: [BehaviorNode]
    private var currentIndex = 0

    init(_ children: BehaviorNode...) {
        self.children = children
    }

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        while currentIndex < children.count {
            let result = children[currentIndex].evaluate(context: context)

            switch result {
            case .success:
                currentIndex += 1
            case .running:
                return .running
            case .failure:
                currentIndex = 0
                return .failure
            }
        }
        currentIndex = 0
        return .success
    }
}

// Selector: First child that succeeds wins
class SelectorNode: BehaviorNode {
    var children: [BehaviorNode]
    private var currentIndex = 0

    init(_ children: BehaviorNode...) {
        self.children = children
    }

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        while currentIndex < children.count {
            let result = children[currentIndex].evaluate(context: context)

            switch result {
            case .success:
                currentIndex = 0
                return .success
            case .running:
                return .running
            case .failure:
                currentIndex += 1
            }
        }
        currentIndex = 0
        return .failure
    }
}

// Parallel: Run all children simultaneously
class ParallelNode: BehaviorNode {
    var children: [BehaviorNode]
    var successThreshold: Int  // How many must succeed

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        var successes = 0
        var failures = 0

        for child in children {
            let result = child.evaluate(context: context)
            switch result {
            case .success: successes += 1
            case .failure: failures += 1
            case .running: break
            }
        }

        if successes >= successThreshold {
            return .success
        } else if failures > (children.count - successThreshold) {
            return .failure
        }
        return .running
    }
}
```

### Decorator Nodes

```swift
// Inverter: Flips success/failure
class InverterNode: BehaviorNode {
    var child: BehaviorNode

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        switch child.evaluate(context: context) {
        case .success: return .failure
        case .failure: return .success
        case .running: return .running
        }
    }
}

// Repeater: Repeat child N times
class RepeaterNode: BehaviorNode {
    var child: BehaviorNode
    var repeatCount: Int
    private var currentCount = 0

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        while currentCount < repeatCount {
            let result = child.evaluate(context: context)
            if result == .running {
                return .running
            }
            currentCount += 1
        }
        currentCount = 0
        return .success
    }
}

// Cooldown: Only run after time has passed
class CooldownNode: BehaviorNode {
    var child: BehaviorNode
    var cooldownTime: Double
    private var lastRunTime: Double = -999

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        let currentTime = Date().timeIntervalSince1970

        if currentTime - lastRunTime < cooldownTime {
            return .failure
        }

        let result = child.evaluate(context: context)
        if result == .success {
            lastRunTime = currentTime
        }
        return result
    }
}
```

### Leaf Nodes (Actions and Conditions)

```swift
// Condition: Check energy level
class HasEnergyNode: BehaviorNode {
    var threshold: Float

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        return context.energy >= threshold ? .success : .failure
    }
}

// Condition: Check user distance
class UserNearbyNode: BehaviorNode {
    var maxDistance: Float

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        let distance = length(context.userPosition - context.companion.position)
        return distance <= maxDistance ? .success : .failure
    }
}

// Action: Move toward target
class MoveToUserNode: BehaviorNode {
    var speed: Float = 1.0
    var arrivalDistance: Float = 1.0

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        let distance = length(context.userPosition - context.companion.position)

        if distance <= arrivalDistance {
            return .success
        }

        let direction = normalize(context.userPosition - context.companion.position)
        context.companion.position += direction * speed * Float(context.deltaTime)
        return .running
    }
}

// Action: Play animation
class PlayAnimationNode: BehaviorNode {
    var animationName: String
    var waitForCompletion: Bool = false

    func evaluate(context: BehaviorContext) -> BehaviorResult {
        // Implementation depends on animation system
        return .success
    }
}
```

### Example Behavior Tree

```swift
func createCompanionBehaviorTree() -> BehaviorNode {
    return SelectorNode(
        // Priority 1: Rest if tired
        SequenceNode(
            InverterNode(child: HasEnergyNode(threshold: 0.2)),
            PlayAnimationNode(animationName: "yawn"),
            RestNode()
        ),

        // Priority 2: Follow if user is far
        SequenceNode(
            InverterNode(child: UserNearbyNode(maxDistance: 2.0)),
            PlayAnimationNode(animationName: "walk"),
            MoveToUserNode(speed: 0.5)
        ),

        // Priority 3: React to gestures
        SequenceNode(
            DetectedGestureNode(),
            ReactToGestureNode()
        ),

        // Priority 4: Random idle behaviors
        SelectorNode(
            CooldownNode(
                child: LookAroundNode(),
                cooldownTime: 5.0
            ),
            CooldownNode(
                child: PlayAnimationNode(animationName: "scratch"),
                cooldownTime: 15.0
            ),
            IdleNode()
        )
    )
}
```

---

## Utility AI Pattern

Best for companions with many competing desires.

```swift
struct Consideration {
    var name: String
    var evaluate: (AIContext) -> Float  // Returns 0.0 - 1.0
    var weight: Float = 1.0
}

struct Action {
    var name: String
    var considerations: [Consideration]
    var execute: (Entity, AIContext) -> Void
}

class UtilityAI {
    var actions: [Action] = []

    func selectBestAction(context: AIContext) -> Action? {
        var bestAction: Action?
        var bestScore: Float = 0

        for action in actions {
            let score = calculateScore(for: action, context: context)
            if score > bestScore {
                bestScore = score
                bestAction = action
            }
        }

        return bestAction
    }

    private func calculateScore(for action: Action, context: AIContext) -> Float {
        guard !action.considerations.isEmpty else { return 0 }

        var totalScore: Float = 1.0

        for consideration in action.considerations {
            let score = consideration.evaluate(context) * consideration.weight
            totalScore *= score

            // Early exit if score drops to zero
            if totalScore <= 0 { return 0 }
        }

        // Normalize by number of considerations
        let modifier = 1.0 - (1.0 / Float(action.considerations.count))
        let makeUpValue = (1.0 - totalScore) * modifier

        return totalScore + (makeUpValue * totalScore)
    }
}

// Example setup
func setupCompanionUtilityAI() -> UtilityAI {
    let ai = UtilityAI()

    // Rest action
    ai.actions.append(Action(
        name: "rest",
        considerations: [
            Consideration(name: "tiredness") { context in
                return 1.0 - context.energy  // More tired = higher score
            },
            Consideration(name: "safeLocation") { context in
                return context.userDistance < 3.0 ? 1.0 : 0.5
            }
        ],
        execute: { entity, _ in
            // Start rest animation
        }
    ))

    // Follow action
    ai.actions.append(Action(
        name: "follow",
        considerations: [
            Consideration(name: "userFar") { context in
                return min(context.userDistance / 5.0, 1.0)
            },
            Consideration(name: "hasEnergy") { context in
                return context.energy
            }
        ],
        execute: { entity, context in
            // Move toward user
        }
    ))

    // Play action
    ai.actions.append(Action(
        name: "play",
        considerations: [
            Consideration(name: "energy") { context in
                return context.energy > 0.5 ? context.energy : 0
            },
            Consideration(name: "userNear") { context in
                return context.userDistance < 2.0 ? 1.0 : 0.3
            },
            Consideration(name: "boredom") { context in
                return context.memory["idleTime"] as? Float ?? 0.5
            }
        ],
        execute: { entity, _ in
            // Start play animation
        }
    ))

    return ai
}
```

---

## Emotion System

Add emotional depth to companion behavior.

```swift
struct EmotionState {
    var happiness: Float = 0.5      // 0 = sad, 1 = joyful
    var energy: Float = 1.0         // 0 = exhausted, 1 = energetic
    var curiosity: Float = 0.5      // 0 = bored, 1 = fascinated
    var affection: Float = 0.5      // 0 = distant, 1 = attached
    var anxiety: Float = 0.0        // 0 = calm, 1 = stressed

    mutating func update(deltaTime: Double) {
        // Natural decay toward neutral
        happiness = lerp(happiness, 0.5, factor: 0.001 * Float(deltaTime))
        curiosity = lerp(curiosity, 0.3, factor: 0.002 * Float(deltaTime))
        anxiety = lerp(anxiety, 0.0, factor: 0.005 * Float(deltaTime))

        // Energy slowly depletes
        energy = max(0, energy - 0.0001 * Float(deltaTime))
    }

    mutating func onEvent(_ event: CompanionEvent) {
        switch event {
        case .petted:
            happiness = min(1.0, happiness + 0.2)
            affection = min(1.0, affection + 0.1)
        case .played:
            happiness = min(1.0, happiness + 0.3)
            energy = max(0, energy - 0.1)
        case .fed:
            energy = min(1.0, energy + 0.3)
            happiness = min(1.0, happiness + 0.1)
        case .ignored(duration: let duration):
            happiness = max(0, happiness - 0.01 * Float(duration))
            affection = max(0, affection - 0.005 * Float(duration))
        case .startled:
            anxiety = min(1.0, anxiety + 0.3)
            curiosity = max(0, curiosity - 0.1)
        case .discoveredSomething:
            curiosity = min(1.0, curiosity + 0.4)
        case .rested:
            energy = min(1.0, energy + 0.5)
            anxiety = max(0, anxiety - 0.2)
        }
    }

    var dominantMood: Mood {
        if anxiety > 0.6 { return .anxious }
        if energy < 0.2 { return .tired }
        if happiness > 0.7 { return .happy }
        if happiness < 0.3 { return .sad }
        if curiosity > 0.7 { return .curious }
        return .neutral
    }
}

enum CompanionEvent {
    case petted
    case played
    case fed
    case ignored(duration: Double)
    case startled
    case discoveredSomething
    case rested
}

enum Mood {
    case happy, sad, neutral, tired, curious, anxious
}

func lerp(_ a: Float, _ b: Float, factor: Float) -> Float {
    return a + (b - a) * factor
}
```

---

## Integration with LLMs

For conversational companions using Claude or other LLMs.

```swift
class ConversationalCompanion {
    var emotionState: EmotionState
    var conversationHistory: [Message] = []
    var companionPersonality: String

    struct Message {
        var role: String  // "user" or "assistant"
        var content: String
    }

    init() {
        self.emotionState = EmotionState()
        self.companionPersonality = """
            You are a playful AR companion creature. You speak in short,
            enthusiastic sentences. You're curious about the world and
            love to make your human friend smile. You occasionally make
            cute sound effects like *chirp* or *bounce*.
            """
    }

    func generateResponse(to userInput: String) async -> String {
        // Build context with emotion state
        let emotionContext = """
            Current emotional state:
            - Happiness: \(emotionState.happiness)
            - Energy: \(emotionState.energy)
            - Curiosity: \(emotionState.curiosity)

            Adjust your response to reflect these emotions.
            """

        let systemPrompt = companionPersonality + "\n\n" + emotionContext

        // Add to history
        conversationHistory.append(Message(role: "user", content: userInput))

        // Call Claude API (simplified)
        let response = await callClaudeAPI(
            system: systemPrompt,
            messages: conversationHistory
        )

        // Add response to history
        conversationHistory.append(Message(role: "assistant", content: response))

        // Trim history if too long
        if conversationHistory.count > 20 {
            conversationHistory = Array(conversationHistory.suffix(10))
        }

        return response
    }

    private func callClaudeAPI(system: String, messages: [Message]) async -> String {
        // Implement actual API call to Claude
        // This is a placeholder
        return "I'm excited to chat with you! *bounce*"
    }
}
```

### Voice Input/Output

```swift
import Speech
import AVFoundation

class VoiceCompanion {
    private let speechRecognizer = SFSpeechRecognizer()
    private let synthesizer = AVSpeechSynthesizer()
    private var conversationalAI: ConversationalCompanion

    func startListening() {
        // Request authorization and start recognition
        SFSpeechRecognizer.requestAuthorization { status in
            if status == .authorized {
                self.beginRecognition()
            }
        }
    }

    private func beginRecognition() {
        // Implementation for continuous speech recognition
        // When user finishes speaking, call:
        // handleUserSpeech(recognizedText)
    }

    func handleUserSpeech(_ text: String) async {
        // Get response from AI
        let response = await conversationalAI.generateResponse(to: text)

        // Speak response
        speak(response)

        // Trigger companion animation based on response
        triggerSpeakingAnimation()
    }

    private func speak(_ text: String) {
        let utterance = AVSpeechUtterance(string: text)
        utterance.voice = AVSpeechSynthesisVoice(language: "en-US")
        utterance.rate = 0.5
        utterance.pitchMultiplier = 1.2  // Slightly higher pitch for cuteness
        synthesizer.speak(utterance)
    }
}
```

---

## Performance Tips

1. **Throttle AI updates**: 10-30 Hz is sufficient for most behaviors
2. **Use spatial partitioning** for many entities
3. **Cache expensive calculations** like pathfinding
4. **Profile with RealityKit Trace** tool
5. **Batch similar behaviors** when possible

```swift
class ThrottledAISystem: System {
    var updateInterval: Double = 0.1  // 10 Hz
    var timeSinceUpdate: Double = 0

    func update(context: SceneUpdateContext) {
        timeSinceUpdate += context.deltaTime

        if timeSinceUpdate >= updateInterval {
            performAIUpdate(context: context)
            timeSinceUpdate = 0
        }
    }
}
```
