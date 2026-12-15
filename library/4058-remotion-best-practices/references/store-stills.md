# Store stills with `renderStill()`

## Contents

- Responsibility boundary
- Current target rules
- Composition architecture
- Batch rendering
- Validation checklist

## Separate Remotion mechanics from store policy

Let `screenshot-studio` own campaign strategy, copy, localization, screenshot selection, device frames, and store compliance. Let this skill own Remotion composition registration, deterministic layout, asset loading, `renderStill()`, render performance, and artifact verification.

Before each delivery, verify live Apple and Google requirements from [sources.md](sources.md). Store specifications change independently of Remotion.

## Do not use 1284×2778 as a universal target

As researched on 2026-08-14:

- Apple lists 1284×2778 portrait as an accepted 6.5-inch iPhone screenshot size. Apple permits PNG/JPEG but no alpha channel.
- Google Play accepts phone screenshots within 320–3840 px, but the long dimension may not exceed twice the short dimension. 1284×2778 has a ratio of about 2.164 and therefore does not satisfy that rule.
- Use a separate Google Play portrait target such as 1080×1920 (9:16), subject to the current listing requirements. Do not crop the Apple artifact automatically; reflow the design for the target ratio.

Prefer a target manifest over scattered constants:

```ts
export const STORE_TARGETS = {
  'ios-iphone-65': {width: 1284, height: 2778, format: 'png'},
  'android-phone-916': {width: 1080, height: 1920, format: 'png'},
} as const;
```

Apple currently prioritizes larger 6.9-inch screenshots when supplied, so confirm whether 1284×2778 remains the intended delivery target instead of assuming it is the newest primary slot.

## Register exact-size `<Still>` outputs

Register one `<Still>` per geometry or use `calculateMetadata()` to resolve dimensions from a validated target key. Prefer distinct IDs when explicitness and CLI automation matter more than minimizing registrations.

```tsx
<Still
  id="Store-Ios-IPhone65"
  component={StoreScreenshot}
  width={1284}
  height={2778}
  defaultProps={{platform: 'ios', locale: 'en', slide: 1}}
/>
<Still
  id="Store-Android-Phone"
  component={StoreScreenshot}
  width={1080}
  height={1920}
  defaultProps={{platform: 'android', locale: 'en', slide: 1}}
/>
```

Use `useVideoConfig()` inside the still and derive an explicit layout mode from width, height, and platform. Keep text, phone mockup, background art, and decorative layers in separate components. Use a real opaque background; do not rely on alpha.

## Design for localization and cropping

- Pass copy as input props validated by a schema. Keep render code free of ad hoc translation fetches.
- Test the longest supported copy, line breaks, right-to-left layout where applicable, and locale-specific fonts.
- Use explicit max widths, line heights, and overflow checks. Never shrink all text silently until it fits.
- Keep core UI and messaging away from edges. Treat any safe margin as a design token per target, not a universal percentage.
- Do not stretch a captured app screen. Use `objectFit`, crop position, or a target-specific capture.
- Avoid stale device frames and unauthorized store badges. Follow the platform's current metadata policy.

## Batch without rebundling

Bundle once, select each target composition with its exact props, and call `renderStill()` for each locale/slide. Limit batch concurrency based on measured memory. Use deterministic output paths such as:

```text
out/store/<platform>/<target>/<locale>/<NN>-<slug>.png
```

Reject duplicate paths before rendering. Write to a staging directory and promote the complete validated batch only after all images succeed.

## Validate every artifact

For each file, verify:

1. Expected platform, target, locale, and slide in the manifest; total files equal `targets × locales × slides`.
2. PNG or JPEG signature and allowed file extension.
3. Exact width and height.
4. No alpha channel when the store disallows transparency.
5. File size within the platform limit, if any.
6. No clipped copy, unintended wrapping, placeholder data, missing glyphs, or stale screenshots.
7. Correct order and consistent visual system across the set.
8. Compliance with the current live platform page, not only this dated reference.

For a critical production batch, render at least one representative target twice with identical code and props and compare decoded pixels. Compare decoded pixels rather than assuming encoded-file hashes are stable across encoder versions or metadata changes.
