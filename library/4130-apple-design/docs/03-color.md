# 03 — Color

← [SKILL.md](../SKILL.md) · Images: [`assets/03-color/`](../assets/03-color/)

Reference sheets: [`system-palette-01…05`](../assets/03-color/) (swatch sets with gray ramps) · [`light-dark-mode-01…04`](../assets/03-color/) (side-by-side mode comparisons).

---

## 3.1 Philosophy

Apple's color system is **systemic, not decorative**. Colors carry meaning and create hierarchy. The palette is deliberately restrained — richness comes from materials, lighting, and depth, not from loud hues.

Three laws:
1. **Accent colors are functional.** One system accent (default blue) marks what is interactive, tappable, selected. Never use the accent for decoration alone.
2. **Semantic colors never change meaning.** Blue = default action. Green = success. Red = destructive/error. Orange = warning. Yellow = caution. These mappings are fixed across the entire product.
3. **Color is never the sole indicator.** Always pair with an icon, label, shape, or position change.

## 3.2 System palette — exact values

| Color | Light | Dark | Meaning / use |
|---|---|---|---|
| **Blue** (default accent) | `#007AFF` | `#409CFF` | Primary buttons, links, selected states, active indicators, toggles on, progress |
| **Green** | `#34C759` | `#30D158` | Success, affirmative, confirmation, completion, health/fitness |
| **Indigo** | `#5856D6` | `#5E5CE6` | Informational, Siri, AI/ML features, special categories |
| **Orange** | `#FF9500` | `#FF9F0A` | Warning, attention needed, temporary flags, calendar indicators |
| **Pink** | `#FF2D55` | `#FF4062` | Favorites, heart/like, health & wellness data |
| **Red** | `#FF3B30` | `#FF453A` | Destructive, error, danger. Means "you might lose something" — never emphasis |
| **Yellow** | `#FFCC00` | `#FFD60A` | Caution, pending, Notes/Watch indicators |
| **Teal** | `#5AC8FA` | `#64D2FF` | Secondary informational, active filters, Maps water |
| **Purple** | `#AF52DE` | `#BF5AF2` | Creative tools, media, secondary accents |
| **Mint** | `#00C7BE` | `#40DED0` | New/special features, tertiary data viz |
| **Brown** | `#A2845E` | `#AC8E69` | Rare — Files, storage, archive categories |
| **Gray** (key neutral) | `#8E8E93` | `#98989D` | Secondary elements, inactive icons, separators, placeholders |

### Neutral ramp — Gray 2 → Gray 6

| Token | Light | Dark |
|---|---|---|
| Gray 2 | `#AEAEB2` | `#636366` |
| Gray 3 | `#C7C7CC` | `#48484A` |
| Gray 4 | `#D1D1D6` | `#3A3A3C` |
| Gray 5 | `#E5E5EA` | `#2C2C2E` |
| Gray 6 | `#F2F2F7` | `#1C1C1E` |

Use for backgrounds, grouped list fills, card fills, separators, and disabled states. Note the ramp **inverts direction** between modes: in light mode the numbers get lighter, in dark mode they get darker. Gray 6 is the lightest light-mode surface and the darkest dark-mode surface.

## 3.3 Background system

### Light mode — layered back to front

| Layer | Value | Use |
|---|---|---|
| System background | `#FFFFFF` | Deepest background for non-grouped content |
| **System Grouped background** | `#F2F2F7` | **Default app background** — settings, grouped lists, most screens. Slightly blue-tinted white. |
| Secondary Grouped (cards/cells) | `#FFFFFF` | Rows and card surfaces sitting *on* the grouped background — the white pops against the blue-gray |
| Tertiary Grouped (nested) | `#F2F2F7` | Recessed areas within cards |
| Fill / Quaternary | `#F2F2F7` @ 80% | Subtle inset areas |
| Separator | `#3C3C43` @ 36%, 1px hairline | Between list rows |

### Dark mode

| Layer | Value | Use |
|---|---|---|
| System background | `#000000` | Deepest layer. True black for OLED. |
| System Grouped background | `#1C1C1E` | Warm very-dark gray — **not** pure black, which creates harsh contrast against content |
| Secondary Grouped (cards) | `#2C2C2E` | Card surfaces |
| Tertiary Grouped | `#3A3A3C` | Nested recesses |
| Fill | `#3A3A3C` @ 60% | Inset areas |
| Separator | `#545458` @ 65% | Between rows |

**Separator placement rule:** a row separator starts at the **content edge** (16pt from the screen edge, aligned with the row's text), not the screen edge, and runs to the right edge. This visually chains the separator to the content it divides.

## 3.4 Gradients

Gradients are a tool for **depth and material**, never decoration.

### Standard surface gradient (cards, panels)
- Direction: 180° (top to bottom), almost imperceptible
- Light: `#FFFFFF` → `#FAFAFC`
- Dark: `#2C2C2E` → `#242426`

### Action button gradient (primary CTA)
- Direction: 180°
- Light: `#0084FF` → `#006EE6` — subtle darkening downward, simulating overhead light
- Dark: `#46A0FF` → `#3791F0`
- Gradient fills the rounded shape; corner radius applied first

### Hero / media gradient
- Direction: varies — radial from a highlight point, or linear 45–135°
- Always an extremely subtle overlay; never overwhelms content
- On photo cards: dark vignette (transparent center → transparent at 60% → black at edges) to push focus inward

### Background gradient (promotional/marketing)
- Linear, often 135° diagonal
- **Analogous or monochromatic hues only** (blue-1 → blue-2). Avoid complementary pairs — jarring hue shifts read as Web 2.0.
- Low to moderate opacity

### Expressive color gradient
Reserved for Siri orb, Fitness rings, status indicators. Multi-stop radial or conic, 5–7 stops minimum to avoid banding.

**Fitness ring reference gradient** (clockwise sweep, heart-rate zones):
`#FF2D55` → `#FF375F` → `#FF9500` → `#FFCC00` → `#34C759`

See [`assets/08-platforms/watchos-rings-*`](../assets/08-platforms/) for the rendered result and [12 — Motion Graphics](12-motion-graphics.md) §6 for animating conic gradients.

## 3.5 Temperature and tinting

- **System backgrounds are never pure neutral gray.** They carry a slight cool/blue tint — note `#F2F2F7` (blue-shifted white) and `#1C1C1E` (blue-shifted near-black).
- White surfaces may be very slightly warmed (`rgb(255,255,253)`) to avoid clinical harshness — context dependent.
- **Pure `#000000` in dark mode is used only for the deepest base layer.** Everything above it uses the dark gray ramp; that difference is what creates the perception of depth.

## 3.6 Contrast and accessibility

| Element | Minimum ratio |
|---|---|
| Primary text on primary background | **7:1** (exceeds WCAG AAA) |
| Secondary text | 4.5:1 (WCAG AA) |
| Large text (18pt bold / 24pt regular+) | 3:1 |
| Interactive element boundary vs adjacent background | 3:1 |

- **Never rely on color alone.** Pair with a checkmark, label, position change, or shape change.
- **Color-blind safe:** the blue/green/red system was designed against protanopia, deuteranopia, and tritanopia — but simulate and confirm, especially for custom data-viz palettes.
- For data visualization with more than three series, vary **shape and pattern** alongside hue.

Full accessibility spec: [14 — Accessibility](14-accessibility.md).

## 3.7 Applying accent color

- **One accent per view.** Multiple accent colors for interactive elements in a single view is an anti-pattern, unless semantic colors are genuinely differentiating actions (e.g. a red Delete beside a blue Save).
- Accent color lives on **solid backing surfaces**, not directly on translucent glass foregrounds — see [06 — Materials](06-materials-liquid-glass.md) §4 on vibrancy.
- Tinted (secondary) buttons use the accent at 10–20% opacity as a fill, with the accent at full opacity as the label.

---

**Prev:** [02 — Typography](02-typography.md) · **Next:** [04 — Layout & Spacing](04-layout-spacing.md)
