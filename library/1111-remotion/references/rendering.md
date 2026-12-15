# Rendering

## CLI

```bash
npx remotion render <CompositionId> [output] [flags]
```

Examples:

```bash
# Default H.264 MP4 from composition "MyVideo"
npx remotion render MyVideo

# Custom output path
npx remotion render MyVideo out/final.mp4

# Pass props
npx remotion render MyVideo out.mp4 --props='{"title":"Hello","userId":42}'

# Pass props from a JSON file
npx remotion render MyVideo out.mp4 --props=./props.json

# Render a subset of frames (good for previewing changes fast)
npx remotion render MyVideo out.mp4 --frames=0-60
npx remotion render MyVideo out.mp4 --frames=120         # single frame still

# Override fps / dimensions at render time
npx remotion render MyVideo out.mp4 --scale=2            # 2x resolution

# Faster rendering (more parallel workers, less safe headroom)
npx remotion render MyVideo out.mp4 --concurrency=8
```

### Useful flags

| Flag | What it does |
|---|---|
| `--codec=h264 \| h265 \| vp8 \| vp9 \| prores \| gif` | Output codec. `prores` for transparency / editing pipelines. |
| `--audio-codec=aac \| pcm-16` | Audio codec |
| `--crf=18` | Constant Rate Factor (lower = higher quality, 18-23 typical) |
| `--pixel-format=yuv420p` | Compatibility default; `yuva420p` for transparent video |
| `--image-format=jpeg \| png` | Internal frame format. PNG for transparency, JPEG for speed. |
| `--props='...'` or `--props=./file.json` | Input props for the composition |
| `--frames=0-60` | Frame range (inclusive) |
| `--scale=2` | Multiply output resolution |
| `--concurrency=N` | Parallel chrome workers (default: cores) |
| `--quality=N` | JPEG quality 1-100 (internal frames) |
| `--sequence` | Output PNG/JPEG sequence instead of video |
| `--still` | Render single frame as image |
| `--browser-executable=...` | Use a specific Chromium |
| `--log=verbose` | Diagnose render issues |

## Still images

```bash
npx remotion still <CompositionId> out.png --frame=30
```

Or programmatically with `renderStill` from `@remotion/renderer`.

## Programmatic (Node)

```ts
import { bundle } from "@remotion/bundler";
import { selectComposition, renderMedia } from "@remotion/renderer";
import path from "path";

const bundled = await bundle({
  entryPoint: path.resolve("./src/index.ts"),
  // webpackOverride is optional
});

const composition = await selectComposition({
  serveUrl: bundled,
  id: "MyVideo",
  inputProps: { title: "Hello" },
});

await renderMedia({
  composition,
  serveUrl: bundled,
  codec: "h264",
  outputLocation: "out/final.mp4",
  inputProps: { title: "Hello" },
  onProgress: ({ progress }) => console.log(`${(progress * 100).toFixed(1)}%`),
});
```

Use this for queue workers, server-rendered video, or per-user video generation.

## Lambda (distributed cloud rendering)

`@remotion/lambda` parallelizes frame rendering across many AWS Lambda functions — a 5-minute video can render in ~30 seconds.

Setup (one-time, per AWS account):

```bash
npx remotion lambda functions deploy
npx remotion lambda sites create src/index.ts --site-name=my-video
```

Trigger a render:

```bash
npx remotion lambda render https://remotionlambda-...s3.amazonaws.com/sites/my-video/index.html MyVideo \
  --props='{"title":"Hi"}'
```

Or programmatically with `renderMediaOnLambda` from `@remotion/lambda/client`.

Costs scale with concurrency × duration. Check `@remotion/lambda` docs for IAM policy and bucket setup.

## Audio-only

```bash
npx remotion render MyVideo out.mp3 --codec=mp3
# or
npx remotion render MyVideo out.wav --codec=wav
```

## GIF

```bash
npx remotion render MyVideo out.gif --codec=gif
```

GIFs are huge — keep them short, small, and low fps (12-15).

## Transparency

```bash
npx remotion render MyVideo out.mov --codec=prores --pixel-format=yuva444p10le
```

Or WebM:

```bash
npx remotion render MyVideo out.webm --codec=vp8 --pixel-format=yuva420p
```

The composition itself must have a transparent background (no opaque `AbsoluteFill` at the root).

## Speed tips

1. **Reduce internal image format quality** when previewing: `--image-format=jpeg --quality=70`.
2. **Render subsets** with `--frames=` while iterating.
3. **Use `<OffthreadVideo>` instead of `<Video>`** — non-blocking, much lower memory.
4. **Avoid heavy DOM during render.** Each frame re-runs the React tree headlessly. Move static computation outside components or memoize.
5. **Lambda for production.** Local renders are great for dev; Lambda is dramatically faster for shipping.
