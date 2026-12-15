# Assets and asynchronous work

## Contents

- Local and remote assets
- Media and fonts
- `useDelayRender()`
- `calculateMetadata()`
- Failure handling

## Resolve local assets with `staticFile()`

Put static assets in the project's `public/` directory and pass a path relative to that directory.

```tsx
import {Img, staticFile} from 'remotion';

export const Brand = () => <Img src={staticFile('brand/logo.png')} />;
```

Do not manually URL-encode the path on Remotion 4; `staticFile()` handles URI-unsafe characters. Do not import large runtime media into the JavaScript bundle. Prefer stable file names without spaces or punctuation even though encoding is supported.

Remote URLs are valid only if the render environment can reach them and CORS, authentication, expiration, and uptime are controlled. Download immutable production assets ahead of time when licensing and storage permit it.

## Use Remotion-aware media components

- Use `<Img>` for images so rendering waits for decode.
- On current Remotion, prefer `<Video>` and `<Audio>` from `@remotion/media` for media performance and render synchronization. Inspect the installed version and existing imports before migrating older `<OffthreadVideo>`, `<Html5Video>`, or `<Html5Audio>` code.
- Give media an explicit timeline duration and trimming behavior. Do not rely on a media file ending to define composition duration.
- Size images and video explicitly and choose `objectFit` intentionally to avoid target-dependent crops.

## Load fonts deterministically

Use `@remotion/google-fonts` or `@remotion/fonts` when already available, or load a local font from `staticFile()`. Wait for the font before rendering. Include only required weights and styles. Treat a fallback font as a layout change because it alters wrapping and metrics.

## Prefer `useDelayRender()` in components

The hook scopes render handles and is the recommended future-proof API for browser rendering. It is available from Remotion 4.0.342; its scoped `cancelRender()` is available from 4.0.374. On an older installed version, use the global `delayRender()`, `continueRender()`, and `cancelRender()` functions with the same lifecycle rules rather than upgrading implicitly.

```tsx
import {useEffect, useState} from 'react';
import {useDelayRender} from 'remotion';

export const RemoteData = ({url}: {url: string}) => {
  const {delayRender, continueRender, cancelRender} = useDelayRender();
  const [handle] = useState(() =>
    delayRender('Load store screenshot data', {timeoutInMilliseconds: 15_000}),
  );
  const [data, setData] = useState<unknown>(null);

  useEffect(() => {
    fetch(url)
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}: ${url}`);
        return response.json();
      })
      .then((value) => {
        setData(value);
        continueRender(handle);
      })
      .catch((error) => cancelRender(error));
  }, [cancelRender, continueRender, handle, url]);

  return data ? <View data={data} /> : null;
};
```

- Create the handle exactly once with lazy state initialization.
- Create handles inside mounted components, never at module scope.
- Add a useful label. Use per-handle timeout and retries only after understanding the operation.
- Clear each handle exactly once. If the operation cannot recover, call `cancelRender(error)` so the render fails with the cause.
- The default unresolved-handle timeout is 30 seconds. Raising it does not fix a forgotten `continueRender()`.
- Rendering may retry timed-out frames from scratch. Make remote reads idempotent and avoid write side effects inside a frame render.

## Prefer `calculateMetadata()` for render-wide data

Use `calculateMetadata()` when data affects width, height, FPS, duration, resolved props, output name, or default codec. It runs once per render rather than once per render concurrency tab and removes manual render-handle bookkeeping.

```tsx
import type {CalculateMetadataFunction} from 'remotion';

type Props = {campaignId: string; headline?: string};

export const calculateMetadata: CalculateMetadataFunction<Props> = async ({props}) => {
  const campaign = await loadCampaign(props.campaignId);
  return {
    props: {...props, headline: props.headline ?? campaign.headline},
    width: campaign.width,
    height: campaign.height,
    defaultOutName: `${props.campaignId}-${campaign.locale}`,
  };
};
```

Keep returned props serializable. `calculateMetadata()` must complete within the renderer timeout. Cache only immutable or correctly keyed data, and do not leak server secrets into returned props because the composition executes in a browser bundle.

## Diagnose asynchronous failures

When a render hangs or times out:

1. Run with verbose logging and read the first unresolved handle label.
2. Reproduce the target composition and props, not merely the default Studio state.
3. Check network reachability, HTTP status, CORS, signed URL expiry, font load, and media decode.
4. Check that React cleanup or rerendering did not leave a handle uncleared.
5. Raise timeouts only when the operation is valid and predictably takes longer.
