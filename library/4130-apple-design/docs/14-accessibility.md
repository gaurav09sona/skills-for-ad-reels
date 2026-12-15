# 14 — Accessibility & Adaptive Preferences

← [SKILL.md](../SKILL.md) · Images: [`assets/03-color/`](../assets/03-color/), [`assets/04-materials-glass/control-center-glass-*`](../assets/04-materials-glass/)

Accessibility is not a mode. A system responds to **independent** user preferences, each with its own specific adaptation.

---

## 14.1 The three motion/visual preferences

### `prefers-reduced-motion: reduce`
Means "replace positional motion with cross-fades," **not** "remove all motion."

| Replace | With |
|---|---|
| Slides, pushes | Opacity cross-fade, 150–200ms |
| Springs with bounce | Critically damped (1.0), or instant |
| Parallax, 3D tilt, oscillation, auto-playing loops | Removed entirely |
| Large repositioning | Fade out during travel, fade in when settled |
| Scale/zoom transitions | Cross-fade |
| Keep unchanged | Opacity transitions, color transitions — these do not trigger vestibular responses |

For motion graphics: ship a static poster frame or a slow cross-fade-only alternative cut.

### `prefers-reduced-transparency: reduce`
- Materials become substantially more opaque: background fill to 80–100%.
- Blur is reduced dramatically or removed entirely.
- Legibility and stability take priority over the glass aesthetic.
- The layout must not shift — only the surface treatment changes.

See the reduce-transparency comparison in [`assets/04-materials-glass/control-center-glass-04`](../assets/04-materials-glass/) and [`assets/08-platforms/macos-tahoe-03`](../assets/08-platforms/).

### `prefers-contrast: more`
- Surfaces move toward near-solid backgrounds.
- Soft blurred-edge separation is replaced by clearly defined, higher-contrast **borders**.
- Separator opacity increases; hairlines become full-contrast lines.
- Secondary text opacity rises from 60% toward 80%.

## 14.2 Implementation

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 150ms !important;
    transition-property: opacity, color, background-color !important;
    scroll-behavior: auto !important;
  }
}

@media (prefers-reduced-transparency: reduce) {
  .material { backdrop-filter: none; background: var(--bg-elevated); }
}

@media (prefers-contrast: more) {
  :root {
    --text-secondary-opacity: 0.8;
    --separator-opacity: 0.6;
  }
  .card, .sheet, .popover { border: 1px solid var(--separator); }
}
```

Detect the same preferences in native and motion-graphics contexts and branch accordingly — a web-embedded video must check the media query before autoplaying.

## 14.3 Color and contrast requirements

| Element | Minimum ratio |
|---|---|
| Primary text on primary background | 7:1 |
| Secondary text | 4.5:1 |
| Large text (18pt bold / 24pt regular+) | 3:1 |
| Interactive element boundary | 3:1 vs adjacent background |
| Icon conveying meaning | 3:1 |

**Verify against the worst case.** Text over a translucent material must pass over the darkest *and* lightest content that can appear behind it, not over the design mock's convenient backdrop.

## 14.4 Never color alone

Every state communicated by color must have a second, non-color signal:

| State | Color | Second signal |
|---|---|---|
| Selected | Accent | Checkmark, filled icon variant, position |
| Error | Red | Icon, message text, shake |
| Success | Green | Checkmark, confirming text |
| Disabled | Reduced opacity | Non-interactive cursor, removed from tab order |
| Required field | — | Explicit label text, not a red asterisk alone |

Confirm against protanopia, deuteranopia, and tritanopia simulations. The system semantic palette was designed with this in mind, but custom data-viz palettes must be checked.

## 14.5 Dynamic Type & text scaling

- Every text style scales with the user's preference, up to the maximum accessibility size.
- **Layouts reflow, never clip.** Horizontal label/value rows become vertical stacks at large sizes.
- Icons scale with adjacent text.
- Containers grow; they do not truncate. Truncation is acceptable only for genuinely unbounded user content (a long filename), and then with the full value available another way.
- Test at both minimum and maximum. If either breaks, the layout is wrong.

## 14.6 Touch, pointer & focus

| Requirement | Spec |
|---|---|
| Touch target | 44 × 44pt minimum (24pt acceptable for pointer-only contexts) |
| Spacing between targets | 4pt minimum, 8pt preferred |
| Focus indicator | Clearly visible, 3:1 contrast, never removed. A 2pt accent ring offset 2pt from the element. |
| Tab order | Follows visual reading order |
| Keyboard | Every action reachable without a pointer |
| Gesture alternatives | Every gesture-only action has a button/menu equivalent — swipe-to-delete also needs a delete button somewhere |

## 14.7 Screen reader & semantics

- Every interactive element has an accessible label describing its **action**, not its appearance ("Delete message," not "trash icon").
- Decorative images are hidden from assistive tech.
- State changes are announced (a toggle switching, an error appearing, content loading).
- Headings form a correct hierarchy for navigation.
- Live regions announce asynchronous changes without stealing focus.

## 14.8 Motion sensitivity beyond the media query

Even with motion allowed, avoid:
- Large-area movement filling more than ~25% of the viewport
- Rapid flashing (>3 flashes per second is a seizure risk — hard rule, not a preference)
- Continuous background animation behind text being read
- Z-axis/depth motion, which is the most vestibularly aggressive
- Autoplaying video with motion, without a pause control

---

**Prev:** [13 — Platforms](13-platforms.md) · **Next:** [15 — Anti-Patterns](15-anti-patterns.md)
