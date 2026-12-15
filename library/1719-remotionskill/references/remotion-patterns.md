# Remotion Patterns Reference

Use current Remotion documentation to verify APIs. These patterns focus on structure and intent.

## 1. Local scene timing

Keep scene timing local:

```tsx
import {Sequence, useCurrentFrame} from "remotion";

const Scene: React.FC = () => {
  const frame = useCurrentFrame();
  // frame begins at 0 inside a Sequence
  return null;
};

export const Film: React.FC = () => {
  return (
    <>
      <Sequence from={0} durationInFrames={90}>
        <Scene />
      </Sequence>
    </>
  );
};
```

This is easier to reason about than subtracting global offsets throughout a scene.

## 2. Controlled interpolation

```tsx
import {Easing, interpolate, useCurrentFrame} from "remotion";

const frame = useCurrentFrame();

const progress = interpolate(frame, [0, 16], [0, 1], {
  easing: Easing.bezier(0.22, 1, 0.36, 1),
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});
```

Name progress values by intent when reused:

```tsx
const headlineEnter = ...
const interfaceReveal = ...
const exitProgress = ...
```

Avoid ambiguous names such as `x`, `a`, or `anim1`.

## 3. Separate entrance and exit

```tsx
const enter = interpolate(frame, [0, 14], [0, 1], {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});

const exit = interpolate(frame, [duration - 12, duration], [0, 1], {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});

const opacity = enter * (1 - exit);
```

This makes scene behavior explicit.

## 4. Semantic text reveal

Prefer phrase-level reveals:

```tsx
const phrases = [
  {text: "From scattered work", start: 0},
  {text: "to one clear system.", start: 12},
];
```

Avoid mapping every character to a spring by default.

## 5. Reusable frame component

```tsx
type FrameProps = {
  children: React.ReactNode;
  background?: string;
};

export const Frame: React.FC<FrameProps> = ({
  children,
  background = COLORS.background,
}) => {
  return (
    <AbsoluteFill
      style={{
        background,
        color: COLORS.foreground,
        padding: `${SPACE.frameY}px ${SPACE.frameX}px`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
```

## 6. Motion tokens

```ts
export const ease = {
  out: Easing.bezier(0.22, 1, 0.36, 1),
  in: Easing.bezier(0.55, 0, 1, 0.45),
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
};
```

Keep the palette small.

## 7. Stagger helper

```ts
export const staggerFrame = (
  index: number,
  start: number,
  interval: number,
) => start + index * interval;
```

Keep timing visible where possible.

## 8. Shared-element planning

A shared-element transition is often easiest when both scenes are coordinated by a parent component
that owns the element’s frame-based geometry.

Do not duplicate two unrelated objects and hope a fade looks like continuity. Animate one conceptual
object through the transition.

## 9. Dynamic metadata

Use dynamic composition metadata when props determine:

- duration;
- aspect ratio;
- fps;
- output name;
- fetched content;
- narration length.

Keep returned values serializable and verify current API behavior.

## 10. Media

- Put local assets in `public/`.
- Reference them through `staticFile()`.
- Inspect source dimensions.
- Crop intentionally.
- Use the current Remotion-recommended media component.
- Confirm whether the asset must delay rendering.
- Avoid unnecessary autoplay assumptions.

## 11. Fonts

Centralize font loading:

```txt
src/design/fonts.ts
```

Export font-family names or loaded font objects from one place. Do not load the same font in several
scene files.

## 12. Deterministic randomness

When procedural variation is needed, use a deterministic seeded method. The same frame and props must
produce the same pixels.

## 13. Effects

Prefer native CSS, SVG, Canvas, or WebGL based on the effect.

Use:

- CSS for layout, masks, filters, transforms, and standard graphic effects;
- SVG for precise vector geometry, paths, strokes, and morph-like work;
- Canvas for many particles or pixel operations;
- WebGL/Three for actual spatial scenes.

Do not use Three.js for a flat card animation.

## 14. Performance

- avoid enormous blurred layers;
- avoid rendering invisible complex trees;
- memoize expensive deterministic calculations where useful;
- reduce source asset dimensions;
- reuse components;
- test render speed after adding WebGL or heavy filters;
- do not optimize prematurely at the cost of clarity.

## 15. Project checks

Before final render:

- TypeScript passes.
- The composition appears in Studio.
- No missing assets.
- No font warnings.
- No console errors.
- No off-screen essential content.
- No content after the declared duration.
- Audio length is intentional.
- All package versions are compatible.
