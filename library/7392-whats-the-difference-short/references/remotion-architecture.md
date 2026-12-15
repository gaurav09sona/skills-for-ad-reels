# Remotion architecture

## Boundary

Use one universal `ImageSequenceShort` component for every topic. Store topic data in `public/videos/<video-id>/video.json`. Do not create topic-specific React scene components.

## Data flow

```text
video.json -> sync_registry.py -> src/generated/videoRegistry.ts
           -> Root.tsx -> ImageSequenceShort -> MP4
```

`sync_registry.py` makes each manifest visible as a composition in Remotion Studio without manual imports.

## Timing

- Express source durations in seconds.
- Convert seconds to frames using the configured FPS.
- Overlap only fade, crossfade, and slide transitions.
- Calculate total duration from the final timeline item.
- Drive motion with `useCurrentFrame()` and `interpolate()`.
- Never use CSS animations, `setTimeout`, wall-clock time, or random values during rendering.

## Media

- Put local assets in `public/` and resolve them through `staticFile()`.
- Use one main voiceover track starting at frame zero unless configured otherwise.
- Represent captions as `@remotion/captions` `Caption` objects.
- Make audio and captions optional so an incomplete production can still open in Studio.

## Rendering

Run `python scripts/sync_registry.py --project .` before Studio or rendering. Render the composition whose ID equals the video ID.
