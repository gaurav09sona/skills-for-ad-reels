# Media: audio, video, images, captions

## `<Img>`

For static images. Same `src` rules as React; use `staticFile()` for `/public` assets.

```tsx
import { Img, staticFile } from "remotion";

<Img src={staticFile("hero.jpg")} style={{ width: "100%" }} />
```

`<Img>` defers frame readiness until the image loads — safer than a raw `<img>` for renders.

## `<Video>` vs `<OffthreadVideo>`

```tsx
import { Video, OffthreadVideo, staticFile } from "remotion";

<OffthreadVideo src={staticFile("clip.mp4")} />
```

| | `<Video>` | `<OffthreadVideo>` |
|---|---|---|
| Studio playback | ✅ (uses native `<video>`) | ✅ |
| Render performance | Slow, RAM-heavy | Fast, low memory |
| Frame accuracy | Sometimes drifts | Exact |
| Use for | Quick preview | Production renders |

**Default to `<OffthreadVideo>`** unless you specifically need DOM `<video>` features.

Props you'll use:
- `startFrom={n}` — skip the first `n` frames of the source
- `endAt={n}` — stop after frame `n` of the source
- `volume={fn}` — function of `(frame) => volume` for ducking/fading
- `playbackRate={1.5}` — speed up / slow down
- `muted`

To place a clip starting at frame 30 of the composition, wrap in a `<Sequence>`:

```tsx
<Sequence from={30}>
  <OffthreadVideo src={staticFile("clip.mp4")} />
</Sequence>
```

## `<Audio>`

```tsx
import { Audio, staticFile } from "remotion";

<Audio src={staticFile("music.mp3")} volume={0.6} />
```

For fades, pass a function:

```tsx
<Audio
  src={staticFile("music.mp3")}
  volume={(frame) =>
    interpolate(frame, [0, 30, 270, 300], [0, 1, 1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  }
/>
```

Audio inside `<Sequence>` is automatically time-offset.

## Visualizing audio

`@remotion/media-utils` exposes `getAudioData` and `useAudioData` / `visualizeAudio` for waveforms and frequency bars (good for podcast clips, music videos).

```tsx
import { useAudioData, visualizeAudio } from "@remotion/media-utils";

const audioData = useAudioData(staticFile("music.mp3"));
if (!audioData) return null;

const bars = visualizeAudio({
  fps,
  frame,
  audioData,
  numberOfSamples: 16,
});
```

## Captions / subtitles

Use `@remotion/captions` for typed caption data and helpers, plus `@remotion/install-whisper-cpp` if you want to generate captions from audio locally.

Typical flow:
1. Run Whisper (or upload to a transcription API) → JSON of `{ start, end, text }`
2. Pass as props to a `<Captions>` composition
3. Render words token-by-token timed to frames:

```tsx
const visibleWords = words.filter(w => frame >= w.startFrame && frame < w.endFrame);
```

## Fonts

Use `@remotion/google-fonts`:

```tsx
import { loadFont } from "@remotion/google-fonts/Inter";
const { fontFamily } = loadFont();

<div style={{ fontFamily, fontWeight: 700 }}>Hello</div>
```

Or load local fonts via `@remotion/fonts` + `staticFile()`.

## Lottie / Rive / Three.js

- `@remotion/lottie` — wraps Lottie animations
- `@remotion/three` — render Three.js scenes (`<ThreeCanvas>` blocks frame readiness until rendered)
- `@remotion/skia` — Skia drawing surface
- `@remotion/shapes` — primitive SVG shapes with easing
