# Sources and research notes

## Contents

- Official Remotion sources
- Store platform sources
- Community signals
- How to use these sources

Research date: 2026-08-14.

## Official Remotion sources

- [Official Remotion Agent Skills](https://github.com/remotion-dev/skills/tree/main/skills/remotion-best-practices) — current upstream skill routing and domain split.
- [Composition](https://www.remotion.dev/docs/composition), [Still](https://www.remotion.dev/docs/still), and [Stills](https://www.remotion.dev/docs/stills) — registering video and static outputs.
- [useCurrentFrame](https://www.remotion.dev/docs/use-current-frame), [interpolate](https://www.remotion.dev/docs/interpolate), and [spring](https://www.remotion.dev/docs/spring) — frame-driven animation primitives.
- [Sequence](https://www.remotion.dev/docs/sequence), [Series](https://www.remotion.dev/docs/series), and [calculateMetadata](https://www.remotion.dev/docs/calculate-metadata) — timing and dynamic metadata.
- [staticFile](https://www.remotion.dev/docs/staticfile), [delayRender](https://www.remotion.dev/docs/delay-render), and [useDelayRender](https://www.remotion.dev/docs/use-delay-render) — assets and asynchronous rendering.
- [renderStill](https://www.remotion.dev/docs/renderer/render-still) and [selectComposition](https://www.remotion.dev/docs/renderer/select-composition) — Node rendering pipeline.
- [Performance](https://www.remotion.dev/docs/performance) and [benchmark CLI](https://www.remotion.dev/docs/cli/benchmark) — current media and concurrency guidance.
- [Lambda speed](https://www.remotion.dev/docs/lambda/optimizing-speed), [Lambda concurrency](https://www.remotion.dev/docs/lambda/concurrency), [Lambda limits](https://www.remotion.dev/docs/lambda/limits), and [production checklist](https://www.remotion.dev/docs/lambda/checklist) — cloud rendering tradeoffs and constraints.

Treat the installed package types and live docs as authoritative when this dated skill conflicts with current Remotion.

## Store platform sources

- [Apple screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications) — accepted device sizes, formats, and alpha restriction.
- [Apple screenshot upload guidance](https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots) — scaling and localization behavior.
- [Google Play preview asset requirements](https://support.google.com/googleplay/android-developer/answer/9866151) — screenshot count, dimensions, aspect ratios, format, content, and accessibility guidance.
- [Google Play store-listing best practices](https://support.google.com/googleplay/android-developer/answer/13393723) — content and layout guidance.

## Community signals

Use these as hypotheses to test, not as API contracts:

- [Remotion issue #4783](https://github.com/remotion-dev/remotion/issues/4783) — a production report of slow renders despite high-resource infrastructure; motivates workload profiling instead of hardware assumptions.
- [Remotion discussion #3070](https://github.com/orgs/remotion-dev/discussions/3070) — cache pruning, verbose logging, and source keyframe structure as media-performance diagnostic leads. The discussion predates the current recommended `@remotion/media` component.
- [Remotion issue #4300](https://github.com/remotion-dev/remotion/issues/4300) — high concurrency did not translate into high CPU utilization for one deployment; reinforces benchmarking on the target host.
- [Multi-resolution Codex workflow discussion](https://www.reddit.com/r/codex/comments/1uovwrs/codex_creates_better_remotion_videos_but_claude/) — anecdotal evidence that aspect-ratio adaptation requires explicit inspection.
- [Product-video workflow discussion](https://www.reddit.com/r/microsaas/comments/1spqpkb/here_is_how_i_created_a_product_overview_video/) — anecdotal use of low-cost drafts and targeted still-frame checks during iteration.

## Research discipline

1. Prefer current Remotion docs and installed TypeScript types over memory or forum snippets.
2. Confirm version availability for newer options before emitting code.
3. Label community claims as anecdotal until reproduced.
4. Capture a baseline and change one performance variable at a time.
5. Recheck store requirements at delivery time.
