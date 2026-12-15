# Haptics — the complete reference

Tactile feedback for iOS, from one-line presets to fully custom audio-synced
patterns. iPhone-only (Taptic Engine) — no-op on iPad, Mac, and Simulator. iOS
13+; `.sensoryFeedback` is iOS 17+. Always gate on hardware support.

## Which API do I use?

```
Need haptic feedback?
│
├── Simple tap / collision / snap        → UIImpactFeedbackGenerator
├── Picker / segmented / scrub past tick → UISelectionFeedbackGenerator
├── Success / warning / error outcome    → UINotificationFeedbackGenerator
├── SwiftUI, value-driven, iOS 17+       → .sensoryFeedback(_, trigger:)
├── Custom pattern / audio sync / rumble → Core Haptics (CHHapticEngine)
└── Pattern authored in a file           → AHAP file + CHHapticPattern(contentsOf:)
```

## Quick "when to use" map

| Interaction | Haptic |
|---|---|
| Button tap | `.light` impact |
| Important / primary button | `.medium` impact |
| Heavy / physical action (drop, lock-in) | `.heavy` or `.rigid` impact |
| Soft / gentle confirm | `.soft` impact |
| Toggle switch | selection changed |
| Picker / slider detent / scrub tick | selection changed |
| Save / complete success | `.success` notification |
| Caution / destructive warning | `.warning` notification |
| Failure / invalid | `.error` notification |
| Collision in a game | `.medium`/`.heavy` impact, or Core Haptics transient |
| Charge-up / continuous tension | Core Haptics continuous event |

## Tier 1 — UIFeedbackGenerator (UIKit presets)

System-tuned, cannot be customized, one line each. This is the right tool ~90% of
the time.

```swift
import UIKit

// IMPACT — physical taps, impacts, snapping into place
let impact = UIImpactFeedbackGenerator(style: .medium)  // .light .medium .heavy .soft .rigid
impact.prepare()                        // call ~0.1s before firing; cuts latency, holds engine ~1s
impact.impactOccurred()
impact.impactOccurred(intensity: 0.5)   // iOS 13+, 0…1

// SELECTION — discrete value changes (picker wheel, segmented control)
let selection = UISelectionFeedbackGenerator()
selection.selectionChanged()

// NOTIFICATION — operation outcomes
let note = UINotificationFeedbackGenerator()
note.notificationOccurred(.success)     // .success .warning .error
```

**`prepare()` matters.** The Taptic Engine sleeps to save power; the first haptic
after idle has perceptible latency. Call `prepare()` shortly before a
latency-sensitive trigger (e.g. on `touchesBegan`, fire on `touchesEnded`). The
engine stays warm ~1 second.

**Anti-pattern — delayed feedback breaks causality:**
```swift
// WRONG — the 0.2s delay reads as a glitch, not feedback
performAction()
DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) {
    UIImpactFeedbackGenerator(style: .medium).impactOccurred()
}
// CORRECT — fire at the interaction moment
UIImpactFeedbackGenerator(style: .medium).impactOccurred()
performAction()
```

## Tier 2 — SwiftUI `.sensoryFeedback` (iOS 17+)

Declarative, no generator lifecycle, fires when a tracked value changes. Prefer
this in SwiftUI.

```swift
struct LikeButton: View {
    @State private var likes = 0
    var body: some View {
        Button("♥ \(likes)") { likes += 1 }
            .sensoryFeedback(.impact(weight: .medium), trigger: likes)
    }
}
```

Available feedbacks: `.success`, `.warning`, `.error`, `.selection`,
`.increase`, `.decrease`, `.start`, `.stop`, `.alignment`, `.levelChange`,
`.impact(weight:intensity:)`, `.impact(flexibility:intensity:)`.

Conditional firing (only on a specific transition):

```swift
.sensoryFeedback(trigger: score) { old, new in
    new > old ? .increase : .decrease     // return nil to suppress
}
```

## Tier 3 — Core Haptics (custom patterns)

Reach for `CHHapticEngine` when presets aren't expressive enough: a textured
rumble, a charging meter, a haptic synced to a sound, a looping pattern with
real-time intensity control.

### Engine lifecycle (set the recovery handlers — non-optional)

```swift
import CoreHaptics

final class Haptics {
    private var engine: CHHapticEngine?

    func start() {
        guard CHHapticEngine.capabilitiesForHardware().supportsHaptics else { return }
        do {
            let engine = try CHHapticEngine()
            // The haptic server can stop (interruption, app suspend) or reset
            // (server crash). WITHOUT these handlers the engine stays dead and
            // every subsequent play silently fails.
            engine.stoppedHandler = { reason in
                // reasons: .audioSessionInterrupt .applicationSuspended
                //          .idleTimeout .systemError .engineDestroyed …
                try? engine.start()
            }
            engine.resetHandler = { try? engine.start() }
            try engine.start()
            self.engine = engine
        } catch {
            // haptics are non-critical — fail silently, never crash the app
        }
    }
}
```

### Events — transient vs continuous

```swift
// TRANSIENT — a single crisp tap. intensity = strength, sharpness = crisp(1)↔dull(0)
let tap = CHHapticEvent(eventType: .hapticTransient, parameters: [
    CHHapticEventParameter(parameterID: .hapticIntensity, value: 1.0),
    CHHapticEventParameter(parameterID: .hapticSharpness, value: 0.5)
], relativeTime: 0)

// CONTINUOUS — a sustained vibration with a duration
let buzz = CHHapticEvent(eventType: .hapticContinuous, parameters: [
    CHHapticEventParameter(parameterID: .hapticIntensity, value: 0.8),
    CHHapticEventParameter(parameterID: .hapticSharpness, value: 0.3)
], relativeTime: 0, duration: 2.0)

let pattern = try CHHapticPattern(events: [tap, buzz], parameters: [])
let player = try engine.makePlayer(with: pattern)
try player.start(atTime: CHHapticTimeImmediate)
```

### Dynamic parameters & curves (real-time modulation)

An *advanced* player can loop and be modulated while playing — e.g. a rumble that
intensifies as a meter fills.

```swift
let adv = try engine.makeAdvancedPlayer(with: pattern)
adv.loopEnabled = true
try adv.start(atTime: CHHapticTimeImmediate)

// Push a live parameter change (intensity multiplier 0…1)
try adv.sendParameters([
    CHHapticDynamicParameter(parameterID: .hapticIntensityControl, value: 0.5, relativeTime: 0)
], atTime: CHHapticTimeImmediate)

// Or schedule a smooth ramp with a parameter curve
let curve = CHHapticParameterCurve(parameterID: .hapticIntensityControl, controlPoints: [
    .init(relativeTime: 0,   value: 0.2),
    .init(relativeTime: 1.0, value: 1.0)
], relativeTime: 0)
try adv.scheduleParameterCurve(curve, atTime: CHHapticTimeImmediate)
```

Dynamic parameter IDs: `.hapticIntensityControl`, `.hapticSharpnessControl`,
`.hapticAttackTimeControl`, `.hapticDecayTimeControl`, `.hapticReleaseTimeControl`
(and audio equivalents `.audioVolumeControl`, `.audioPitchControl`, …).

### Stop, pause, resume, finish

```swift
try player.stop(atTime: CHHapticTimeImmediate)
try adv.pause(atTime: CHHapticTimeImmediate)
try adv.resume(atTime: CHHapticTimeImmediate)
try adv.seek(toOffset: 0)

// Auto-stop the engine when all players finish (saves power)
engine.notifyWhenPlayersFinished { _ in .stopEngine }   // or .leaveEngineRunning
```

## AHAP files (author patterns as data)

Design haptics (optionally with synchronized audio) in an `.ahap` JSON file and
ship it in the bundle. Decouples haptic design from code.

```json
{
  "Version": 1.0,
  "Pattern": [
    { "Event": {
        "Time": 0.0, "EventType": "HapticTransient",
        "EventParameters": [
          { "ParameterID": "HapticIntensity", "ParameterValue": 1.0 },
          { "ParameterID": "HapticSharpness", "ParameterValue": 0.5 }
    ]}},
    { "Event": {
        "Time": 0.0, "EventType": "AudioCustom",
        "EventWaveformPath": "feedback.wav",
        "EventParameters": [ { "ParameterID": "AudioVolume", "ParameterValue": 0.8 } ]
    }}
  ]
}
```

```swift
let url = Bundle.main.url(forResource: "feedback", withExtension: "ahap")!
let pattern = try CHHapticPattern(contentsOf: url)
let player = try engine.makePlayer(with: pattern)
try player.start(atTime: CHHapticTimeImmediate)
// Or play a file directly: try engine.playPattern(from: url)
```

Audio inside an AHAP must be **under 4.2 MB / 23 seconds**. `EventType`s:
`HapticTransient`, `HapticContinuous`, `AudioContinuous`, `AudioCustom`.

## A reusable HapticManager (celebration-grade)

```swift
#if os(iOS)
import UIKit
import CoreHaptics

final class HapticManager: Sendable {
    static let isSupported: Bool = CHHapticEngine.capabilitiesForHardware().supportsHaptics

    func playSuccess() {
        guard Self.isSupported else { return }
        let g = UINotificationFeedbackGenerator(); g.prepare(); g.notificationOccurred(.success)
    }
    func playWarning() {
        guard Self.isSupported else { return }
        let g = UINotificationFeedbackGenerator(); g.prepare(); g.notificationOccurred(.warning)
    }
    func playImpact(intensity: CGFloat = 0.7) {
        guard Self.isSupported else { return }
        let g = UIImpactFeedbackGenerator(style: .medium); g.prepare()
        g.impactOccurred(intensity: intensity)
    }
    /// Level-up: three rising taps.
    func playLevelUp() {
        guard Self.isSupported else { return }
        let g = UIImpactFeedbackGenerator(style: .heavy); g.prepare()
        for (delay, intensity) in [(0.0, 0.4), (0.1, 0.7), (0.2, 1.0)] as [(TimeInterval, CGFloat)] {
            DispatchQueue.main.asyncAfter(deadline: .now() + delay) { g.impactOccurred(intensity: intensity) }
        }
    }
    /// Arbitrary Core Haptics pattern; engine self-stops when done.
    func playCustom(events: [CHHapticEvent]) {
        guard Self.isSupported else { return }
        do {
            let engine = try CHHapticEngine(); try engine.start()
            let player = try engine.makePlayer(with: CHHapticPattern(events: events, parameters: []))
            try player.start(atTime: CHHapticTimeImmediate)
            engine.notifyWhenPlayersFinished { _ in .stopEngine }
        } catch { /* non-critical */ }
    }
}
#endif
```

> Note: `playLevelUp` uses `asyncAfter` deliberately — the delays *are* the
> pattern (a rhythmic sequence), not a delayed response to one event. The
> causality rule forbids delaying a single feedback after its cause; it does not
> forbid a multi-tap rhythm.

## Haptic design principles (WWDC "audio haptic design")

- **Causality** — fire at the exact moment of the visual change. Never after.
- **Harmony** — the haptic, the sound, and the visual must agree: a heavy object
  gets a heavy haptic + a low thud; a light toggle gets a light tick.
- **Utility** — reserve haptics for significant moments. Buzzing on every scroll
  tick or keystroke desensitizes the user and wastes battery.

## Capability & diagnostics

```swift
let caps = CHHapticEngine.capabilitiesForHardware()
caps.supportsHaptics   // false on iPad, Mac, Simulator, iPod touch
caps.supportsAudio     // can the engine play AHAP audio events?
```

**Haptics not firing — checklist:**
1. Running in the **Simulator** → haptics never work; test on a physical iPhone (8+).
2. **Settings → Sounds & Haptics → System Haptics** is OFF.
3. **Low Power Mode** is ON (the OS may suppress haptics).
4. `supportsHaptics` returns false (iPad/Mac).
5. Intensity below ~0.3 → may be imperceptible; raise it.
6. Core Haptics engine stopped and you didn't set `stoppedHandler` / `resetHandler`.
7. The OS overrode you with a system haptic (notifications) — expected; don't fight it.

## Audio session note (when pairing haptics with your own audio)

If your haptics ride alongside app audio (Core Haptics audio events, or SFX via
`AVAudioEngine`), you need an active `AVAudioSession`. For game/UI sound effects a
non-mixable `.playback` or `.ambient` category is typical; **always** call
`setActive(true)` after setting the category, and remove any installed taps in
`deinit`. (Full audio-session, AVAudioEngine, and Now-Playing material belongs to
a media-specific skill; this reference covers only the haptic-adjacent essentials.)

## Playing feedback sounds — three options by weight (relocated from the skill overview)

```swift
// 1. System sound — lightest, honors the silent switch automatically, no session
import AudioToolbox
AudioServicesPlaySystemSound(1104)   // or a bundled .caf via AudioServicesCreateSystemSoundID

// 2. SpriteKit one-shot — inside a scene, no audio session needed
run(SKAction.playSoundFileNamed("explosion.caf", waitForCompletion: false))

// 3. AVAudioEngine — when you need pitch shift, mixing, effects, or layering
//    (e.g. rising-pitch coin pickup on a combo). See spritekit.md "Audio".
```
