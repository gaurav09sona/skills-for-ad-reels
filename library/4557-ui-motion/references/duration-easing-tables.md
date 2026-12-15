# Duration and easing tables across systems

Contents
1. Duration bands (cross-system summary)
2. Material Design 3 duration tokens
3. Material Design 3 easing tokens
4. IBM Carbon motion tokens
5. Apple platforms
6. CSS keyword easings and useful custom curves
7. Springs
8. Distance-based duration
9. Enter/exit pairing table
10. Motion token file (CSS + JSON) and framework mappings

---

## 1. Duration bands (cross-system summary)
| band              | ms       | what changes                                              | M3            | Carbon                 | NN/g guidance |
|-------------------|---------:|-----------------------------------------------------------|---------------|------------------------|---------------|
| micro             | 50–100   | ripple, checkbox tick, icon swap, color state             | short1–short2 | fast-01 (70), fast-02 (110) | ~100 ms "feels immediate" |
| small component   | 100–200  | switch, chip select, tooltip, tab indicator, hover        | short3–short4 | moderate-01 (150)      | — |
| medium container  | 200–300  | menu, dropdown, card expand, snackbar, FAB morph          | medium1–medium2 | moderate-02 (240)    | 200–300 ms for modal-scale changes |
| large / screen    | 300–500  | dialog, sheet, drawer, page transition, shared element    | medium3–long2 | slow-01 (400)          | 400 ms already "very slow"; 500 ms feels like a drag |
| background        | 500–700  | scrim/dimming, full-screen morph                          | long3–extraLong1 | slow-02 (700)       | only when nothing waits on it |

Rule of thumb: find the shortest duration that does not look jarring — animations are far more often too long than too short (NN/g).

## 2. Material Design 3 duration tokens
| token               | ms   | typical use |
|---------------------|-----:|-------------|
| `duration.short1`   | 50   | ripple spread, selection tick |
| `duration.short2`   | 100  | small element appear/disappear, icon state |
| `duration.short3`   | 150  | icon transitions, selection indicators |
| `duration.short4`   | 200  | tooltip appear, chip selection |
| `duration.medium1`  | 250  | FAB expand, card state change |
| `duration.medium2`  | 300  | dialog, bottom sheet, nav drawer (most common) |
| `duration.medium3`  | 350  | expanded component transitions |
| `duration.medium4`  | 400  | page-level panel transitions |
| `duration.long1`    | 450  | complex layout changes |
| `duration.long2`    | 500  | shared element enter |
| `duration.long3`    | 550  | shared element, large content |
| `duration.long4`    | 600  | full container morphs |
| `duration.extraLong1`| 700 | full-screen transitions only |
| `duration.extraLong2`| 800 | full-screen transitions only |
| `duration.extraLong3`| 900 | full-screen transitions only |
| `duration.extraLong4`| 1000| full-screen transitions only |

M3 rule of thumb: enter durations sit one band above the matching exit (dialog enter medium2 300 → exit short4 200).

## 3. Material Design 3 easing tokens
| token                          | cubic-bezier(x1, y1, x2, y2)   | direction      | use |
|--------------------------------|--------------------------------|----------------|-----|
| `easing.emphasized`            | (0.2, 0, 0, 1) *               | in place       | default for prominent transitions; ~80 % of distance in first 20 % of time |
| `easing.emphasized.decelerate` | (0.05, 0.7, 0.1, 1)            | enter          | element arriving on screen |
| `easing.emphasized.accelerate` | (0.3, 0, 0.8, 0.15)            | exit           | element leaving screen |
| `easing.standard`              | (0.2, 0, 0, 1)                 | in place       | simple state changes, utilitarian UI |
| `easing.standard.decelerate`   | (0, 0, 0, 1)                   | enter          | simple enter |
| `easing.standard.accelerate`   | (0.3, 0, 1, 1)                 | exit           | simple exit |
| `easing.linear`                | (0, 0, 1, 1)                   | loops          | spinners, progress only |
| `easing.legacy`                | (0.4, 0, 0.2, 1)               | in place       | Material 2 "fast-out-slow-in"; still widespread on the web |
| `easing.legacy.decelerate`     | (0, 0, 0.2, 1)                 | enter          | M2 "linear-out-slow-in" |
| `easing.legacy.accelerate`     | (0.4, 0, 1, 1)                 | exit           | M2 "fast-out-linear-in" |
\* The true M3 emphasized curve is a two-segment path; `cubic-bezier(0.2, 0, 0, 1)` is the documented CSS approximation.

M3 Expressive (2025+) moves component motion to spring-based `MotionScheme` specs (spatial vs effects): springs for position/size, near-critically-damped for opacity/color. The bezier tokens remain the specification when you need tweens.

## 4. IBM Carbon motion tokens
Two styles: **productive** (task UI, subtle, fast) and **expressive** (moments that deserve attention: page open, primary action, notifications).

| curve            | productive                        | expressive                        | use |
|------------------|-----------------------------------|-----------------------------------|-----|
| standard         | `cubic-bezier(0.2, 0, 0.38, 0.9)` | `cubic-bezier(0.4, 0.14, 0.3, 1)` | element visible before and after (expand tile, sort rows) |
| entrance         | `cubic-bezier(0, 0, 0.38, 0.9)`   | `cubic-bezier(0, 0, 0.3, 1)`      | element added to view (modal, toast, dropdown open) |
| exit             | `cubic-bezier(0.2, 0, 1, 0.9)`    | `cubic-bezier(0.4, 0.14, 1, 1)`   | element removed permanently; if it stays nearby (side panel) use standard instead |

| duration token         | ms  | use |
|------------------------|----:|-----|
| `duration-fast-01`     | 70  | micro-interactions: button, toggle |
| `duration-fast-02`     | 110 | micro-interactions: fade |
| `duration-moderate-01` | 150 | small expansion, short-distance movement |
| `duration-moderate-02` | 240 | expansion, system communication, toast |
| `duration-slow-01`     | 400 | large expansion, important system notifications |
| `duration-slow-02`     | 700 | background dimming |

Carbon's evaluation checklist: micro-interactions use ease-out on input and sit in a 90–120 ms window; if average users *notice* the motion often, minimize it.

## 5. Apple platforms
- Default UIKit/SwiftUI animations are ~0.2–0.35 s; `.default`/`.easeInOut` for UIKit curves, springs (`.spring(response:dampingFraction:)`) for most system motion since iOS 13+. Response 0.3–0.5 s and damping 0.7–1.0 approximate system feel.
- HIG: keep motion brief and precise; use it to convey status and provide feedback; never make it the only channel for essential information; honor Reduce Motion (`UIAccessibility.isReduceMotionEnabled`, SwiftUI `accessibilityReduceMotion`) by replacing zooms/slides with fades and disabling parallax/auto-play.
- CSS approximations: iOS-like ease-out `cubic-bezier(0.25, 0.46, 0.45, 0.94)`; light spring `cubic-bezier(0.5, 1.5, 0.5, -0.3)` (needs room to overshoot).

## 6. CSS keyword easings and useful custom curves
| keyword / name     | cubic-bezier             | verdict |
|--------------------|--------------------------|---------|
| `linear`           | (0, 0, 1, 1)             | loops only |
| `ease` (default)   | (0.25, 0.1, 0.25, 1)     | acceptable fallback; dated feel |
| `ease-in`          | (0.42, 0, 1, 1)          | exits only, slightly sluggish start |
| `ease-out`         | (0, 0, 0.58, 1)          | generic enter; softer than M3 decelerate |
| `ease-in-out`      | (0.42, 0, 0.58, 1)       | in-place moves; do not use for enter/exit |
| "swift out"        | (0.4, 0, 0.2, 1)         | M2 standard; good general web default |
| "sharp"            | (0.4, 0, 0.6, 1)         | quick in-place toggles |
| overshoot          | (0.68, -0.55, 0.27, 1.55)| one-off success feedback only |
| anticipate         | (0.36, 0, 0.66, -0.56)   | rarely; playful exits |

Enter with a decelerating curve; exit with an accelerating curve; in-place with a symmetric one. Never the same curve in both directions.

## 7. Springs
| parameter (SwiftUI / Framer style) | tactile confirm | drawer / sheet | avoid |
|-------------------------------------|-----------------|----------------|-------|
| response / duration                 | 0.3–0.4 s       | 0.4–0.5 s      | > 0.6 s |
| damping fraction                    | 0.6–0.75 (1 overshoot) | 0.8–1.0 (no bounce) | < 0.5 |
| stiffness (Framer)                  | 300–500         | 150–250        | — |
Use springs for spatial changes driven by gestures (they can absorb release velocity) and for a single success beat; never for opacity, hover, or exits.

## 8. Distance-based duration
Duration should grow with distance but sub-linearly (Carbon "non-linear duration scale"). A practical formula for tweens:

`duration_ms = clamp(base + k × sqrt(distance_px), min, max)` with base 120, k 12, min 150, max 450.

| distance (px) | formula → ms | practical band |
|--------------:|-------------:|----------------|
| 24            | 179 → 180    | 150–200 |
| 100           | 240          | 200–250 |
| 300           | 328          | 300–350 |
| 800 (full screen) | 459 → 450 | 350–450 |

For scale changes use the size delta in px of the larger dimension. Elements moving *and* resizing take the larger of the two.

## 9. Enter/exit pairing table
| component            | enter (ms / curve)              | exit (ms / curve)               | notes |
|----------------------|---------------------------------|---------------------------------|-------|
| tooltip              | 150 decelerate (delay 300–500)  | 75–100 accelerate/fade          | no movement > 4 px |
| menu / dropdown      | 200 decelerate, scale .95→1 + fade | 150 accelerate fade          | origin at trigger |
| snackbar / toast     | 240 decelerate, translateY 16→0 | 150–200 accelerate              | auto-dismiss 4–10 s |
| dialog               | 300 decelerate, scale .92→1 + fade; scrim 300 | 200 accelerate; scrim 250 | focus trap starts immediately |
| bottom sheet         | 300–400 decelerate, translateY 100 %→0 | 250 accelerate            | drag follows finger; release spring |
| side drawer          | 250–300 decelerate               | 200 standard (stays nearby)     | Carbon exception |
| page (forward)       | 300–400 emphasized, translateX 30 px + fade | reverse on back        | shared element 400–500 |
| list item stagger    | 200 decelerate each, +30 ms stagger | 150 fade (no stagger)        | cap 8 items |

## 10. Motion token file (CSS + JSON) and framework mappings
```css
:root {
  --duration-instant: 50ms;  --duration-fast: 100ms;  --duration-quick: 150ms;
  --duration-base: 200ms;    --duration-moderate: 300ms; --duration-slow: 400ms; --duration-slower: 500ms;
  --ease-standard:   cubic-bezier(0.2, 0, 0, 1);
  --ease-decelerate: cubic-bezier(0.05, 0.7, 0.1, 1);
  --ease-accelerate: cubic-bezier(0.3, 0, 0.8, 0.15);
  --ease-emphasized: cubic-bezier(0.2, 0, 0, 1);
  --ease-linear: linear;
  /* composites */
  --motion-enter: var(--duration-moderate) var(--ease-decelerate);
  --motion-exit:  var(--duration-base) var(--ease-accelerate);
  --motion-hover: var(--duration-fast) var(--ease-standard);
}
.menu[data-state="open"]   { transition: opacity var(--motion-enter), transform var(--motion-enter); }
.menu[data-state="closed"] { transition: opacity var(--motion-exit),  transform var(--motion-exit); }
@media (prefers-reduced-motion: reduce) {
  :root { --motion-enter: 150ms linear; --motion-exit: 100ms linear; }
  .menu { transform: none !important; }
}
```

```json
{
  "duration": { "fast": { "$value": "100ms", "$type": "duration" },
                "base": { "$value": "200ms", "$type": "duration" },
                "moderate": { "$value": "300ms", "$type": "duration" } },
  "easing":   { "decelerate": { "$value": [0.05, 0.7, 0.1, 1], "$type": "cubicBezier" },
                "accelerate": { "$value": [0.3, 0, 0.8, 0.15], "$type": "cubicBezier" },
                "standard":   { "$value": [0.2, 0, 0, 1], "$type": "cubicBezier" } },
  "motion":   { "enter": { "$value": { "duration": "{duration.moderate}", "timingFunction": "{easing.decelerate}" }, "$type": "transition" } }
}
```

Framework mapping
| token            | Tailwind v4                          | Framer Motion                         | Compose (M3)                          | SwiftUI |
|------------------|--------------------------------------|---------------------------------------|---------------------------------------|---------|
| duration.fast    | `duration-100`                       | `transition={{ duration: 0.1 }}`      | `MotionTokens.DurationShort2`         | `.animation(.easeOut(duration: 0.1))` |
| duration.moderate| `duration-300`                       | `duration: 0.3`                       | `DurationMedium2`                     | `duration: 0.3` |
| ease.decelerate  | `ease-[cubic-bezier(0.05,0.7,0.1,1)]`| `ease: [0.05, 0.7, 0.1, 1]`           | `EasingEmphasizedDecelerateCubicBezier` | `.timingCurve(0.05, 0.7, 0.1, 1)` |
| ease.accelerate  | `ease-[cubic-bezier(0.3,0,0.8,0.15)]`| `ease: [0.3, 0, 0.8, 0.15]`           | `EasingEmphasizedAccelerateCubicBezier` | `.timingCurve(0.3, 0, 0.8, 0.15)` |
| reduced motion   | `motion-reduce:transition-none`      | `useReducedMotion()`                  | `LocalAccessibilityManager` / system setting | `accessibilityReduceMotion` |
