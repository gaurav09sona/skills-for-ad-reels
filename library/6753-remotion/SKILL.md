---
name: remotion
description: Create and render programmatic videos using React and Remotion. Use when building video compositions, motion graphics, animated text, charts, transitions, audio visualizations, subtitle tracks, dynamic overlays, or rendering MP4s from code.
---

# Remotion Video Development Guide

Remotion allows you to write videos programmatically using React, HTML, CSS, SVG, Canvas, and WebGL. Every animation in Remotion is a deterministic function of the current frame number (`frame`), ensuring pixel-perfect frame-by-frame rendering to MP4/WebM.

## Core Concepts & Mental Model

1. **Deterministic Function of Frame**:
   Never use `Date.now()`, `Math.random()` without a seed, CSS transitions, CSS `@keyframes` with `infinite`, or asynchronous timers (`setTimeout`, `setInterval`). Everything visible must compute deterministically from `useCurrentFrame()`.

2. **Frame-Based Timing**:
   All timings are in integer frames. Convert seconds to frames using `fps`:
   `durationInFrames = Math.round(durationInSeconds * fps);`

3. **Three Core Building Blocks**:
   - `<Composition>`: Declares a renderable video canvas with `id`, `component`, `durationInFrames`, `fps`, `width`, and `height`.
   - `<Sequence>`: Positions a sub-component at a specific starting frame (`from`) for a given duration (`durationInFrames`). Shifts child `useCurrentFrame()` so the child starts at frame 0.
   - `<Series>`: Chains child `<Series.Sequence>` components sequentially without needing to manually calculate `from` offsets.

---

## Project Structure

A standard Remotion project has the following layout:

```
src/
├── Root.tsx              # Declares all <Composition> and <Still> targets
├── index.ts              # Calls registerRoot(Root)
├── compositions/
│   ├── MainVideo.tsx     # Master timeline coordinating scenes
│   └── SceneA.tsx        # Individual scene component
├── components/
│   ├── TitleCard.tsx     # Reusable animated UI / graphics
│   └── Subtitles.tsx     # Dynamic captions
└── assets/               # Local fonts, audio, icons, images
```

### Root Entry Definition (`src/Root.tsx`)
```tsx
import { Composition } from 'remotion';
import { MainVideo } from './compositions/MainVideo';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="MainVideo"
        component={MainVideo}
        durationInFrames={30 * 15} // 15 seconds at 30 fps
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          title: "Programmatic Video with React",
          primaryColor: "#0070f3",
        }}
      />
      {/* 9:16 Vertical Reel variant */}
      <Composition
        id="VerticalReel"
        component={MainVideo}
        durationInFrames={30 * 15}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
```

---

## Animation Primitives

### 1. `interpolate()`
Maps the current frame number from an input range to an output property:
```tsx
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from 'remotion';

const frame = useCurrentFrame();
const { fps } = useVideoConfig();

// Fade-in and slide-up over the first 0.5s (15 frames at 30fps)
const opacity = interpolate(frame, [0, 15], [0, 1], {
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp',
});

const translateY = interpolate(frame, [0, 15], [50, 0], {
  easing: Easing.bezier(0.16, 1, 0.3, 1), // cubic-bezier smooth ease-out
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp',
});

return (
  <div style={{ opacity, transform: `translateY(${translateY}px)` }}>
    Animated Content
  </div>
);
```

### 2. `spring()` Physics-Based Motion
Natural, organic motion without manual cubic-bezier tuning:
```tsx
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';

const frame = useCurrentFrame();
const { fps } = useVideoConfig();

const scale = spring({
  frame,
  fps,
  config: {
    damping: 12,     // lower = more bounce, higher = stiff
    mass: 0.5,        // lighter = faster acceleration
    stiffness: 100,  // higher = snappier snap-to-target
  },
});
```

---

## Sequencing Scenes

### Using `<Series>` for Sequential Cuts
```tsx
import { Series } from 'remotion';
import { IntroScene } from './IntroScene';
import { HeroScene } from './HeroScene';
import { OutroScene } from './OutroScene';

export const MainVideo: React.FC = () => {
  return (
    <Series>
      <Series.Sequence durationInFrames={90}>
        <IntroScene />
      </Series.Sequence>
      <Series.Sequence durationInFrames={180}>
        <HeroScene />
      </Series.Sequence>
      <Series.Sequence durationInFrames={90}>
        <OutroScene />
      </Series.Sequence>
    </Series>
  );
};
```

### Using `<Sequence>` for Overlays & Audio Tracks
```tsx
import { Sequence, Audio, staticFile } from 'remotion';

export const MainVideo: React.FC = () => {
  return (
    <div style={{ flex: 1, backgroundColor: '#000', width: '100%', height: '100%' }}>
      {/* Background Music */}
      <Audio src={staticFile('music/bgm.mp3')} volume={(f) => interpolate(f, [0, 30], [0, 0.6], { extrapolateRight: 'clamp' })} />

      {/* Main Content */}
      <Sequence from={0} durationInFrames={300}>
        <VisualContent />
      </Sequence>

      {/* Persistent Lower-Third Banner starting at 1.5s */}
      <Sequence from={45} durationInFrames={150}>
        <LowerThird title="John Doe" subtitle="Lead Architect" />
      </Sequence>
    </div>
  );
};
```

---

## Assets, Fonts & Audio Handling

1. **Static Files**:
   Put assets in the `public/` directory and reference them via `staticFile('asset.png')`.
   Never use relative paths like `../assets/file.png` in `<Audio>` or `<Img>`.

2. **Web Fonts**:
   Load Google Fonts reliably with `@remotion/google-fonts`:
   ```tsx
   import { loadFont } from '@remotion/google-fonts/Inter';
   const { fontFamily } = loadFont();
   ```

3. **Subtitles & Captions**:
   Use `@remotion/captions` for word-by-word highlighted captions:
   ```tsx
   import { createTikTokStyleCaptions } from '@remotion/captions';
   ```

---

## CLI & Production Rendering

### Fast Preview in Browser Studio
```bash
npx remotion preview
```

### Render Final MP4
```bash
# Basic render
npx remotion render src/index.ts MainVideo out/video.mp4

# Render with dynamic JSON props
npx remotion render src/index.ts MainVideo out/video.mp4 --props='{"title":"Dynamic Video"}'

# High performance with hardware concurrency and codec options
npx remotion render src/index.ts MainVideo out/video.mp4 \
  --concurrency=8 \
  --codec=h264 \
  --crf=18 \
  --pixel-format=yuv420p
```

### Render Image Still
```bash
npx remotion still src/index.ts MainVideo out/poster.png --frame=45
```

---

## Hard Rules & Verification Checklist

- [ ] **Frame 0 Check**: Ensure component renders cleanly at `frame = 0` without flickering.
- [ ] **Clamp Extrapolations**: Always set `{ extrapolateRight: 'clamp', extrapolateLeft: 'clamp' }` on `interpolate` unless deliberate oscillation is desired.
- [ ] **No Async Timing**: No `requestAnimationFrame`, `setInterval`, or CSS animations with unbound delays.
- [ ] **Deterministic Random**: Always use `random("seed-string")` from `remotion` instead of `Math.random()`.
- [ ] **Audio Safety**: Include volume fade-out before the end of composition to prevent sharp clicks.
