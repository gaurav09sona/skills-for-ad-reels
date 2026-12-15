# 13 — Platform Specifics

← [SKILL.md](../SKILL.md) · Images: [`assets/08-platforms/`](../assets/08-platforms/) (17 refs)

Reference: [`ios-lock-screen-*`](../assets/08-platforms/) · [`macos-tahoe-*`](../assets/08-platforms/) · [`ipados-sidebar-*`](../assets/08-platforms/) · [`watchos-rings-*`](../assets/08-platforms/).

---

## 13.1 iOS / iPadOS

| Property | iPhone | iPad |
|---|---|---|
| Base width (portrait) | 375pt logical | 768–1024pt+ |
| Side margins | 16pt (20pt text-heavy) | 20pt compact, 24–32pt regular |
| Nav bar | 44pt / 96pt with large title | 50pt, often with a sidebar instead |
| Tab bar | 49pt + 34pt inset | Often replaced by a sidebar |
| Sidebar | — | 320pt compact, 375pt regular |
| Touch target | 44 × 44pt | 44 × 44pt |
| Primary input | Touch | Touch + pointer + keyboard |

**iPad specifics:**
- Support multitasking: Split View, Slide Over, and windowed apps. The layout must survive arbitrary widths, not just three breakpoints.
- Pointer support: elements gain a subtle hover state and the cursor morphs to fit the target's shape.
- Keyboard shortcuts for every primary action.
- A sidebar replaces the tab bar at regular width; it collapses to a tab bar or a menu at compact width.

**Lock screen / home screen (iOS 26+):** clock is customizable and can adopt a Liquid Glass treatment that refracts the wallpaper behind it; icons support light, dark, tinted, and clear variants. See [`ios-lock-screen-01…04`](../assets/08-platforms/).

## 13.2 macOS

| Property | Value |
|---|---|
| Title bar | 28pt standard, 38pt with toolbar |
| Window content margins | 16–20pt |
| Grouped content | Edge-to-edge cells, 16pt internal padding |
| Default control height | 22–28pt (denser than iOS) |
| Base font size | 13pt body (not 17pt) |
| Minimum click target | 24 × 24pt (pointer precision permits less than 44pt) |
| Sidebar | Translucent, vibrancy-enabled, resizable |

**Key differences from iOS:**
- **Density is higher.** Directly scaling an iOS layout onto macOS produces something that looks like a blown-up phone app.
- **Hover states exist** and are expected — subtle background fills, not scale changes.
- **Right-click context menus** for secondary actions.
- **Window chrome** — traffic lights at top-left, resizable edges, full-screen behavior.
- Menu bar and Control Center adopt Liquid Glass in macOS 26 Tahoe, with a user preference to disable transparency ([`macos-tahoe-01…05`](../assets/08-platforms/)).

## 13.3 watchOS

| Property | Value |
|---|---|
| Layout | Single-column, full-width, vertically scrolling |
| Corner radius | Large — elements echo the display's rounded rectangle |
| Body text | 16pt equivalent; minimum 12pt |
| Touch target | 44pt equivalent height |
| Color | Dark backgrounds dominant (OLED); saturated accent per app |
| Interaction | Digital Crown scrolls, with detented haptic feedback |
| Glance duration | Design for a 2-second read. One piece of information per screen. |

**Activity rings** are the canonical watchOS graphic: three concentric conic-gradient rings, each sweeping clockwise from 12 o'clock, with the leading cap shadowed so overshoot past 100% reads as overlapping. Gradient per [03 — Color](03-color.md) §3.4. See [`watchos-rings-01…04`](../assets/08-platforms/).

## 13.4 visionOS

| Property | Value |
|---|---|
| Material | Glass is the default for *all* windows, not an accent |
| Depth | Real Z-axis; content sits at measured distances from the viewer |
| Targeting | Eye + pinch. Targets must be larger — 60pt equivalent minimum. |
| Hover | Elements get a specular highlight when gazed at |
| Shadows | Cast onto the real environment; soft and grounded |
| Typography | Slightly heavier weights — thin strokes disappear against varied real-world backdrops |
| Color | Avoid pure black (it reads as transparent) and pure white (it glares) |

Reference: [`assets/04-materials-glass/visionos-spatial-glass-01…04`](../assets/04-materials-glass/).

**Spatial rules:** content is placed relative to the user, not the room, unless deliberately anchored. Never move content abruptly in depth — Z-axis motion is the most vestibularly aggressive kind.

## 13.5 Web

The web has no native SF Pro, no native squircles, no native springs. Compensate:

| Gap | Compensation |
|---|---|
| Font | `-apple-system` first, Inter as fallback. See [02 — Typography](02-typography.md) §2.1. |
| Squircles | `border-radius` + ~10% extra radius, or an SVG `clip-path` superellipse |
| Springs | A velocity-aware spring library (Motion, react-spring). CSS transitions cannot be interrupted correctly. |
| Materials | `backdrop-filter: blur() saturate()`. Always ship an opaque fallback — support is imperfect and the effect is expensive. |
| Touch targets | Still 44px minimum on touch; 24px acceptable for pointer-only |
| Scroll | Do not hijack native scrolling. Momentum scrolling is a platform behavior users rely on. |
| Dark mode | `prefers-color-scheme`, with all colors defined as tokens |

Use [reference/tokens.css](../reference/tokens.css) as the starting variable set.

## 13.6 Print & static brand

Motion and material don't exist, so the load shifts entirely to type, space, and color.

- **Type scale ratios carry over**, but the base size changes — 10–11pt body for print, with the same relative hierarchy.
- **Tracking rules are unchanged** and matter more; print has no sub-pixel rendering to hide loose tracking.
- **Margins get more generous**, not less. Apple print work runs 15–20% of page width as margin.
- **Colors must be converted deliberately** — `#007AFF` has no clean CMYK equivalent. Specify a Pantone or a tested CMYK build rather than letting the RIP convert.
- **Depth via space, not shadow.** Drop shadows in print read as amateur.
- One image, one headline, enormous space. See [`assets/01-foundations/brand-hero-marketing-*`](../assets/01-foundations/).

## 13.7 Presentation / keynote

References: [`assets/11-motion-graphics/keynote-reveal-01…05`](../assets/11-motion-graphics/).

| Rule | Detail |
|---|---|
| One idea per slide | If a slide needs a second idea, it needs a second slide |
| Type is large | 40pt+ minimum; a body-copy-sized slide is a document, not a presentation |
| Words are few | Under ~12 words per slide is the Apple standard |
| Background | Solid black or a single subtle gradient. No templates, no logos on every slide. |
| Builds | Elements appear one at a time, fade + rise, 0.4s, ease-out |
| Transitions | Cut or dissolve only |
| Data | One chart per slide, animated per [12 — Motion Graphics](12-motion-graphics.md) §8 |

---

**Prev:** [12 — Motion Graphics](12-motion-graphics.md) · **Next:** [14 — Accessibility](14-accessibility.md)
