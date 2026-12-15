# 01 — Philosophy & Principles

← [SKILL.md](../SKILL.md) · Images: [`assets/01-foundations/`](../assets/01-foundations/)

---

## 1.1 The four human needs

Every Apple design decision is traceable to one of four needs. When a decision is contested, name which need it serves — if it serves none, it is decoration.

| Need | Meaning | Failure mode it prevents |
|---|---|---|
| **Safety / predictability** | Nothing surprises. If something moves, you understand why and from where. If something appears, its origin is legible. | Anxiety, hesitation, undo-hunting |
| **Understanding** | The current state is always legible. No ambiguity about what is active, available, or just happened. | Confusion, misclicks, abandoned tasks |
| **Achievement** | The user always succeeds. Errors are gentle, undo is one gesture away, the system assists rather than blocks. | Frustration, blame, distrust |
| **Joy** | Beauty, tactility, smoothness for their own sake — even for mundane tasks. | Indifference, replaceability |

## 1.2 The golden rule

**The interface should become invisible.** When someone uses the product they should forget they are using a screen. Motion, material, type, and color should feel so natural that the user perceives *their own intent* rather than the software responding.

Practical test: narrate what the user is doing. If the narration is "she moved the card to the second slot," the design is working. If it is "she tapped the button and the app animated the card," it is not.

## 1.3 Subtraction with intention

Not minimalism for aesthetics — **removal of everything that does not serve the user's goal.**

The subtraction test, applied to every element:
1. Remove it.
2. Is the user's ability to *understand* the screen harmed? Keep it.
3. Is the user's ability to *complete the task* harmed? Keep it.
4. Is the emotional character of the product meaningfully diminished? Keep it — this is the Joy clause, and it is real, but it is the rarest of the three.
5. Otherwise it stays removed.

Reference: [`assets/01-foundations/brand-hero-marketing-*`](../assets/01-foundations/) — note how much of each frame is empty. Negative space is structural, not wasted.

## 1.4 The eight named principles

Use these names explicitly when reasoning about a decision. Naming the principle makes the trade-off visible.

### Purpose
Make with intention. Decide what **not** to build. Every element spends the user's time, attention, and trust — only spend where it pays off. A feature that exists because it was easy to build is a Purpose failure.

### Agency
Keep the user in control. Offer choices rather than forcing one path. Easy undo for mistakes. Confirmation dialogs **only** for genuinely destructive, irreversible actions — overuse trains people to click through, which destroys their protective value.

### Responsibility
Act in the user's interest. Privacy: ask at the right moment, only for what's needed, explain why. Safety: anticipate harm, add previews and disclaimers where appropriate. Cut a feature whose risk outweighs its value.

### Familiarity
Build on what people already know. Use metaphors that honor their physics — a trash can deletes, and things can be pulled back out of it. Be consistent: things that look the same must behave the same and live in the same place. Break a familiar pattern only if you can prove the replacement is better, then test it.

### Flexibility
Design for different contexts, devices, and abilities. Adapt to platform (touch vs pointer), situation (one-handed, in motion, bright sun), and person (age, language, expertise). Let users personalize when no single layout fits everyone.

### Simplicity (not minimalism)
Strip the unnecessary so the core purpose shines.
- **Concision** — plain language, no jargon, fewest steps.
- **Clarity** — hierarchy through order, spacing, contrast; the most important thing is the most obvious thing.
- **Progressive disclosure** — common path first, advanced options one level deeper. A screen showing every possible option *looks* minimal and *is not* simple.

### Craft
Uncompromising attention to detail builds trust. Every spacing, timing, and alignment value is a deliberate, defensible choice. Jittery motion, misaligned icons, and broken layouts read as carelessness — and carelessness in the visible layer implies carelessness in the invisible one. Craft requires iteration; first passes are never right.

### Delight
The result of getting the other seven right. Decide what emotion users should feel — calm, confident, excited — and reinforce it in every decision. Delight is not confetti. It is the culmination.

## 1.5 Visual restraint in practice

- **One dominant focal point per screen.** Every view has a single unambiguous primary action or content object that is visually most prominent via size, weight, color, or position. Two equally-weighted elements create noise even when each is individually simple.
- **Negative space is structural.** Generous space around a primary element *increases* its perceived importance. Resist filling empty areas.
- **Prefer whitespace to lines.** Use a divider only when spacing alone genuinely fails to separate.
- **Specific labels beat generic ones.** "Library," "Messages," "Progress" — not "Home," "More," "Stuff." Specific naming lets people predict what they'll find.

## 1.6 Mapping — proximity implies relationship

- A control sits as close as possible to the exact thing it affects.
- A group of controls mirrors the arrangement of the things they control — same order, same axis.
- **Diagnostic:** if a control needs a label purely because its position doesn't make its function obvious, the mapping is weak. Fix the placement before adding text.

## 1.7 Process discipline

| Rule | Why |
|---|---|
| Prototype interactively before finalizing | Timing, gesture conflicts, and awkward transitions are invisible in static mockups |
| Design visuals and motion together from the start | Animation applied as a post-hoc layer always reads as applied |
| Review motion slowed down (25% or frame-by-frame) | Uneven spacing and overshoot errors are invisible at full speed |
| Test against real content, never placeholder | Glass, shadow, and contrast behave differently over messy photos and long strings |
| Iterate obsessively | Every value in this spec is a starting point to be tuned on the actual device |

## 1.8 Multimodal feedback (sound + haptics)

When feedback spans senses, three rules govern:

- **Causality** — feedback fires at the exact moment of the action and matches its physicality. A light tap gets a light, quiet tick; a major confirmation gets a fuller, warmer tone.
- **Harmony** — visual change, sound, and haptic pulse occur on the same instant. Any perceptible lag breaks the sense of one unified event.
- **Utility** — reserve feedback for meaningful moments: success, error, value committed, object snapped into place. Applying it to every scroll tick trains people to tune all of it out.

**Conventions:** short, bright, non-intrusive tones; rising pitch for success, falling pitch for error. Light quick pulses for selection; one firmer pulse for completion; a distinct multi-pulse pattern reserved for warnings so it is never confused with routine feedback.

---

**Next:** [02 — Typography](02-typography.md) · **Anti-patterns:** [15](15-anti-patterns.md)
