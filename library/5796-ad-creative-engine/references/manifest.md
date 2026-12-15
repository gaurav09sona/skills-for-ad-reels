# Manifest format

One manifest = one run. The script submits every job to fal.ai in parallel, enforces the budget across the whole run, downloads every output immediately, and logs each job.

```json
{
  "project": "magic-spoon-variations",
  "output_dir": "copy/magic-spoon-variations-2026-08-10",
  "jobs": [
    {
      "id": "var-1-img",
      "endpoint": "fal-ai/gpt-image-2/edit",
      "kind": "image",
      "estimated_cost": 0.07,
      "filename": "variation-1.png",
      "arguments": {
        "prompt": "Same product and layout as the reference, but change the headline overlay to 'Dessert for breakfast. 20g protein.' Swap the background to the brand's lavender (#C5B8E0). Keep the pastry centered and the brand typography.",
        "image_urls": ["reference-ad.png"],
        "quality": "medium",
        "image_size": "1024x1024"
      }
    },
    {
      "id": "var-1-video",
      "endpoint": "fal-ai/kling-video/v2.5-turbo/pro/image-to-video",
      "kind": "video",
      "estimated_cost": 0.50,
      "filename": "variation-1-video.mp4",
      "arguments": {
        "prompt": "Slow push-in on the pastry, steam rising, crumbs falling in slow motion, soft morning light",
        "image_url": "copy/magic-spoon-variations-2026-08-10/variation-1.png",
        "duration": 5
      }
    }
  ]
}
```

## Field notes

- **`endpoint`** — required on every job; any fal.ai endpoint works, the `arguments` pass through verbatim.
- **`estimated_cost`** — required on every job; the script refuses to run without it. The budget check sums these, so estimate high (rates in models.md).
- **`id` / `filename`** — unique, human-readable (`var-3-img`, not `job7`); multi-output jobs get `-2`, `-3` suffixes automatically.
- **Local file auto-upload** — any `*_url`/`*_urls` argument whose value is an existing local file path is uploaded to fal storage before submission. Reference ads and prior outputs just work by path.
- **`quality` on gpt-image-2 jobs** — always set it explicitly; the endpoint defaults to `high` ($0.219 vs $0.061 medium at 1024²).

## Sequential dependencies

Jobs in one manifest run in **parallel** — a job can't consume another job's output from the same run (the video job above only works because `variation-1.png` exists from a *previous* run). The matrix workflow is naturally two runs anyway: generate statics → user picks winners → second manifest animates them. Don't pay to animate losers.

## Log entry shape (generations/log.jsonl)

```json
{"timestamp": "2026-08-10T14:02:11", "project": "magic-spoon-variations", "job_id": "var-1-img", "endpoint": "fal-ai/gpt-image-2/edit", "kind": "image", "estimated_cost": 0.07, "arguments": {"prompt": "..."}, "status": "completed", "seed": 42, "local_paths": ["copy/magic-spoon-variations-2026-08-10/variation-1.png"], "elapsed_seconds": 42.1}
```

Session spend = sum of `estimated_cost` over this session's entries. The gallery (`scripts/gallery.py`) renders every completed entry whose files still exist on disk.
