# Performance and testing

## Contents

- Correctness before speed
- Profiling and concurrency
- Media and browser workload
- Verification matrix
- Community-derived heuristics

## Establish a comparable baseline

Record Remotion version, commit, OS/architecture, CPU/RAM, browser mode, composition ID, input props, dimensions, FPS, frame range, codec/image format, concurrency, media inputs, cache settings, and whether the run was warm. Do not compare unlike renders.

Use `npx remotion benchmark` to test concurrency on the actual render host. Both low and high concurrency can be slower; memory pressure, media decode, and browser overhead often set the optimum before all CPU cores are saturated.

## Reduce work before adding hardware

- Prefer `<Video>` from `@remotion/media` on current Remotion. Treat migrations as versioned code changes and visually compare output.
- Render drafts at lower scale or a short frame range, but render exact target pixels for final still verification.
- Use H.264 for broadly compatible, faster production output unless requirements demand another codec. VP8/VP9 encode more slowly.
- Avoid expensive CSS effects on large layers: high-radius blur, large shadows, backdrop filters, and oversized transparent surfaces. Test GPU flags rather than assuming they help.
- Memoize only genuinely expensive, frame-invariant React work. Ordinary arithmetic is cheaper than complicated caches.
- Move render-wide fetching and metadata resolution into `calculateMetadata()` so it runs once per render.
- Reuse a bundle across batch renders when sources are unchanged.
- Keep inputs local or close to the render host. Avoid repeatedly downloading the same immutable media.
- Avoid huge `defaultProps` and browser-bundled datasets.

## Diagnose media bottlenecks

Run verbose logging and inspect frame extraction and cache messages. Repeated cache pruning may indicate a media cache that is too small for the access pattern; increasing it consumes RAM and must be benchmarked. Long-GOP or sparse-keyframe source media may require decoding many frames for random access; transcode a representative source and measure before adopting preprocessing.

Do not assume a GPU makes HTML/CSS frame rendering faster. Identify whether time is spent in JavaScript, layout/paint, media decode, screenshot capture, or final encoding.

## Keep frame rendering pure

Frames can be rendered concurrently and out of chronological order. A component must produce the same pixels for a given frame and props regardless of prior frames. Avoid module-global mutation, wall-clock time, unseeded randomness, stateful canvas accumulation, and APIs that only advance during real-time playback.

## Verify a matrix, not one happy frame

For each composition or still, cover:

| Dimension | Minimum checks |
| --- | --- |
| Timeline | frame 0, entrance midpoint, scene boundaries ±1, exit midpoint, last frame |
| Props | defaults, longest realistic text, missing optional values, representative locales |
| Layout | every registered resolution and aspect ratio |
| Assets | local, remote if supported, failed request behavior |
| Render | Studio preview, CLI/Node output, cloud output if deployed |

Use visual inspection plus machine checks. For stills, verify file signature, exact pixel dimensions, alpha policy, and output count. For videos, verify duration, dimensions, FPS, codec, audio presence, and representative frames with `ffprobe` or the repository's existing tooling.

## Apply community lessons cautiously

Public issue and forum reports are valuable signals, not universal settings:

- Reports of poor CPU saturation show why concurrency must be benchmarked rather than set to 100%.
- A Remotion discussion tied long-video slowdowns to media cache pruning and keyframe access; use verbose logs, cache experiments, and controlled transcodes to validate the cause on current `@remotion/media`.
- Creator workflows report faster iteration from low-resolution drafts and targeted `remotion still --frame=...` checks before full renders.
- Multi-format Remotion users report layout regressions across aspect ratios. Register and inspect each target rather than trusting proportional scaling.

Promote a community heuristic into a project rule only after repeatable measurements or visual evidence in that project.
