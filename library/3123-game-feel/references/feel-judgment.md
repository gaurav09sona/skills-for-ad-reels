# Feel judgment — where to add it, where NOT to, and how to triage an app

Generating feel is the easy half. The craft is **discernment** — which moments
deserve it, which contexts forbid it, and how to review an existing app rather
than blindly sprinkling motion everywhere. This file is the design-judgment layer
that turns "add juice" into "add the *right* juice in the *right* place."

---

## Auditing an existing app for feel (triage mode)

When the user asks you to "make this app feel better" (vs. "add a celebration
here"), do NOT start coding. **Inspect first, present a numbered candidate table,
then let the user pick** — unless they explicitly asked for direct
implementation.

### Where feedback is most often weak (audit checklist)

Walk the app and look for flat moments in these categories:

- **Primary button** taps / presses
- **Toggle / picker / tab / segmented** changes
- **Drag / swipe / reorder / gesture** completion
- **Save / submit / sync / refresh / import / export**
- **Success / warning / error / empty / loading** states
- **Navigation** transitions / sheets / full-screen covers / hero moments
- **Counters / streaks / progress rings / badges / rewards / milestones**
- **Onboarding reveals & first-time wins**

### Present a candidate table (then wait)

```
| # | Area | Opportunity | Suggested feel | Likely APIs | Effort |
```

Each row carries: location · current issue · proposed treatment · likely APIs ·
effort · accessibility/platform risk. The user picks numbers; you implement only
the chosen rows.

### Strong vs weak candidates

**Strong** (add feel here):
- An important action got weak/no feedback.
- An abrupt state change with no continuity.
- The outcome is *visible* but not *felt*.
- Repeated interactions feel flat-identical.
- A milestone lands with no payoff.

**Weak** (skip — feel here is wrong):
- It happens extremely often (feel desensitizes; see utility).
- It's a medical / legal / finance-critical flow.
- It risks harming Reduce-Motion comprehension.

### Effort bands

| Band | Examples |
|---|---|
| **Low** | modifiers, haptics, spring tuning, symbol effects, counter transitions |
| **Medium** | reusable button styles, card transitions, custom feedback wrappers, simple particles |
| **High** | coordinated multi-step sequences, advanced Core Haptics, cross-screen continuity systems |

---

## When NOT to add feel (app-context guardrails)

Restraint isn't just "don't overdo it" — specific contexts actively *forbid*
delight. Avoid camera shake / dramatic feel / celebratory motion for:

- **Routine actions** done many times per session (a haptic/animation on every
  one desensitizes and annoys).
- **Finance, medical, legal, or other high-trust flows** — drama reads as
  careless, even untrustworthy, exactly where the user wants calm competence.
- **Text-entry / forms / reading-heavy screens** where motion hurts legibility.
- **Long or repeated background processes** — a celebration per sync is noise.
- **Any moment where Reduce-Motion users lose clarity** if the motion is removed.

**Good fits** (where feel earns its keep):
- A dramatic milestone / reward reveal.
- Locking a dragged card/object into place.
- A strong success/failure with genuine emotional weight.
- Simulated impact (slam / collision / breakthrough / countdown finish).
- Apps that intentionally lean arcade / fitness / streak / habit / music /
  creator.

### Container, not window

Treat shake (and big motion generally) as a **screen / panel / card-group**
effect — shake the relevant container, not the whole app window, unless you are
*intentionally* being cinematic. (Implementation in
[view-layer-juice.md](view-layer-juice.md).)

### Offer opt-out toggles

When the app has a settings surface or a strong personality, **propose** making
feel opt-out-able:
- a **Reduced Motion** mode (beyond the system setting),
- a **Haptics** toggle,
- a **"Celebrations" / "Delight"** toggle.

This respects users who find delight distracting without removing it for everyone.

### Positioning language (how to frame the work)

Frame feel as a **product improvement, not decoration**. Useful phrasings:
- "make **save** feel confirmed"
- "make **streak progress** feel earned"
- "make **invalid actions** feel clearly rejected"
- "make **navigation transitions** feel connected"

---

## Structural Reduce-Motion enforcement (one entry point)

The skill teaches the Reduce-Motion *rule* everywhere, and per-call branching
(`if reduceMotion { … } else { … }`) is fine for one-off animations. But across a
whole codebase, "remember to check Reduce Motion at every call site" leaks — some
animation eventually ships without the guard.

**The structural upgrade: route ALL animation through one Reduce-Motion-aware
helper** so it is enforced by construction, not discipline:

```swift
enum Motion {
    /// Use INSTEAD of `withAnimation` everywhere. Runs the body without animation
    /// when Reduce Motion is on; `rethrows` keeps it transparent to throwing closures.
    static func animate<Result>(_ animation: Animation = .default,
                                _ body: () throws -> Result) rethrows -> Result {
        if UIAccessibility.isReduceMotionEnabled {
            return try body()                  // apply the state change with no animation
        } else {
            return try withAnimation(animation, body)
        }
    }
}

// Call site — no per-site Reduce-Motion check needed:
Motion.animate(.spring(response: 0.4, dampingFraction: 0.6)) { scale = 1.0 }
```

Now "respect Reduce Motion" is true everywhere `Motion.animate` is used, and a
lint/grep for raw `withAnimation(` finds the call sites that bypassed it. This is
the enforcement mechanism behind the rule — not a replacement for the rule.

> This handles the *motion* axis. It does NOT cover particles, sounds, or shake —
> those still need their own Reduce-Motion gates (skip particles/shake, skip
> non-essential sounds). And remember some users enable Reduce Motion for
> *sensory* reasons, so the sound path is gated too.

---

## Anti-patterns — the things that kill feel (relocated from the skill overview)

| Anti-pattern | Why it's wrong | Fix |
|---|---|---|
| Delaying a haptic (`asyncAfter`) | Breaks causality — reads as a glitch, not feedback | Fire at the exact interaction frame |
| Haptic on every scroll tick / keystroke | Desensitizes the user, drains battery | Reserve for significant moments (utility) |
| Haptics without `supportsHaptics` gate | No-op on iPad/Mac/Simulator; crashes if engine assumed | `guard CHHapticEngine.capabilitiesForHardware().supportsHaptics` |
| Ignoring Reduce Motion | Excludes/harms motion-sensitive users; App Store risk | `@Environment(\.accessibilityReduceMotion)` + non-animated reward |
| Confetti birthRate 200+ | Frame drops on older chips | Cap 50–80, 3–5 shapes, stop after burst |
| Channels out of sync | Haptic, sound, and shake at different times feels broken | Fire all three from one code path / one trigger |
| `SpriteView(scene: GameScene())` in `body` | Recreates the scene every re-render → state loss | `@State private var scene = …` |
| Default physics bitmasks (`0xFFFFFFFF`) | Phantom collisions, contacts that never fire | Named `PhysicsCategory` constants on every body |
| Spawning nodes in `update()` without removal | Unbounded node growth → frame drops → OOM | Offscreen check / TTL action / object pool |
| Strong `self` in `.repeatForever` actions | Leaks the scene; old actions keep running after transition | `[weak self]` + `run(_, withKey:)` to cancel |
| Sound on every micro-interaction, ignoring mute | Annoying; disrespects the silent switch | Short SFX, honor mute, skip under Reduce Motion |
| Celebrating a milestone on every check | Fires repeatedly, feels broken | Persist unlock state; celebrate once |
| Dramatic feel in a finance/medical/legal flow | Drama reads as careless in high-trust contexts | "When NOT to add feel" guardrails (above) |
| A haptic per shake oscillation; always-animating shader ignoring Reduce Motion | Stutters, not an impact; constant motion excludes sensitive users | One haptic at the first peak; gate the shader's animation driver |
| Fixed virtual thumbstick; wrong-brand controller glyphs | Forces the thumb to the controls; confuses players | Spawn the stick where they first touch; `pad.buttonA.sfSymbolsName` |
| Matchmaking before Game Center auth | Silent no-op — no error fires | `authenticateHandler` at launch; wait for `isAuthenticated` |

## Self-audit checklist (relocated from the skill overview)

Before calling a feel implementation done:

**Haptics**
- [ ] Every haptic fires at the exact interaction frame (no `asyncAfter`)
- [ ] Weight matches meaning (heavy/rigid for impacts, success/warning for outcomes)
- [ ] `supportsHaptics` gate present; degrades silently on iPad/Mac/Simulator
- [ ] `generator.prepare()` called before latency-sensitive triggers
- [ ] Core Haptics engines set `stoppedHandler` AND `resetHandler`
- [ ] Reserved for significant moments — not every tap/scroll

**Visual**
- [ ] Springs used for "alive" motion; `dampingFraction` tuned to context
- [ ] Press states squash/stretch (scaleEffect + spring)
- [ ] SF Symbols use `.symbolEffect` where it adds polish for free
- [ ] Confetti capped (birthRate ≤ 80, ≤ 5 shapes), stops after burst
- [ ] Screen shake / hitstop reserved for genuinely heavy moments

**Audio**
- [ ] SFX short (CAF/WAV), synced to the same trigger as haptic + visual
- [ ] Non-essential sounds honor the mute switch
- [ ] No sounds when Reduce Motion is enabled

**Accessibility (gates everything)**
- [ ] Reduce Motion honored everywhere; equally rewarding non-animated fallback
- [ ] No *information* lost when motion is off (reward still appears/confirms)
- [ ] Low Power Mode respected for haptics

**SpriteKit (if used)**
- [ ] Scene stored in `@State` when hosted in `SpriteView`
- [ ] Named `PhysicsCategory` constants; `contactTestBitMask` set where contacts needed
- [ ] `physicsWorld.contactDelegate` set in `didMove(to:)`
- [ ] Delta-time movement; time-step clamped against post-background spikes
- [ ] Offscreen/finished nodes removed (TTL action or pool); add/remove balanced
- [ ] `[weak self]` in action closures; debug overlays gated `#if DEBUG`
- [ ] Texture atlases for animated sprites; `SKShapeNode` avoided in hot paths
- [ ] Ran the SpriteKit auditor ([spritekit-auditor.md](spritekit-auditor.md))

## See also

- [view-layer-juice.md](view-layer-juice.md) — the container-shake implementation
  the guardrails reference.
- [celebrations.md](celebrations.md) — the per-call Reduce-Motion branching +
  `reduceMotionOverride` test seam this helper generalizes.
