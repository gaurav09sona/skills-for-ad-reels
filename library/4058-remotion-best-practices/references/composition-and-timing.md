# Composition and timing

## Contents

- Registering output
- Frame-driven motion
- `interpolate()`
- `spring()`
- `Sequence` and `Series`
- Determinism and responsive compositions

## Register output explicitly

Use `<Composition>` for video timelines and `<Still>` for standalone images. Keep IDs stable because CLI and server renderers address output by ID. Props must be serializable; add a Zod schema when props are user-editable.

```tsx
import {Composition, Still} from 'remotion';
import {StoreImage, Video} from './Video';

export const RemotionRoot = () => (
  <>
    <Composition
      id="LaunchVideo"
      component={Video}
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={30 * 12}
      defaultProps={{locale: 'en'}}
    />
    <Still
      id="StoreImage-IPhone65"
      component={StoreImage}
      width={1284}
      height={2778}
      defaultProps={{locale: 'en', platform: 'ios'}}
    />
  </>
);
```

Use `calculateMetadata()` when input props determine width, height, FPS, duration, output name, or defaults. Keep large datasets out of `defaultProps`; pass an ID or URL and resolve the data once in metadata when possible.

## Drive motion from frames

`useCurrentFrame()` returns a zero-based frame. Within a component that has a `from` timing prop or is wrapped by `<Sequence from={...}>`, the frame is relative to that component's start.

```tsx
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

export const FadeUp = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const progress = interpolate(frame, [0, 0.5 * fps], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return <div style={{opacity: progress, translate: `0 ${(1 - progress) * 24}px`}}>Title</div>;
};
```

Call `useCurrentFrame()` in the composition root and pass it as a prop only when a child must synchronize to the global timeline. Otherwise, embrace the relative frame so a scene remains portable.

## Use `interpolate()` deliberately

- Keep `inputRange` strictly increasing and the ranges the same length.
- Clamp both sides for finite entrances, exits, opacity, and scale unless continuation is intentional.
- Use multiple keyframes for hold sections, for example `[0, 15, 75, 90] -> [0, 1, 1, 0]`.
- Use `interpolateColors()` for color changes rather than hand-rolling channel math.
- On Remotion 4.0.490+, consider `output: 'perceptual-scale'` when visible area, rather than the CSS scale number, should change linearly.
- On Remotion 4.0.472+, strings for scale, translate, rotate, and transform origin can be interpolated when their units are compatible. Gate this on the installed version.

## Use `spring()` for physical motion

Always pass the composition FPS. Map the normal spring output to the required property with `interpolate()` when the target range is not 0 to 1.

```tsx
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

const frame = useCurrentFrame();
const {fps} = useVideoConfig();
const entrance = spring({
  frame,
  fps,
  durationInFrames: Math.round(0.7 * fps),
  config: {damping: 18, stiffness: 140, mass: 0.9},
});
const y = interpolate(entrance, [0, 1], [36, 0]);
```

- Increase damping or enable `overshootClamping` when bounce would cause clipping or feel inappropriate.
- Specify `durationInFrames` when scene timing must be predictable; otherwise use `measureSpring()` to plan around the natural duration.
- Use `delay`, `reverse`, `from`, and `to` instead of subtracting ad hoc frame offsets when those options express the intent.
- Tune while viewing the actual FPS; the same numeric frame count represents different time at different FPS values.

## Compose timelines with `Sequence` and `Series`

Use `<Sequence>` when start times are explicit, overlap is required, or a global overlay spans scenes. Use `<Series>` when scenes should follow one another and durations should define the total.

```tsx
import {Series, Sequence} from 'remotion';

export const Timeline = () => (
  <>
    <Series>
      <Series.Sequence durationInFrames={90}><Intro /></Series.Sequence>
      <Series.Sequence durationInFrames={150}><Demo /></Series.Sequence>
      <Series.Sequence durationInFrames={75}><CallToAction /></Series.Sequence>
    </Series>
    <Sequence from={30} durationInFrames={240} layout="none">
      <Watermark />
    </Sequence>
  </>
);
```

- The default layout is absolute fill. Use `layout="none"` only when the wrapper would break layout or a library such as React Three Fiber requires it.
- Give `<Sequence>` a finite `durationInFrames` when its children should unmount.
- Use `premountFor` when a heavy scene or media element benefits from mounting before it becomes visible. Confirm the installed version supports it.
- Use `trimBefore` on supported current versions when trimming a child's internal clock. On older versions, offset the content inside a wrapper explicitly.
- Derive totals from the same duration constants used by scenes; do not duplicate magic numbers across root, timeline, and audio.

## Preserve determinism

- Replace `Date.now()`, `performance.now()`, timers, and DOM animation state with frame math.
- Use Remotion's seeded `random(seed)` with a stable seed, or precompute deterministic data. Never call unseeded `Math.random()` during render.
- Keep frame render functions free of mutable module-global state.
- Avoid state that depends on which frame Chromium happened to render first; frames may render concurrently and out of order.

## Design for multiple aspect ratios

Treat each output ratio as a layout target, not a scaled copy. Read `width` and `height` from `useVideoConfig()`, derive named layout modes, and set explicit typography, spacing, crop, and safe-area rules for each mode. Render every target at representative text lengths before considering a responsive composition complete.
