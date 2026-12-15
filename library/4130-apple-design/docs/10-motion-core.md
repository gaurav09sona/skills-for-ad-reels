# 10 — Motion Core: Physics, Springs & Timing

← [SKILL.md](../SKILL.md) · Images: [`assets/09-motion-principles/`](../assets/09-motion-principles/) (21 refs)

Reference sheets:
- [`spring-damping-01…04`](../assets/09-motion-principles/) — damping/stiffness/mass curve comparisons; the canonical gentle/quick/bouncy/slow plots
- [`easing-curves-01…05`](../assets/09-motion-principles/) — easing function cheat sheets
- [`animation-principles-01…07`](../assets/09-motion-principles/) — squash/stretch, anticipation, follow-through
- [`graph-editor-01…05`](../assets/09-motion-principles/) — velocity graph editing, curve smoothness

**This doc governs interactive UI motion.** Authored linear motion graphics is a different discipline — see [12 — Motion Graphics](12-motion-graphics.md).

---

## 10.1 Philosophy

Motion exists to explain, not to decorate. Every animation answers one of three questions:
1. **Where did this come from?** (origin)
2. **Where did it go?** (destination)
3. **What just changed?** (state)

If an animation answers none of these, cut it.

Apple's motion feels physical because it obeys physical intuitions: things have mass, momentum persists, nothing starts or stops instantaneously, and everything remains grabbable while moving.

## 10.2 The spring system

Springs, not duration-based curves, are the default for interactive motion. A spring is defined by **damping** and **response**.

### Damping (damping ratio)
| Value | Behavior | Use |
|---|---|---|
| < 1.0 | Underdamped — overshoots and settles back | Momentum-driven motion |
| **1.0** | **Critically damped — reaches target smoothly, stops, no bounce** | **The DEFAULT for all UI motion** |
| > 1.0 | Overdamped — sluggish, approaches slowly from below | Rarely used; feels unresponsive |

### Response
The time (in seconds) for the spring to complete most of its travel — effectively the perceived duration.

| Response | Character | Use |
|---|---|---|
| 0.15–0.2s | Snappy, immediate | Small state changes: button press, toggle, selection |
| 0.3s | Standard | Most transitions: sheets, popovers |
| 0.4s | Smooth, gentle | Larger movements: repositioning panels, sliding content |
| 0.5s+ | Slow, deliberate | Rare — major page transitions where the motion should be *perceived* |

### The three canonical springs
| Name | Damping | Response | When |
|---|---|---|---|
| **Default** | 1.0 | 0.3–0.4 | Everything, unless a reason exists otherwise |
| **Momentum** | 0.8 | 0.3–0.4 | The interaction involved a flick, throw, or drag release |
| **Playful** | 0.5–0.6 | 0.2–0.3 | Deliberately expressive moments only — badges, celebratory states |

## 10.3 When to bounce and when not to

**The single rule: bounce only if the interaction that triggered it involved physical momentum.**

| Trigger | Bounce? | Reason |
|---|---|---|
| User flicked / threw / dragged and released | **Yes** — damping 0.8 | The user's own momentum is being carried forward |
| User tapped a button | No — damping 1.0 | A tap has no momentum to carry |
| Programmatic appearance (menu, alert, toast) | No — damping 1.0 | Nothing physical caused it |
| Toggle knob | Slight — damping 0.7–0.8 | Mimics a physical switch snapping past its detent |
| Sheet dragged up and released | Yes — damping 0.8 | Momentum |
| Sheet dismissed by a Done button | No — damping 1.0 | No gesture occurred |

Overshoot on an element that simply faded in is the most common motion anti-pattern. It reads as decoration because it *is* decoration.

## 10.4 Easing curves (non-spring contexts)

When springs are unavailable — CSS transitions, keyframed exports, simple state changes:

| Interaction | Duration | Easing |
|---|---|---|
| Button press feedback | 50–80ms | ease-out |
| Color change (active state) | 80–100ms | ease-out |
| Opacity fade in | 150–200ms | ease-out |
| Opacity fade out | 100–150ms | ease-in |
| Scale appear | 150–200ms | `cubic-bezier(0.32, 0.72, 0, 1)` |
| Slide / push transition | 300–400ms | `cubic-bezier(0.32, 0.72, 0, 1)` |
| Pop / dismiss transition | 300–350ms | `cubic-bezier(0, 0, 0.68, 0.32)` |
| Shared element / morph | 300–450ms | `cubic-bezier(0.4, 0, 0.2, 1)` |
| Skeleton shimmer | 1200–1500ms | linear, repeating |

### The signature curve
```
cubic-bezier(0.32, 0.72, 0, 1)
```
Starts fast, decelerates smoothly to a complete stop. This is the Apple screen-transition ease-out. Its mirror, for reverse transitions:
```
cubic-bezier(0, 0, 0.68, 0.32)
```

**Never use `linear` for entrance or exit.** Linear easing has no acceleration and reads as mechanical. Linear is correct only for continuous, non-narrative motion: a shimmer loop, a constant rotation, a scrolling marquee.

## 10.5 The ten motion principles

### 1. Latency is everything
The moment lag appears, the feeling of directness collapses. Respond on **press-down**, not release. Audit every debounce, timer, and artificial delay on the input path. Any non-essential delay is a regression.

### 2. Direct manipulation (1:1 tracking)
Touch and content move together, pixel for pixel. **Respect the grab offset** — if the user grabs a card's left edge, the card follows with that offset preserved; it does not snap its center to the finger. Track a short history of pointer positions (not just the current one) so release velocity is accurate.

### 3. Interruptibility — the most important principle
Thought and gesture happen in parallel. A user must be able to grab a moving element mid-flight and reverse it. This rules out pre-scripted CSS keyframes for gesture-driven motion — they cannot be grabbed. Springs can.

### 4. Velocity handoff
When a gesture ends, the animation continues at the finger's exact velocity. There must be no visible seam between dragging and animating. Pass release velocity as the spring's initial velocity.

### 5. Momentum projection
Do not snap to the nearest boundary from the release point. Project the resting position from velocity, then snap to the nearest target **to that projection**. This is what makes a flick feel like a throw.

```
projected = current + (velocity / 1000) * d / (1 − d)
where d ≈ 0.998 (deceleration rate)
```

### 6. Spatial consistency
Enter and exit along the same path. A panel that slides in from the right dismisses to the right. If something disappeared one way, it must reappear from there.

### 7. Anchored origins
Menus, popovers, and sheets originate from their trigger. Set `transform-origin` to the triggering control. A menu growing from its own center is wrong; it must grow *from the button that summoned it*.

### 8. Hint in the direction of the gesture
Humans predict from trajectory. Intermediate motion should telegraph the outcome — Control Center modules grow *toward* the finger. The in-between frames must point at where things are going.

### 9. Rubber-banding
At boundaries, resist progressively rather than hard-stopping. A hard stop reads as frozen; continuous resistance reads as responsive-but-at-the-limit.

```
offset = (overshoot × dimension × 0.55) / (dimension + 0.55 × |overshoot|)
```

### 10. Decompose 2D motion
Never animate a diagonal as one spring. Run independent X and Y springs so each axis can be interrupted and re-targeted separately.

## 10.6 Interruption rules

Apply to every transition, without exception:

1. **Never lock input during a transition.** Anything can be grabbed at any time.
2. **On interruption, read the element's current on-screen position** — the live presentation value, not its logical or target value. Start the new animation from there.
3. **Carry velocity through re-targeting.** On a reversal, blend the old velocity into the new spring; never hard-cut to zero.
4. **Decompose into independent axes** so a re-target on one axis doesn't disturb the other.

## 10.7 Additive animation

When an animation begins while another is running, the new motion is **added to the current state**, not substituted for it.

Example: a sheet is at y=150 moving up at 200pt/s when a new target of y=100 appears. The new spring starts at **y=150 with velocity 200**, targeting 100 — it does not restart from rest.

This avoids the "brick wall" velocity discontinuity where one animation hard-cuts to another. On the web this requires a velocity-aware spring library (Motion/Framer Motion, react-spring, Popmotion).

## 10.8 Performance

| Rule | Detail |
|---|---|
| Target frame rate | 60fps minimum; 120fps on ProMotion |
| Animatable properties | **`transform`, `opacity`, `filter`** (filter in moderation) |
| Never animate | `width`, `height`, `top`, `left`, `margin`, `padding` — all trigger layout recalculation |
| Clock | `requestAnimationFrame`, display-synced |
| `will-change` | Only where motion is imminent, never globally — it consumes GPU memory |
| Blur cost | `backdrop-filter` is the most expensive common effect. Limit simultaneous large blurred surfaces to 2–3. |

**Smoothness is about content per frame, not just frame rate.** Keep per-frame positional change below the perceptual threshold. For genuinely fast motion, a subtle motion blur or directional stretch encodes speed and prevents strobing.

## 10.9 Reduced motion

`prefers-reduced-motion: reduce` means **replace positional motion with opacity cross-fades** — not "remove all motion."

| Replace | With |
|---|---|
| Slides | Opacity cross-fade, 150–200ms |
| Springs with bounce | Critically damped (1.0) or instant |
| Parallax, 3D tilt, oscillation | Removed entirely |
| Large repositioning | Fade out during travel, fade in when settled |
| Opacity and color transitions | **Keep them** — they do not trigger vestibular issues |

Full accessibility handling: [14 — Accessibility](14-accessibility.md).

---

**Prev:** [09 — Components](09-components.md) · **Next:** [11 — Motion Transitions](11-motion-transitions.md)
