# Animation

All animation in Remotion comes from one rule: **the output is a function of `frame`.**

## interpolate

Linear mapping from an input range to an output range.

```tsx
import { interpolate, useCurrentFrame } from "remotion";

const frame = useCurrentFrame();

// Fade in over frames 0-30
const opacity = interpolate(frame, [0, 30], [0, 1], {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});
```

**Always clamp.** Without `clamp`, values extend linearly past the input range — opacity goes above 1, scale goes negative. Clamping is what you want 95% of the time.

Multi-segment interpolation:

```tsx
// 0→30: fade in. 30→90: hold. 90→120: fade out.
const opacity = interpolate(
  frame,
  [0, 30, 90, 120],
  [0, 1, 1, 0],
  { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
);
```

Easing:

```tsx
import { interpolate, Easing } from "remotion";

const x = interpolate(frame, [0, 60], [0, 1920], {
  easing: Easing.bezier(0.16, 1, 0.3, 1),  // ease-out expo
  extrapolateRight: "clamp",
});
```

Common easings: `Easing.linear`, `Easing.ease`, `Easing.inOut(Easing.cubic)`, `Easing.bezier(...)`, `Easing.out(Easing.exp)`.

## spring

Physics-based motion. Best for "natural" entrances — bouncing in, popping up, etc.

```tsx
import { spring, useCurrentFrame, useVideoConfig } from "remotion";

const frame = useCurrentFrame();
const { fps } = useVideoConfig();

const scale = spring({
  frame,
  fps,
  from: 0,
  to: 1,
  config: { damping: 12, mass: 1, stiffness: 120 },
});
```

Defaults overshoot slightly (cute bounce). To kill the bounce, raise `damping` or use `overshootClamping: true`.

Spring durations are emergent — use `durationInFrames` on the spring call to force completion in a window:

```tsx
const v = spring({ frame, fps, durationInFrames: 30 });
```

## When to use which

| Want | Use |
|---|---|
| Predictable timing, simple fade/move | `interpolate` |
| Natural pop-in, elastic feel | `spring` |
| Constant velocity | `interpolate` with `Easing.linear` |
| Bezier curve from design tool | `interpolate` with `Easing.bezier(...)` |

## Staggering

Multiple elements entering with offset delays:

```tsx
items.map((item, i) => {
  const delay = i * 6;  // 6-frame stagger
  const opacity = interpolate(frame, [delay, delay + 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return <div key={item.id} style={{ opacity }}>{item.label}</div>;
});
```

## Frame-to-seconds helpers

```tsx
const seconds = frame / fps;
const startFrame = Math.round(2.5 * fps);  // 2.5 seconds in
```

Always round when converting seconds → frames to avoid subpixel issues.

## Tricks

**Random but deterministic.** Use `random()` from Remotion (seeded), never `Math.random()`:

```tsx
import { random } from "remotion";
const jitter = random(`particle-${i}`) * 10 - 5;
```

**Frame-locked CSS variables.** You can set CSS custom properties from frame values and use them in nested rules — but the rule still applies: the value must be deterministic per frame.

**Camera shake.** Sum of seeded random noise around `(0,0)`:

```tsx
const intensity = interpolate(frame, [0, 10, 20], [0, 8, 0], { extrapolateRight: "clamp" });
const x = (random(`shake-x-${Math.floor(frame / 2)}`) - 0.5) * intensity;
const y = (random(`shake-y-${Math.floor(frame / 2)}`) - 0.5) * intensity;
```
