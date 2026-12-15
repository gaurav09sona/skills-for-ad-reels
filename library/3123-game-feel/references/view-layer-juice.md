# View-layer juice — shake, rhythm, and pairing for normal (non-game) apps

The skill's screen shake lives in SpriteKit (`SKCameraNode.shake()`,
[spritekit.md](spritekit.md)) — but **90% of normal apps aren't games** and need
the same feel without a scene. This file is the SwiftUI / UIKit path: container
shake, the timing rules that pair it with a haptic, and the rhythm craft
(secondary staggered visuals, anticipation) that makes feedback read as alive.

---

## Container shake (no SpriteKit)

Shake a **container**, not the whole window — a card, a panel, a row group, the
focal element. Whole-window shake reads as a crash unless you're being
intentionally cinematic.

### Pure-SwiftUI — the "wrong password" field shake (`phaseAnimator`)

The canonical invalid-input micro-interaction. A decaying horizontal offset array
driven by a one-shot trigger, paired with an error haptic on the same trigger:

```swift
@State private var errorTrigger = false

SecureField("Password", text: $password)
    .phaseAnimator([0, -10, 10, -8, 8, -4, 4, 0], trigger: errorTrigger) { view, offset in
        view.offset(x: CGFloat(offset))                 // the decaying array IS the shake
    } animation: { _ in .spring(response: 0.08, dampingFraction: 0.3) }
    .sensoryFeedback(.error, trigger: errorTrigger)     // tactile rejection, same trigger

// On a failed attempt: errorTrigger.toggle()
```

The decaying offset list (`[0, -10, 10, -8, 8, -4, 4, 0]`) is the reusable bit —
each step smaller so it settles fast.

### SwiftUI container shake (`keyframeAnimator`)

For a container/card rejection (heavier than a field). Apply a transient
`.offset` to the parent via `keyframeAnimator` for a tight left-right-left settle;
add a short scale pulse on the **focal element only**, not the whole container:

```swift
cardView
    .keyframeAnimator(initialValue: CGFloat(0), trigger: rejectTrigger) { view, x in
        view.offset(x: x)
    } keyframes: { _ in
        KeyframeTrack {
            CubicKeyframe(0,  duration: 0.04)
            CubicKeyframe(8,  duration: 0.04)
            CubicKeyframe(-6, duration: 0.04)
            CubicKeyframe(4,  duration: 0.04)
            CubicKeyframe(-2, duration: 0.04)
            CubicKeyframe(0,  duration: 0.04)
        }
    }
```

### UIKit

`CAKeyframeAnimation` on the container's `transform.translation.x` (or a
`UIViewPropertyAnimator` sequence for a coordinated shake + scale + blur),
removed on completion back to identity:

```swift
let shake = CAKeyframeAnimation(keyPath: "transform.translation.x")
shake.values = [0, 8, -6, 4, -2, 0]
shake.duration = 0.18
container.layer.add(shake, forKey: "shake")
```

### Concrete defaults

| Knob | Range | Notes |
|---|---|---|
| Duration | 120–220 ms | Short — a shake that lingers reads as broken |
| Amplitude | 4–12 pt | Field error ~4–8; heavy card rejection ~8–12 |
| Decay values | `0, 8, -6, 4, -2, 0` | Each step smaller → settles fast |
| Axis | **Horizontal** for rejection/impact | Radial/mixed-axis only for highly playful apps |

---

## Shake ↔ haptic pairing (timing rules)

These refine — do not contradict — the skill's causality rule (the haptic still
fires at the interaction/peak frame, never `asyncAfter`):

- **Fire the haptic at the FIRST impact peak**, not after the shake finishes. The
  shake's first big offset and the haptic land together.
- **One haptic per shake event.** Don't buzz on every oscillation — that reads as
  a stutter, not an impact.
- **Let visual and tactile intensity rise together** — a bigger shake gets a
  heavier haptic.
- **Inverse-intensity exception:** if the shake is already *strong*, keep the
  haptic *simpler* — two loud channels competing turns to noise.
- **The shake must read on its own** without haptics — on iPad/Mac/Simulator (no
  Taptic Engine), the visual rejection still has to be unmistakable.

---

## Rhythm — primary instant, secondary staggered (visuals only)

The skill's hard rule is "fire all three channels at the SAME instant" — correct
for the **primary** hit. The complementary craft: a **second, slightly delayed
visual** layer often feels more alive than one monolithic animation.

- **Frame 0 (instant, causal):** scale/squash + the haptic + the primary sound.
- **~80–180 ms later (secondary visual garnish):** a glow, a badge pop, a number
  roll, a particle accent.

```swift
.scaleEffect(tapped ? 0.92 : 1.0)                          // frame 0 — instant
.sensoryFeedback(.impact(weight: .medium), trigger: tapped) // frame 0 — haptic
.overlay { if tapped { GlowAccent().task {                  // ~120ms later — visual only
    try? await Task.sleep(for: .milliseconds(120)); showGlow = true
}}}
```

**Anticipation beat:** a tiny wind-up *before* a success reveal (a quick
0.95→pop, or a brief dim-then-brighten) reads as more deliberate and earned than
an instant appearance.

> **Load-bearing caveat — do NOT misread this.** This is NOT permission to
> `asyncAfter` a haptic. The **haptic stays at frame 0**; only the *visual
> garnish* is staggered. "Stagger the secondary visual layer only — the haptic
> never moves off the interaction frame." If you find yourself delaying the
> haptic, you've broken causality.

---

## Juice primitives (relocated from the skill overview)

**Spring animations** — the single most important juice primitive. Overshoot +
settle reads as "alive". Use `.spring(response:dampingFraction:)`: lower
`dampingFraction` = bouncier (0.5–0.6 for playful, 0.8 for subtle).

```swift
withAnimation(.spring(response: 0.4, dampingFraction: 0.6)) { scale = 1.0 }  // pop-in
withAnimation(.bouncy) { isPressed.toggle() }                                // iOS 17 preset
```

**Symbol effects** (iOS 17+) — instant juice on SF Symbols, zero layout work:

```swift
Image(systemName: "heart.fill").symbolEffect(.bounce, value: likeCount)
Image(systemName: "bell.fill").symbolEffect(.wiggle, value: hasAlert)   // iOS 18
```

**Squash & stretch on press** — the button that feels physical:

```swift
.scaleEffect(isPressed ? 0.94 : 1.0)
.animation(.spring(response: 0.3, dampingFraction: 0.6), value: isPressed)
```

**Flash & color pop** — tint a sprite white for one frame on hit; pulse a glow on
unlock. Cheap, reads instantly as "that registered".

---

## See also

- [spritekit.md](spritekit.md) — `SKCameraNode.shake()` + `hitstop` for the
  in-engine (game) shake path.
- [haptics.md](haptics.md) — the causality/harmony/utility rules these pairing
  rules build on.
