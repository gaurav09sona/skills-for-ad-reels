# Rendering and Lambda

## Contents

- Local CLI rendering
- Node `renderStill()`
- Reusing bundles and browser instances
- Lambda still and video rendering
- Production guardrails

## Use explicit local commands

Render a still:

```bash
npx remotion still StoreImage-IPhone65 out/ios-65-en.png --props='{"locale":"en","platform":"ios"}' --image-format=png
```

Render a video or frame range:

```bash
npx remotion render LaunchVideo out/launch.mp4 --frames=0-89 --props='{"locale":"en"}'
```

Use the project's package manager and scripts when available. Do not rely on an interactive composition picker in automation. Keep production outputs out of source directories unless the repository already tracks them.

## Follow the Node still-render pipeline

Bundle once, resolve the exact composition with the same `inputProps`, then render. `selectComposition()` evaluates `calculateMetadata()` and returns the effective dimensions and props.

```ts
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const inputProps = {locale: 'en', platform: 'ios'};
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const composition = await selectComposition({
  serveUrl,
  id: 'StoreImage-IPhone65',
  inputProps,
});

await renderStill({
  serveUrl,
  composition,
  inputProps,
  output: path.resolve('out/ios-65-en.png'),
  imageFormat: 'png',
  frame: 0,
  overwrite: true,
});
```

- Reuse the bundle across a batch when code and assets are unchanged.
- Reuse a launched browser or Puppeteer instance for a controlled batch if the installed renderer supports it; close it in `finally`.
- Use an `AbortController` and pass its signal where supported for cancellation.
- Never accept arbitrary entry points, output paths, Chromium flags, or input props from untrusted users without validation.
- Ensure output directories exist before rendering and validate the returned artifact after the promise resolves.
- For in-memory output, omit `output` and consume the returned buffer. Enforce size limits before holding many results in memory.

## Choose the correct still abstraction

- Register `<Still>` when the output is inherently a single image. It requires width and height but not FPS or duration.
- Render a specific `frame` of a `<Composition>` when the image must sample an animated timeline.
- Keep the renderer `scale` at 1 when exact store pixels are required. Register the actual target dimensions rather than designing small and upscaling.

## Treat Lambda as deployment infrastructure

Use `@remotion/lambda/client` from a trusted server, not directly with AWS credentials in an untrusted browser. Deploy a compatible render function and site, keep all Remotion package versions aligned, and record their versions as part of the deployment.

For a still, call `renderStillOnLambda()` with an explicit region, function name, deployed `serveUrl`, composition ID, input props, output privacy, format, and frame. For a video, call `renderMediaOnLambda()` and poll progress with the documented client APIs.

Production guardrails:

- Default output can be public; set privacy intentionally and use signed URLs for private assets.
- Rate-limit and authorize render requests. Validate composition IDs, schemas, duration, resolution, and estimated cost before invocation.
- Store AWS credentials only on the server and grant the documented minimum permissions.
- Lambda functions have AWS concurrency, memory, storage, and 15-minute execution constraints. Confirm current quotas before launch.
- A Remotion video render uses distributed functions. Lower `framesPerLambda` usually raises concurrency and overhead; do not exceed current documented limits.
- Increasing Lambda memory also increases CPU allocation and cost. Benchmark representative workloads instead of using maximum memory by default.
- Use `onInit` and structured logs to retain render IDs and CloudWatch links when a render fails.
- Implement cleanup or retention policy for rendered objects and deployed sites/functions.
- Check Remotion's current license requirements before production cloud rendering.

## Optimize Lambda with measurements

Start with Remotion defaults. Compare one variable at a time: memory, `framesPerLambda` or `concurrency`, `concurrencyPerLambda`, media format, and cache sizes. Use at least one warm and several repeated representative renders; record total time, cost estimate, failures, and output equivalence.

Current official guidance favors `<Video>` from `@remotion/media`, warns of diminishing returns at high concurrency, and recommends direct S3 progress polling where its requirements are met. Verify these options against the installed version before use.
