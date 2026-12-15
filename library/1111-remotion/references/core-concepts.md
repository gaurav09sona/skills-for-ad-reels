# Core concepts

## Composition

A Composition pairs a React component with video metadata. Register it in `src/Root.tsx`:

```tsx
import { Composition } from "remotion";
import { MyVideo } from "./MyVideo";

export const RemotionRoot = () => (
  <>
    <Composition
      id="MyVideo"
      component={MyVideo}
      durationInFrames={150}     // total frames
      fps={30}                    // frames per second
      width={1920}
      height={1080}
      defaultProps={{ title: "Hello" }}
    />
  </>
);
```

`id` is what you pass to `npx remotion render <id>`. Defaults props are merged with `--props` overrides at render time.

For variable-length videos driven by props, use `calculateMetadata`:

```tsx
<Composition
  id="MyVideo"
  component={MyVideo}
  calculateMetadata={async ({ props }) => ({
    durationInFrames: props.items.length * 60,
    fps: 30,
    width: 1920,
    height: 1080,
  })}
  defaultProps={{ items: [] }}
/>
```

## Hooks

```tsx
import { useCurrentFrame, useVideoConfig } from "remotion";

const frame = useCurrentFrame();                    // current frame, integer
const { fps, durationInFrames, width, height } = useVideoConfig();
```

These are the only "time" you ever read. Everything else is derived.

## AbsoluteFill

Convenience wrapper for `position: absolute; inset: 0; display: flex;` — the most common root for compositions and scenes.

```tsx
import { AbsoluteFill } from "remotion";

<AbsoluteFill style={{ backgroundColor: "white", justifyContent: "center", alignItems: "center" }}>
  <h1>Hello</h1>
</AbsoluteFill>
```

Stack scenes by nesting `<AbsoluteFill>` — later siblings render on top.

## Sequence

Time-slice the timeline. Children only mount during `[from, from + durationInFrames)`, and inside the child, `useCurrentFrame()` is **relative to `from`** (starts at 0).

```tsx
import { Sequence } from "remotion";

<>
  <Sequence durationInFrames={60}>
    <Intro />                       {/* frames 0-59 */}
  </Sequence>
  <Sequence from={60} durationInFrames={90}>
    <MainContent />                 {/* frames 60-149, sees its own frame 0-89 */}
  </Sequence>
</>
```

Props:
- `from` — start frame (default 0)
- `durationInFrames` — length (default `Infinity`)
- `layout="none"` — don't render an `AbsoluteFill` wrapper, useful when stacking audio or non-visual sequences

## Series

`<Series>` is sequential concatenation — each child plays after the previous finishes. No need to compute cumulative `from` values.

```tsx
import { Series } from "remotion";

<Series>
  <Series.Sequence durationInFrames={60}><Scene1 /></Series.Sequence>
  <Series.Sequence durationInFrames={90}><Scene2 /></Series.Sequence>
  <Series.Sequence durationInFrames={45}><Scene3 /></Series.Sequence>
</Series>
```

## Loop

```tsx
import { Loop } from "remotion";

<Loop durationInFrames={30} times={5}>
  <BlinkingDot />
</Loop>
```

## delayRender / continueRender

Block the renderer until async work finishes. Each call returns a handle; the render won't advance past a frame until every handle is continued (or cancelled).

```tsx
import { delayRender, continueRender } from "remotion";
import { useEffect, useState } from "react";

const [data, setData] = useState(null);
const [handle] = useState(() => delayRender("fetch user data"));

useEffect(() => {
  fetch("/api/data")
    .then(r => r.json())
    .then(d => { setData(d); continueRender(handle); })
    .catch(e => { cancelRender(e); });
}, []);
```

Prefer fetching outside compositions when possible (build-time, or `calculateMetadata`).

## Static files

Files in `/public` are served at the root. Reference them via `staticFile()`:

```tsx
import { Img, staticFile } from "remotion";

<Img src={staticFile("logo.png")} />
```

This works in both Studio and rendered output.

## File conventions

```
my-video/
├── public/                  # static assets (Img/Audio/Video src)
├── src/
│   ├── Root.tsx             # registers all Compositions
│   ├── index.ts             # bootstraps Remotion with <RemotionRoot />
│   └── MyVideo.tsx          # composition components
├── remotion.config.ts       # build/render defaults (codec, image format, etc.)
├── package.json
└── tsconfig.json
```
