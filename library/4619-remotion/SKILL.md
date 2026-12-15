---
name: remotion
description: Make videos programmatically in React with Remotion (v4) — compositions, animation hooks, and the render CLI. Use when the task involves Remotion, generating an MP4/GIF/WebM from code, data-driven video, or rendering React to video on macOS.
---

# Remotion (programmatic video in React, v4)

## Scaffold & run
```bash
npx create-video@latest            # pick a template (Hello World, Blank, …) → cd in
npm i                              # if not auto-installed
npx remotion studio                # live preview/editor at localhost:3000
npx remotion compositions          # list composition ids in the project
```

## Project shape
`src/Root.tsx` registers compositions; each `<Composition>` declares id + dimensions +
timing + the React component.
```tsx
import {Composition} from 'remotion';
export const RemotionRoot = () => (
  <Composition id="Main" component={Main}
    durationInFrames={150} fps={30} width={1920} height={1080}
    defaultProps={{title: 'Hi'}} />
);
// registerRoot(RemotionRoot) in src/index.ts
```
Animate from the frame number (everything is a pure function of `frame`):
```tsx
import {useCurrentFrame, useVideoConfig, interpolate, spring, AbsoluteFill, Sequence} from 'remotion';
const frame = useCurrentFrame();
const {fps, durationInFrames, width} = useVideoConfig();
const opacity = interpolate(frame, [0, 30], [0, 1], {extrapolateRight: 'clamp'});
const scale = spring({frame, fps, config: {damping: 200}});
// <AbsoluteFill> full-screen layer; <Sequence from={30} durationInFrames={60}> time-shift children
// media: <Audio src={staticFile('a.mp3')}/>, <Img>, <OffthreadVideo> (prefer for rendering)
// long async work: delayRender()/continueRender(); fonts: @remotion/google-fonts
```

## Render (CLI) — outputs MP4/WebM/GIF/PNG-sequence
```bash
npx remotion render Main out/video.mp4              # entry auto-detected; or: render src/index.ts Main out.mp4
npx remotion render Main out.mp4 --props='{"title":"Hello"}'   # or --props=props.json
npx remotion render Main out.mp4 --frames=0-90       # subrange;  --codec=h264|h265|vp8|vp9|gif|prores
npx remotion render Main out.mp4 --concurrency=4 --scale=2 --image-format=jpeg --crf=18
npx remotion still Main out.png --frame=30           # single frame
npx remotion lambda render <serveUrl> Main           # cloud render (after `npx remotion lambda` setup)
```
Rendering bundles a headless Chrome (Chrome Headless Shell, auto-downloaded the first
time). Use `--gl=angle` if a render hits GPU issues; `--log=verbose` to debug.

## Programmatic render (Node, @remotion/renderer)
```ts
import {bundle} from '@remotion/bundler';
import {selectComposition, renderMedia} from '@remotion/renderer';
const serveUrl = await bundle({entryPoint: './src/index.ts'});
const comp = await selectComposition({serveUrl, id: 'Main', inputProps});
await renderMedia({serveUrl, composition: comp, codec: 'h264', outputLocation: 'out.mp4', inputProps});
```

## Gotchas
- Timing is `fps` × `durationInFrames` (e.g. 30fps × 150 = 5s). Set both on the Composition.
- Animations must be deterministic functions of `frame` (no `Date.now`/`Math.random` at
  render — use `random()` from `remotion`). Audio must be `<Audio>` (not HTML `<audio>`).
  Use `staticFile()` for assets in `public/`. Prefer `<OffthreadVideo>` over `<Video>`.
- **Lockstep versions:** keep every `@remotion/*` package on the same version.
- **Transparency:** `--codec=vp8|vp9|prores` + `--pixel-format=yuva420p` + `--image-format=png`.
- **WebGL/Three.js renders** on macOS: add `--gl=angle` (`npx remotion gpu` shows the backend).
- Prefetch the render browser: `npx remotion browser ensure` (else it downloads on first render).

## MCP plugin?
The **official** `@remotion/mcp` is a **docs-search** server only (helps the agent
understand Remotion APIs); it does NOT render. Add it for doc lookups; render via the
CLI / `@remotion/renderer` above.
```json
"mcp_servers": { "remotion-docs": { "command": "npx", "args": ["@remotion/mcp@latest"] } }
```
