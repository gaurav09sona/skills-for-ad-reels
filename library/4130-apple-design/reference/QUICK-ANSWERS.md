# Quick Answers

← [SKILL.md](../SKILL.md)

Decision → answer. One line each. Follow the link when the reasoning matters.

---

## Motion decisions

| Question | Answer |
|---|---|
| Should this animation bounce? | Only if the interaction involved physical momentum (flick, throw, drag release). Otherwise critically damped. → [10](../docs/10-motion-core.md) |
| How fast should feedback appear? | Instantly, on press/click-**down**. Never on release. |
| What if the user interrupts a mid-flight animation? | Redirect immediately from its current live position and velocity. No jump, no waiting. |
| How does a flicked object land? | Project momentum forward with a decelerating curve; snap to the nearest target **to the projection**, carrying release velocity. |
| Where should a menu/popover appear from? | Anchored to and emerging from its trigger — never the screen center. |
| Where should a panel exit to? | Back the way it entered. Symmetric path. |
| What's the default spring? | Damping 1.0, response 0.3–0.4. |
| What's the signature curve? | `cubic-bezier(0.32, 0.72, 0, 1)`; mirror is `cubic-bezier(0, 0, 0.68, 0.32)`. |
| Can I animate height? | No. `transform`, `opacity`, `filter` only. |
| What happens under reduced motion? | Springs and slides become opacity cross-fades; bounce removed; essential cues kept. |
| How long between staggered list items? | 30–50ms. |
| Linear easing — ever? | Only for continuous loops: shimmer, constant rotation, marquee. |

## Motion graphics decisions

| Question | Answer |
|---|---|
| Is this UI motion or motion graphics? | User owns the timeline = UI. Playhead owns it = motion graphics. → [12 §1](../docs/12-motion-graphics.md) |
| How long should a beat be? | 24 frames at 24fps. Build everything on the grid. |
| How long to hold after a beat lands? | 14–30 frames (0.6–1.25s). Stillness is what makes motion legible. |
| Should elements start together? | No. Offset 2–6 frames. |
| Motion blur? | Always on, 180° shutter. |
| How many camera moves per shot? | One. |
| How should a logo reveal work? | Mask wipe, blur resolve, or specular sweep. Never particles, never bounce, never rotation. |
| Why is my gradient banding? | No grain. Add 1–3% animated grain and grade in 10-bit. |
| How long to leave type on screen? | `(words / 3) + 0.5` seconds, counted from when motion **stops**. |
| Ease-in-out or ease-out? | Ease-out, 80/20 deceleration bias. |
| Can a data bar overshoot? | No — it would display a false value mid-animation. |

## Visual decisions

| Question | Answer |
|---|---|
| What shape are corners? | Continuous-curvature squircles, from the radius scale, concentric when nested. → [05](../docs/05-shape-corners.md) |
| How opaque should a floating surface be? | Proportional to importance: small floating controls very translucent; alerts/modals much more opaque + a scrim. |
| How much letter-spacing? | Negative on large headlines, neutral on body, positive on small/caption/all-caps. |
| How are shadows lit? | One soft overhead light: highlight on top edges, soft diffuse shadow beneath, scaling with elevation. |
| How much color should a screen use? | Mostly neutral grayscale, one restrained accent, semantic colors strictly for their meaning. |
| What's the default padding? | 16pt. |
| What's the default body text? | 17pt SF Pro Regular, 0 tracking, ~1.29 leading. |
| Light or dark gray for dark mode surfaces? | `#1C1C1E` and up. Pure black only for the deepest base layer. |
| Do I need a border on this card? | No. The shadow separates it. |
| Do I need a shadow on this blurred toolbar? | No. The material is the depth cue. |
| Should this text have a shadow? | No. Fix the contrast. |
| Gradient direction? | 180° for surface depth, 135° for diagonal energy, radial for spotlight. Analogous hues only. |

## Layout decisions

| Question | Answer |
|---|---|
| How much should be on screen at once? | One dominant focal point. Common path visible, advanced options one level deeper. |
| Center or left align this paragraph? | Left. Always, for body text. |
| How big is this touch target? | ≥ 44 × 44pt, even if the visible element is smaller. |
| Gap within a section vs between sections? | Between must be ≥1.5× within. Typically 16pt vs 24–32pt. |
| Where does a list separator start? | At the content edge (16pt in), not the screen edge. |
| Spacing value not on the 4/8 grid? | Change it to the nearest grid value. |

## Ambiguity resolution

| Situation | Default |
|---|---|
| No accent color specified | System blue |
| No mode specified | Support both; design light first, verify dark |
| Spring params unspecified | Damping 1.0, response 0.35 |
| Radius unspecified for a card | 16pt |
| Duration unspecified | 300ms with the push curve |
| Font unavailable | `-apple-system` → Inter |
| Frame rate unspecified for film | 24fps |
| Conflict between two rules | The more restrained option wins |
