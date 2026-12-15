# Model catalog — everything via fal.ai

One key, one bill. Prices are USD and feed the budget quote — round UP when estimating.

**Maintenance rule:** before using any model whose `verified` date is empty or >30 days old, fetch `https://fal.ai/models/<endpoint>` to confirm the endpoint and current price, then update the row. fal renames and reprices regularly; a wrong endpoint 404s harmlessly, a wrong price breaks the quote.

## Statics — GPT Image 2 (the matrix workhorse)

| Endpoint | Use | Verified |
|---|---|---|
| `fal-ai/gpt-image-2/edit` | Reference-based variations — same product/layout DNA, new headline/background/layout. Takes one or more `image_urls` + optional mask. | 2026-08 |
| `fal-ai/gpt-image-2` | From-scratch statics (hooks/brief mode, no reference image) | 2026-08 |

Pricing (verified 2026-08 from the fal model page), per image at 1024×1024:

| Quality | Cost | Use for |
|---|---|---|
| `low` | $0.015 | Throwaway comps — on-image text will garble |
| `medium` | $0.061 | Exploration batches, variation matrices |
| `high` | $0.219 | Finals, production statics for Ads Manager |

- **The endpoint defaults to `high`** — always set `quality` explicitly or a 10-batch quietly costs $2.19 instead of $0.61.
- Larger sizes scale up proportionally (a 4K-class image runs ~$0.024–0.413 across qualities). Sizes: presets like `1024x1024`, `768x1024`, `1024x768`, or custom with both edges multiples of 16.
- Matrix math @ medium: 5 ≈ $0.31 · 10 ≈ $0.61. Re-run only the winners at high.

## Statics — alternates

| Model | Endpoint | Est. cost | Good at | Verified |
|---|---|---|---|---|
| Nano Banana (Google) | `fal-ai/nano-banana` | ~$0.04/image | Fast product-in-scene composites | 2026-08 (endpoint) |
| Nano Banana Pro | `fal-ai/nano-banana-pro` | ~$0.15–0.20/image | Premium composites, brand-accurate scenes | 2026-08 (endpoint) |
| Nano Banana Pro edit | `fal-ai/nano-banana-pro/edit` | ~$0.15–0.20/image | Reference-driven edits when GPT Image 2 struggles | 2026-08 (endpoint) |
| FLUX schnell | `fal-ai/flux/schnell` | ~$0.003/image | Throwaway drafts, composition tests, b-roll plates | 2026-08 |

"(endpoint)" = endpoint confirmed live, price still an estimate — verify on first use.

## Video

| Model | Endpoint | Est. cost | Good at | Verified |
|---|---|---|---|---|
| Kling 2.5 turbo pro | `fal-ai/kling-video/v2.5-turbo/pro/image-to-video` | ~$0.07–0.10/sec | Cheapest solid image-to-video; silent motion for statics | 2026-08 (endpoint) |
| Seedance 2.0 image-to-video | `bytedance/seedance-2.0/image-to-video` | $0.3024/sec @720p ($1.51 per 5s) | Animating a static with native audio; UGC feel | 2026-08 |
| Seedance 2.0 reference-to-video | `bytedance/seedance-2.0/reference-to-video` | $0.1814/sec @720p w/ video refs (40% off) | Multi-shot consistency (pass prior shot as `@Video1`) | 2026-08 |
| Seedance 2.0 text-to-video | `bytedance/seedance-2.0/text-to-video` | $0.3034/sec @720p | Pure-prompt b-roll when no image exists | 2026-08 |
| Hailuo / MiniMax | `fal-ai/minimax/hailuo-02/standard/image-to-video` | ~$0.045/sec | Budget motion drafts | 2026-08 (endpoint) |
| Veo 3 fast (Google) | `fal-ai/veo3/fast` | ~$0.25–0.40/sec | Premium cinematic + audio; finals only | — |

Routing: **Kling** when the static just needs motion; **Seedance** when the ad needs sound or a person talking. Seedance resolution scaling: 480p ≈ half the 720p rate, 1080p ≈ double — test at 480p, finalize at 720p+. For deep Seedance work (UGC dialogue, shot lists, reference syntax), hand off to the `seedance-ugc-ads` skill rather than duplicating it.

## Argument quirks

- Seedance `duration` is a **string** (`"5"`, not `5`).
- `gpt-image-2/edit` takes `image_urls` (plural, list) for references and defaults to `high` quality — set it explicitly.
- `gpt-image-2` endpoints use fal's `image_size` **presets** (`square_hd`, `square`, `portrait_4_3`, `portrait_16_9`, `landscape_4_3`, `landscape_16_9`, `auto`) or a `{width, height}` object — raw strings like `"1024x1024"` fail validation. Verified 2026-08.
- fal image models disagree on size params (`image_size` presets vs `width`/`height` vs `aspect_ratio`) — check the model page schema when adding a row.
- Any `*_url`/`*_urls` argument holding a local file path auto-uploads to fal storage (the script handles it).
- `seed` is honored on most models and logged automatically — winners stay reproducible.
