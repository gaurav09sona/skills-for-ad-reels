# 05 — Shape, Corners & Geometry

← [SKILL.md](../SKILL.md) · Images: [`assets/05-shape-depth/`](../assets/05-shape-depth/)

Reference: [`squircle-radius-01…04`](../assets/05-shape-depth/) — nesting formula diagrams and squircle-vs-circular-arc comparisons.

---

## 5.1 Continuous curvature (the squircle)

Apple corners are **not** circular arcs. They use continuous curvature (a superellipse-like curve) where the curvature ramps smoothly from zero along the straight edge to its maximum at the corner apex and back.

- A circular-arc corner has a curvature discontinuity where the arc meets the straight edge. The eye registers it as a slight "kink."
- A continuous corner has no discontinuity and reads as a single organic form.
- Visually, a continuous corner appears **slightly larger and softer** than a circular corner of the same nominal radius.

**Implementation:**
| Environment | Method |
|---|---|
| SwiftUI | `RoundedRectangle(cornerRadius: r, style: .continuous)` |
| UIKit | `layer.cornerCurve = .continuous` |
| Figma | Corner smoothing set to 60% ("iOS" preset) |
| CSS | No native support. Approximate with an SVG/CSS `clip-path` superellipse, or accept `border-radius` and add ~10% to the radius to compensate for the visual size difference. |

## 5.2 Corner radius scale

| Token | Radius | Use |
|---|---|---|
| xxs | 4pt | Tiny elements: checkmark boxes, small tags, badge backgrounds |
| xs | 6–8pt | Compact controls: small buttons, input fields, chips |
| s | 10–12pt | Standard controls: toggle tracks, segmented controls, medium buttons, text fields |
| **m** | **14–16pt** | **Cards, alert dialogs, popovers, notification banners** |
| l | 18–20pt | Bottom sheets, large cards, major container surfaces |
| xl | 24–28pt | Full-screen sheet tops, hero cards, media containers |
| 2xl | 32–40pt | Large floating panels, prominent modal cards |
| full | 50% of height | Capsules: pills, toggle switches, chips where height/2 > 18 |

## 5.3 Nesting — concentric corners

When one rounded shape sits inside another, the inner radius must be computed, not guessed:

```
inner_radius = outer_radius − padding
```

A 16pt-radius card with 16pt padding contains elements at 0pt radius (sharp) — which is why cards usually pair a 16pt radius with a smaller inner padding for rounded children, e.g. 16pt outer / 8pt padding → 8pt inner radius.

**Rules:**
- Inner corners are **always** smaller than outer corners. An inner radius larger than its container's reads as a mistake.
- If the formula yields a negative value, the child is too close to the corner — increase padding or square the child.
- Circular elements (avatars, FABs, round icon buttons) are perfect circles: radius = half the width.
- Capsule buttons: radius = half the height. A 36pt-tall button has an 18pt radius.

## 5.4 Consistency rules

- **Consistent within a hierarchy level.** All cards in one grid share a radius. All buttons in one toolbar share a radius.
- **Never mix a 0pt corner with rounded corners in the same visual group.** Either all elements in the group are rounded or all are sharp.
- **If a modal has 16pt corners, nothing inside it may have 0pt corners.** Everything in that context participates in the soft shape language.

## 5.5 Shape language summary

- **Everything is soft.** Sharp 0pt corners are reserved for full-bleed edges (an image touching the screen edge), separators, and hairlines.
- **Larger radius = more lifted.** A background surface might use 12pt; a prominent floating card uses 24pt. Radius is a depth cue that reinforces shadow and material.
- **Radius scales with size, not arbitrarily.** A 40pt chip and a 400pt panel should not share a radius — the chip looks blobby or the panel looks stiff.

## 5.6 The depth stack

Shape, material, and shadow are three expressions of one depth model. Keep them in agreement:

| Depth level | Radius | Material | Shadow |
|---|---|---|---|
| Background surface | 0–12pt | Opaque | None |
| Inline card | 14–16pt | Opaque or ultra-thin | Y 2pt, blur 6–8pt, 8–10% |
| Floating panel / popover | 14–20pt | Regular | Y 4pt, blur 16pt, 12% |
| Sheet / modal | 24pt (top corners) | Regular–Thick | Y 8pt, blur 24pt, 14% |
| Full-screen overlay | 28pt+ | Thick | Y 12–20pt, blur 40–60pt, 16–20% |

A card with a 24pt radius and no shadow reads as broken; so does a 4pt-radius element with a 40pt blur shadow. Move down the table as one unit.

Details: [06 — Materials](06-materials-liquid-glass.md) · [07 — Shadows & Lighting](07-shadows-lighting.md)

---

**Prev:** [04 — Layout & Spacing](04-layout-spacing.md) · **Next:** [06 — Materials & Liquid Glass](06-materials-liquid-glass.md)
