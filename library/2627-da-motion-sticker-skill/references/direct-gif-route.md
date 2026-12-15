# Direct GIF route (C)

## Capability evidence

Checked 2026-11-05: official image-generation documentation lists PNG, JPEG and WebP output; searches did not establish an official Image 2.6 GIF interface. This is an unresolved capability, not proof that a ChatGPT rollout is unavailable.

- https://developers.openai.com/api/docs/guides/image-generation
- https://developers.openai.com/api/reference/resources/images/methods/generate

At execution time inspect the available tool schema and current official documentation. Do not invent a model ID, `output_format=gif`, duration, FPS or API endpoint. ChatGPT UI, Codex tools and the Images API are separate capability surfaces. A downloadable GIF produced through code is not evidence of native model animation.

## Generation and handoff

Use the confirmed reference, style and nine reactions. Generate one individual sticker first and inspect the actual file before producing the other eight. Prefer nine independent files over an animated grid: this avoids grid drift and moving crop boundaries. Use a consistent square canvas. If generation is available only in the user's ChatGPT interface, return the following prompt and wait for uploads; do not claim generation has run.

> Using the attached character reference and the selected style, create nine separately downloadable animated GIF stickers for: {nine reactions}. Keep the same face, hair, clothing, props and body proportions. Each file contains one character on a genuine transparent background, with no sticker border, halo, shadow, text or background scene. Use a fixed square canvas and camera with enough margin for the entire motion. Match each reaction with a small but real facial or body action and a naturally repeating loop, approximately 1–2 seconds. Do not animate only by translating, rotating or scaling a still image. First produce sticker 01 for review, then the remaining eight. Name the files 01.gif through 09.gif. If animated GIF export or transparency is unavailable, say so instead of returning a still image labeled as a GIF.

Keep originals outside the skill folder. Decode every GIF; check actual animation, all-frame transparency, non-empty foreground, consistent canvas, timing and loop metadata. Visually review motion, identity, margins and the loop seam. Metadata checks alone cannot establish good animation. Reject static images renamed .gif and repeated identical frames. If output has an opaque background, disclose it and request regeneration or an explicitly selected matting workflow; never mark it transparent merely because a palette index exists. For a grid GIF, inspect all-frame layout before choosing a fixed split; do not treat it as nine separate files.

Only retry failed stickers, at most once before reporting the issue. Preserve originals and frame timing. Never fall back silently to affine motion or key poses. Export static PNGs only when requested.

## Packaging

Place the nine validated files in `gifs/`. Create a processing report with `mode: direct-gif`, actual generator/interface if known (otherwise unknown), source files, timing, visual-review findings, and any conversion performed. Do not label uploaded files as proven native model output without evidence.

```bash
python3 scripts/package_delivery.py --route C --gif-dir JOB/gifs --output-dir JOB/delivery --report JOB/processing.json
```

Transparent/screen sheets and key-pose plans are unnecessary for C. If supplied, they may be included as optional assets. The final ZIP still requires all nine passing GIFs. The existing A/B workflows remain available when direct generation cannot be used.
