---
name: ui-springs
description: Replace stiff duration-based animations with tuned, interruptible springs and keep spring settings consistent across the app. Use when the user mentions springs, physics, bouncy, natural motion, interruptible animation, animation feels robotic or stiff, or wants motion to feel like a native app.
---

# ui-springs

Springs feel physical because they keep velocity when interrupted. A duration-based tween restarts from zero when triggered again; a spring turns around from wherever it is, at whatever speed it had. Tune a few springs once, name them, and reuse them everywhere.

Read `ui-motion/references/motion-contract.md` section 4 before starting.

## Gather first

1. Read `design.md` → `motion.springs`. Missing → run /ui-profile.
2. The motion library: `motion` and `framer-motion` (`type: 'spring'`), `react-spring` (`config`), `react-native-reanimated` (`withSpring`), or plain CSS (which has no true springs; see section 6).
3. Kinetiq installed? Then its five shared springs (flick, snap, glide, drift, recoil) are the set; read their values in the installed source.

## 1. Find the candidates

```bash
grep -rnE "duration|transition=|animate\(|keyframes|tween|withTiming" \
  --include=*.tsx --include=*.jsx --include=*.ts --include=*.css src app components 2>/dev/null | head -80
```

| Convert to a spring | Keep a duration |
|---|---|
| Dragged or thrown elements | Color changes |
| Anything triggered again before it finishes (toggles, tabs, accordions) | Opacity-only fades |
| Layout changes (reorder, expand, shared layout) | Progress bars and spinners |
| Elements that follow another moving element | Skeleton shimmer |

## 2. Define the set once

One module, imported everywhere. Components never define their own numbers.

```ts
// lib/springs.ts
export const springs = {
  snappy:  { type: 'spring', stiffness: 500, damping: 40, mass: 1 },   // toggles, tabs, small shifts
  default: { type: 'spring', stiffness: 380, damping: 34, mass: 1 },   // cards, popovers, reorder
  soft:    { type: 'spring', stiffness: 260, damping: 30, mass: 1 },   // sheets, dialogs, page moves
  bouncy:  { type: 'spring', stiffness: 420, damping: 22, mass: 1 },   // playful confirmation, once per screen
} as const;
export type SpringName = keyof typeof springs;
```

Add the names to design.md `motion.springs` so verify reports and other skills refer to them.

## 3. Reading spring numbers

The damping ratio decides overshoot: `ζ = damping / (2 × √(stiffness × mass))`.

| Spring | ζ | Overshoot | Character |
|---|---|---|---|
| snappy 500 / 40 | 0.89 | 0.2% | Fast, no visible bounce |
| default 380 / 34 | 0.87 | 0.4% | Settles cleanly |
| soft 260 / 30 | 0.93 | under 0.1% | Unhurried, no bounce |
| bouncy 420 / 22 | 0.54 | 13% | Visible overshoot |

Overshoot is `e^(−ζπ / √(1 − ζ²))` of the travel. ζ of 1 or more never overshoots; ζ of 0.7 overshoots about 4.6 percent, and anything lower bounces visibly. Stiffness decides speed: the natural period is `2π × √(mass / stiffness)` seconds (about 0.32 s for default).

## 4. Tuning method

1. Start from default.
2. Too slow to arrive → raise stiffness by 60. Too much overshoot → raise damping by 4. Floaty → lower mass to 0.8.
3. Settle time stays under 600 ms for UI and under 800 ms for page-level moves. Set `restDelta: 0.5` and `restSpeed: 2` so it stops cleanly instead of crawling.
4. Overshoot above 4 percent of the travel only for bouncy, and bouncy at most once per screen.

Measure settle time instead of guessing:

```ts
const t0 = performance.now();
animate(el, { x: 240 }, { ...springs.default, onComplete: () => console.log('settled in', Math.round(performance.now() - t0), 'ms') });
```

## 5. Interruption and velocity

- **Interruption test:** trigger the animation, trigger the reverse at 50 percent, and confirm it turns around from the current position with no jump. Then click 5 times fast: the element never teleports.
- **Velocity hand-off:** when a drag releases into a spring, pass the release velocity so a flick keeps its speed into the settle.

```ts
onDragEnd={(_, info) => {
  const target = info.offset.y > 120 || info.velocity.y > 500 ? closedY : openY;
  animate(y, target, { ...springs.soft, velocity: info.velocity.y });
}}
```

## 6. CSS without a library

CSS has no spring timing, but `linear()` can approximate one for fixed-distance transitions. Generate the points from the spring, keep the duration at the measured settle time, and remember it is not interruptible with velocity. Use it for hover and state changes only; use a library for drags and layout.

## 7. Reduced motion

Under reduced motion, swap springs for an opacity crossfade of 150 ms or less, or an instant state change.

```ts
export function useSpring(name: SpringName) {
  const reduce = useReducedMotion();
  return reduce ? { duration: 0.15, ease: 'linear' } : springs[name];
}
```

## Traps

| Trap | Why it fails | Do instead |
|---|---|---|
| `stiffness: 100, damping: 10` copied from a demo | ζ 0.5: wobbles for over a second | The named set |
| Springs on color and opacity | Overshoot on opacity clips; color has no velocity | Durations for those |
| Each component with its own numbers | Motion feels random | Import one set |
| No velocity on release | Flicks stop dead then restart | Pass `velocity` |
| Bouncy everywhere | Playful turns into sloppy | Once per screen |
| No rest thresholds | Animations crawl for 2 s at sub-pixel speeds | `restDelta`, `restSpeed` |

## Must pass before done

1. No component defines spring numbers; all import the named set.
2. The interruption test passes on every converted element; settle times are measured and within limits.
3. /ui-verify passes on affected routes, including reduced motion.

## Hand off

- /ui-gestures for drags that release into springs.
- /ui-shared-layout and /ui-list-motion for layout springs.
- /ui-motion-perf if springs drop frames.

Worked example with the measured before and after, the changes and the code diff: `references/example.md`.
