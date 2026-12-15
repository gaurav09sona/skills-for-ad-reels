# Common patterns

## Typing animation

```tsx
import { useCurrentFrame, useVideoConfig } from "remotion";

const Typewriter: React.FC<{ text: string; startFrame?: number; cps?: number }> = ({
  text,
  startFrame = 0,
  cps = 20,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const charsPerFrame = cps / fps;
  const visibleChars = Math.max(0, Math.floor((frame - startFrame) * charsPerFrame));
  return <span>{text.slice(0, visibleChars)}</span>;
};
```

## Counting up

```tsx
const Counter: React.FC<{ to: number; durationInFrames: number }> = ({ to, durationInFrames }) => {
  const frame = useCurrentFrame();
  const value = Math.round(
    interpolate(frame, [0, durationInFrames], [0, to], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    })
  );
  return <span>{value.toLocaleString()}</span>;
};
```

## Lower-third (name tag)

```tsx
const LowerThird: React.FC<{ name: string; title: string }> = ({ name, title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const slide = spring({ frame, fps, durationInFrames: 20 });
  const fade = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });
  return (
    <div
      style={{
        position: "absolute",
        bottom: 80,
        left: 80,
        transform: `translateX(${(slide - 1) * 100}%)`,
        opacity: fade,
        background: "rgba(0,0,0,0.7)",
        color: "white",
        padding: "16px 32px",
        borderRadius: 8,
      }}
    >
      <div style={{ fontSize: 36, fontWeight: 700 }}>{name}</div>
      <div style={{ fontSize: 24, opacity: 0.8 }}>{title}</div>
    </div>
  );
};
```

## Data-driven sequence

A list of slides, each shown for its own duration:

```tsx
type Slide = { id: string; durationInFrames: number };

const Deck: React.FC<{ slides: Slide[] }> = ({ slides }) => (
  <Series>
    {slides.map((s) => (
      <Series.Sequence key={s.id} durationInFrames={s.durationInFrames}>
        <Slide id={s.id} />
      </Series.Sequence>
    ))}
  </Series>
);
```

Pair with `calculateMetadata` on the `<Composition>` to compute `durationInFrames = sum(slide durations)` from props.

## Parallax background

```tsx
const Parallax: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <div style={{ transform: `translateY(${frame * -0.3}px)` }}>
        <Img src={staticFile("bg-far.png")} />
      </div>
      <div style={{ transform: `translateY(${frame * -0.8}px)` }}>
        <Img src={staticFile("bg-mid.png")} />
      </div>
      <div style={{ transform: `translateY(${frame * -1.5}px)` }}>
        <Img src={staticFile("bg-near.png")} />
      </div>
    </AbsoluteFill>
  );
};
```

## Scene transitions

`@remotion/transitions` handles slide, fade, wipe, flip between sequences.

```tsx
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { slide } from "@remotion/transitions/slide";

<TransitionSeries>
  <TransitionSeries.Sequence durationInFrames={60}><Scene1 /></TransitionSeries.Sequence>
  <TransitionSeries.Transition presentation={slide()} timing={linearTiming({ durationInFrames: 30 })} />
  <TransitionSeries.Sequence durationInFrames={60}><Scene2 /></TransitionSeries.Sequence>
</TransitionSeries>
```

## Generative / data video (e.g., yearly recap)

1. Define `inputProps` schema with Zod
2. Compute `calculateMetadata` from data shape (one frame per row × scene length, etc.)
3. Build scene components that read slices of props
4. Render with `--props=user-123.json` per user

The same composition becomes a video factory — perfect for personalized Spotify-Wrapped-style outputs.

## Debugging a flickery render

| Symptom | Likely cause |
|---|---|
| Smooth in Studio, jittery in MP4 | CSS transition / non-frame-driven motion |
| Element appears late | `<Img>`/`<Video>` not loaded → unblocked `delayRender` |
| Different output between runs | Non-deterministic randomness or `Date.now()` |
| Black frames at start | First frames of `<OffthreadVideo>` not decoded — wrap in `<Sequence>` or use `startFrom` |
| Audio cuts off | Composition `durationInFrames` shorter than audio length |

## When to split into multiple compositions

- Different output dimensions (vertical TikTok vs landscape YouTube of the same content)
- Different durations for the same template
- Reusable scenes used in multiple parent videos

Compositions are cheap — register many.
