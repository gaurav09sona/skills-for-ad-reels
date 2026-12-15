# remotion-gsap

> [!IMPORTANT]
> **This package is deprecated.** It is now the official [`@remotion/gsap`](https://www.remotion.dev/docs/gsap) package, maintained in the [Remotion monorepo](https://github.com/remotion-dev/remotion/tree/main/packages/gsap). This repo is archived and won't receive updates.

![Kinetic type choreographed with one GSAP timeline](https://raw.githubusercontent.com/Fats403/remotion-gsap/main/assets/kinetic.gif)

## Migrating

`@remotion/gsap` has the same `useGsapTimeline()` hook with the same signature and `dependencies` option. It requires Remotion 4.0.517 or later.

1. Swap the package:

   ```sh
   npm uninstall remotion-gsap
   npx remotion add @remotion/gsap
   ```

2. Update imports:

   ```diff
   - import {useGsapTimeline} from 'remotion-gsap';
   + import {useGsapTimeline} from '@remotion/gsap';
   ```

The official hook throws on a few patterns that break deterministic renders: tweening plain objects, `random(...)` values, `stagger: {from: 'random'}`, and `gsap.to()` calls outside the provided timeline. If a builder starts throwing after you switch, see the [builder rules](https://www.remotion.dev/docs/gsap/use-gsap-timeline#rules-for-builders).

## Docs

- [`@remotion/gsap` overview](https://www.remotion.dev/docs/gsap)
- [`useGsapTimeline()` reference](https://www.remotion.dev/docs/gsap/use-gsap-timeline)
- [Source](https://github.com/remotion-dev/remotion/tree/main/packages/gsap)

The original README is at [v1.0.0](https://github.com/Fats403/remotion-gsap/tree/v1.0.0).

## License

MIT
