# 08 — Iconography

← [SKILL.md](../SKILL.md) · Images: [`assets/06-iconography/`](../assets/06-iconography/)

Reference: [`sf-symbols-01…05`](../assets/06-iconography/) (symbol library, weights, device glyphs) · [`app-icon-grid-01…04`](../assets/06-iconography/) (icon grid templates, Liquid Glass icon treatment).

---

## 8.1 Glyph style

SF Symbols-style construction rules:

| Attribute | Specification |
|---|---|
| Stroke | Uniform weight across the glyph, matched to the adjacent text weight |
| Caps | Rounded line caps |
| Joins | Rounded joins |
| Construction | Built on a consistent grid; shapes derived from circles, rounded rectangles, and consistent angles (typically 45°) |
| Corner rounding | One consistent rounding style across the entire family |
| Detail level | The simplest, most globally recognizable metaphor. Avoid literal, detailed, or culturally-specific imagery. |

**Family coherence test:** any two glyphs from the set, viewed in isolation, should obviously belong together — same rounding, same terminal style, same optical weight.

## 8.2 Optical alignment

Icons are aligned **optically, not mathematically.**

- A triangular play glyph centered by bounding box looks left-heavy; shift it right 1–2% of its width.
- Circular glyphs must be drawn slightly **larger** than square ones to appear the same size (the classic overshoot rule — same reason `O` overshoots `H` in a typeface).
- Diagonal and angular glyphs frequently need a 1–2px nudge to look aligned even when technically centered.
- Verify by squinting or blurring the icon row: misalignment appears immediately.

## 8.3 Icon sizes

| Context | Size |
|---|---|
| Inline with body text | 17pt (match the cap height of adjacent text) |
| Tab bar | 24–28pt |
| Toolbar / nav bar | 20–24pt |
| List row leading icon | 20–29pt (29pt for the colored rounded-square style) |
| Icon-only button glyph | 18–24pt within a 44×44pt hit area |
| Large / feature icon | 40–64pt |
| Empty-state illustration glyph | 64–96pt |

**Icon weight tracks text weight.** A Semibold label takes a Semibold-weight symbol. Mismatched weights are the most common tell of a non-native icon set.

## 8.4 Rendering modes

An icon system must support at least three treatments:

| Mode | Definition | Use |
|---|---|---|
| **Monochrome** | Single flat color | The majority of interface contexts |
| **Hierarchical** | One hue at multiple opacity levels across the glyph's internal parts | Implies depth and layering without introducing new colors |
| **Multicolor / palette** | Fixed, deliberate color assignments to specific glyph parts | Reserved for meaningful, branded, or status-communicating icons — never applied indiscriminately |

## 8.5 Color in icons

- Inactive / secondary icons: system Gray, or foreground at ~60%.
- Active / selected icons: accent color, and optionally switch to the **filled** variant of the glyph.
- Destructive icons: red.
- **Never** color an icon purely decoratively — icon color communicates state.

### Settings-style colored icon squares
The rounded-square colored icon pattern used in Settings-like lists:

| Property | Value |
|---|---|
| Container size | 29 × 29pt |
| Corner radius | 7pt (continuous) |
| Fill | A single saturated system color, flat (no gradient) |
| Glyph | White, ~17–18pt, optically centered |
| Gap to label | 12pt |

Assign colors semantically by category and keep them stable — the color becomes a memory aid for locating a row.

## 8.6 Icon-to-text relationship

- Gap between an icon and its label: **8pt** horizontal (compact contexts 6pt), **4pt** vertical (tab bar stacks).
- Icon and text baselines align optically — the icon's optical center aligns with the text's x-height center, not its baseline.
- Icons scale with Dynamic Type. An icon that stays fixed while text grows breaks the relationship.

## 8.7 Scalability

Every glyph needs to work at small, medium, and large sizes — and a design correct at toolbar size frequently loses legibility at tab-bar or badge size. Where necessary, ship **size-specific variants** with simplified interior detail at small sizes rather than scaling one drawing down.

## 8.8 App icons

| Property | Specification |
|---|---|
| Shape | The system squircle mask — design to the full square canvas, let the system mask it |
| Grid | Design on the standard icon grid; keep the primary form within the safe circle |
| Corner radius | Applied by the system, never baked into the artwork |
| Text | Avoid words. An app icon is a mark, not a sign. |
| Detail | Simple enough to read at 40pt on a home screen and 20pt in Spotlight |
| Background | Full-bleed. No transparency, no drop shadow baked in. |
| Depth | Subtle gradient or layered treatment. On iOS 26+, icons are composed in layers so the system can apply Liquid Glass, tinted, and clear variants. |
| Variants | Provide light, dark, and tinted (monochrome) versions |

Do not replicate UI chrome inside an app icon, and do not use a photograph — Apple icons are constructed marks.

Reference: [`assets/06-iconography/app-icon-grid-02`](../assets/06-iconography/) and [`app-icon-grid-04`](../assets/06-iconography/) show the layered Liquid Glass icon composition.

---

**Prev:** [07 — Shadows & Lighting](07-shadows-lighting.md) · **Next:** [09 — Components](09-components.md)
