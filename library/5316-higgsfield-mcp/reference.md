# Higgsfield MCP, reference

Higgsfield's full model catalog and MCP tool surface. Use this as the cookbook the agent reads
before constructing any `generate_image` / `generate_video` payload.

> **Auth and transport:** there is no `.env` API key or HTTP endpoint to call directly. The agent
> talks to Higgsfield through MCP tools that are connected at the client level (Claude Code or
> Cursor MCP settings). Run `balance` to verify the connection is live.

## MCP tool catalog (top-level)

| Tool | What it does |
|------|--------------|
| `balance` | Current credits + plan. Health check. |
| `list_workspaces` / `select_workspace` | Pick the active workspace (private vs shared/team). Selection persists. |
| `models_explore` | Browse / search / recommend / get models. Use `action=get` to read constraints (durations, aspect ratios, accepted `medias[].roles`). |
| `presets_show` | List Higgsfield image-to-video preset templates. Pair with `model: higgsfield_preset` + `preset_id`. |
| `media_upload` | Get presigned `upload_url` for a file. Single or batch (`files[]`). |
| `media_confirm` | Confirm uploaded bytes by `media_id` and `type` (image / video / audio). |
| `generate_image` | Submit an image generation. Accepts `params.get_cost: true` for preflight. |
| `generate_video` | Submit a video generation. Accepts `params.get_cost: true` for preflight. |
| `job_display` | Re-render a single past job in the widget by `id`. |
| `show_generations` | Paginated history of completed generations. |
| `show_medias` | List uploaded media files by type. |
| `show_characters` | Soul Characters (trained reusable identities). Actions: `list`, `train`, `status`, `get`. |
| `show_reference_elements` | Reference Elements (instant reusable refs). Actions: `list`, `get`, `create`. |
| `show_marketing_studio` | DTC ad library: products, webproducts, avatars, brand kits, ad references, hooks, settings, ad formats. |
| `personal_clipper_create` / `personal_clipper_status` | Turn a YouTube URL into clip-ready output. |
| `transactions` | Credit transaction history. |

## Auth and workspace selection

```text
balance        -> verify connection, get current credits + plan
list_workspaces -> see private + shared workspaces
select_workspace { workspace_id } -> lock the active workspace
```

The selected workspace persists across sessions until cleared (`select_workspace { clear: true }`).

## Media upload flow

Higgsfield uploads happen in three MCP calls (no HTTP scripting on the user's side):

```text
media_upload { filename: "hero.jpg", content_type: "image/jpeg" }
   -> returns { media_id, upload_url, curl_command }

# PUT the file bytes
PUT <upload_url> with body = file bytes (Content-Type: image/jpeg)

media_confirm { media_id, type: "image" }
   -> media is now usable for downstream generation
```

Batch:

```text
media_upload {
  files: [
    { filename: "hero.jpg",  content_type: "image/jpeg" },
    { filename: "product.png", content_type: "image/png" },
    { filename: "voice.mp3", content_type: "audio/mpeg" }
  ]
}
```

Once confirmed, pass `{ value: <media_id>, role: <role> }` to `generate_image` / `generate_video` in the `medias` array.

You may also pass:

- A completed `job_id` from a prior `generate_image` / `generate_video` (chains outputs).
- An `https://` URL on Higgsfield CDN (`cdn.higgsfield.ai` or `d20rwh69pn04qo.cloudfront.net`). External URLs are rejected for many flows.

### Image preprocessing (auto-upscale small inputs)

Before uploading:

1. Check the longest side. If < 1024 px, upscale to **1080 px** with Lanczos resampling (preserve aspect ratio).
2. Convert to **RGB JPEG** at quality 90–95 (strips alpha channels).
3. Then `media_upload` the resized file.

## Cost preflight (`get_cost: true`)

Both `generate_image` and `generate_video` accept `params.get_cost: true`. With this flag the call **returns the credit cost without submitting a job**. Use it before every generation to give the user a confirmed quote.

```text
generate_video {
  params: {
    model: "seedance_2_0",
    prompt: "...",
    duration: 10,
    resolution: "720p",
    aspect_ratio: "9:16",
    medias: [{ value: "<media_id>", role: "start_image" }],
    count: 1,
    get_cost: true       # <- preflight
  }
}

# Returns { cost: <credits> } instead of submitting
```

`get_cost: true` is **not supported on Marketing Studio models** (`marketing_studio_image`, `marketing_studio_video`, `ms_image`). For those, fall back to `logs/higgsfield-mcp.jsonl` or the user's `MASTER_CONTEXT.md` rate table.

## Generate image

```text
generate_image {
  params: {
    model: <model_id>,            # required, see catalog below
    prompt: "...",
    aspect_ratio: "1:1",          # optional, see model's aspect_ratios
    medias: [                      # optional
      { value: "<media_id|job_id|cdn_url>", role: "image" }
    ],
    count: 1,                      # 1..4
    get_cost: false,
    # plus model-declared params as top-level fields (e.g. resolution, quality, soul_id)
  }
}
```

Server returns the job (with `id`, `result_url`, `cost`) or, if `get_cost: true`, just `cost`. If parameters can be auto-coerced (e.g. nearest allowed duration), `adjustments` describes the fallback. Mention any adjustment when summarizing results.

## Generate video

```text
generate_video {
  params: {
    model: <model_id>,
    prompt: "...",                # optional for Marketing Studio
    aspect_ratio: "9:16",
    duration: 10,                 # missing -> model default; out-of-range -> nearest allowed
    medias: [
      { value: "<media_id>", role: "start_image" },
      { value: "<media_id>", role: "audio" }
    ],
    count: 1,                      # 1..4
    get_cost: false,
    preset_id: "<id>",             # only with model: higgsfield_preset
    # plus model-declared params (e.g. resolution, mode, quality, sound, slow_motion)
  }
}
```

**Marketing Studio URL flow:** for a Marketing Studio video keyed off a product URL, call `show_marketing_studio` with `action='fetch'` and `url='<product url>'` first, then call `generate_video` with `model: 'marketing_studio_video'` and the `next_step` payload it returns.

## Model catalog (snapshot)

Confirm at runtime with `models_explore action=list` or `models_explore action=get model_id=<id>`.

### Image models

| `model` | Provider | Highlights | `medias[].roles` | Notable params |
|---------|----------|------------|------------------|----------------|
| `nano_banana_2` | Google | Fast, high-quality, 4K (default Nano Banana) | `image` | `resolution`: 1k / 2k / 4k |
| `nano_banana_pro` | Google | Ultimate quality, text + diagrams, 4K | `image` | `resolution`: 1k / 2k / 4k |
| `nano_banana` | Google | Budget-friendly realistic | `image` | none |
| `soul_2` | Higgsfield | Realistic UGC, fashion editorial, character | `image` (max 1) | `quality`: 1.5k / 2k; `soul_id` (optional, from `show_characters` train) |
| `soul_cinematic` | Higgsfield | Cinema-grade stills | `image` (max 1) | `quality`: 1.5k / 2k; `soul_id` |
| `soul_cast` | Higgsfield | Consistent cinematic character identity (text-only) | none | `budget` (default 50) |
| `soul_location` | Higgsfield | Environment / location generation | none | none |
| `seedream_v4_5` | Bytedance | 4K, precise control, transformations | `image` | `quality`: basic / high |
| `seedream_v5_lite` | Bytedance | Visual reasoning, instruction edit | `image` | `quality`: basic / high |
| `z_image` | Tongyi-MAI | Super fast stylized | none | none |
| `flux_2` | Black Forest Labs | Multiple variants, precise prompt adherence | `image` | `resolution`: 1k / 2k; `model`: pro / flex / max |
| `flux_kontext` | Black Forest Labs | Context-aware editing, style transfer | `image` | none |
| `kling_omni_image` | Kling | Versatile photorealistic | `image` | `resolution`: 1k / 2k |
| `gpt_image` | OpenAI | Best text rendering (older) | `image` | `quality`: low / medium / high |
| `gpt_image_2` | OpenAI | Next-gen, text rendering, 4K (max 5 ref images) | `image` | `resolution`: 1k / 2k / 4k; `quality`: low / medium / high |
| `grok_image` | xAI | Expressive, high contrast | `image` | `mode`: std / quality |
| `cinematic_studio_2_5` | Higgsfield | Cinematic stills up to 4K | `image` | `resolution`: 1k / 2k / 4k |
| `marketing_studio_image` | Higgsfield | One-click product image ads | `image` | `resolution`: 1k / 2k / 4k |
| `ms_image` (DTC Ads) | Higgsfield | Brand-kit-aware ad images | `image` (max 14) | `style_id` (required); `brand_kit_id`, `batch_size` (1..20), `folder_id` |
| `image_auto` | Higgsfield | Auto-routes to best image model | `image` | none |

### Video models

| `model` | Provider | Output | `medias[].roles` | Duration | Notable params |
|---------|----------|--------|------------------|----------|----------------|
| `seedance_2_0` | Bytedance | Reference-driven, multi-SKU, identity-consistent | `image`, `start_image`, `end_image`, `video`, `audio` | 4-15 (continuous) | `resolution`: 480p / 720p / 1080p; `mode`: std / fast; `genre`: action/horror/comedy/noir/drama/epic |
| `seedance_1_5` | Bytedance | Reliable motion (older) | `start_image`, `end_image` | enum [4, 8, 12] | `resolution`: 480p / 720p / 1080p |
| `kling3_0` | Kling | Multi-shot, audio sync, motion transfer | `start_image`, `end_image` | 3-15 (continuous) | `mode`: std / pro / 4k; `sound`: on / off |
| `kling2_6` | Kling | Cinematic motion, physics | `start_image` (max 1) | [5, 10] | `sound`: true / false |
| `minimax_hailuo` | Hailuo | Natural physics, facial emotion | `start_image`, `end_image` (max 2) | [6, 10] | `model`: minimax / minimax-fast / minimax-2.3 / minimax-2.3-fast; `resolution`: 512 / 768 / 1080 |
| `wan2_6` | Wan | Stylized, experimental | `image` (max 1, required) | [5, 10, 15] | `quality`: 720p / 1080p |
| `wan2_7` | Wan | Synchronized audio, character-consistent | `start_image`, `end_image`, `audio` | 2-15 (continuous) | `resolution`: 720p / 1080p |
| `grok_video` | xAI | Text + image to video, supports audio | `start_image` | 1-15 (continuous) | none |
| `veo3` | Google | Reliable cinematic | `start_image` (max 1, required) | model default | `model`: veo-3-preview / veo-3-fast |
| `veo3_1` | Google | Ultra-realistic, top-tier cinematic | `start_image` (max 1) | [4, 6, 8] | `quality`: basic / high / ultra; `model`: veo-3-1-preview / veo-3-1-fast |
| `veo3_1_lite` | Google | Fast, affordable batch | `start_image`, `end_image` | [4, 6, 8] | `resolution`: 720p / 1080p; `generate_audio`: true / false |
| `cinematic_studio_3_0` | Higgsfield | Most advanced cinema-grade | `image`, `start_image`, `end_image` | 4-15 (continuous) | none |
| `cinematic_studio_video` | Higgsfield | Solid cinematic, dramatic compositions | `image`, `start_image`, `end_image` | [5, 10] | `slow_motion`: true / false; `sound`: true / false |
| `cinematic_studio_video_v2` | Higgsfield | Refined cinematic, genre control | `image`, `start_image`, `end_image` | 3-12 (continuous) | `genre`: action/horror/comedy/western/suspense/intimate/spectacle; `mode`: pro / std |
| `marketing_studio_video` | Higgsfield | One-click product ads, TikTok/Reels-ready | `avatars`, `image`, `start_image`, `end_image` | 4-15 (continuous) | `resolution`: 480p / 720p / 1080p; `generate_audio`; `folder_id`; `hook_id`; `setting_id`; `ad_reference_id` |
| `higgsfield_preset` | Higgsfield | Preset-routed image-to-video | `image` (max 1, required) | varies | `preset_id` (required, from `presets_show`) |

### Aspect ratios at a glance

- **Seedance 2.0:** `auto`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`
- **Veo 3.1 / 3 / 3 Lite:** `16:9`, `9:16` (3.1 Lite also `auto`)
- **Kling 3.0 / 2.6:** `16:9`, `9:16`, `1:1`
- **Grok Video:** `16:9`, `9:16`, `1:1`
- **Marketing Studio video:** `auto`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`
- **Nano Banana 2 / Pro:** `1:1`, `3:2`, `2:3`, `4:3`, `3:4`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`
- **Soul 2.0:** `1:1`, `16:9`, `9:16`, `4:3`, `3:4`, `3:2`, `2:3`

Use `models_explore action=get model_id=<id>` for the authoritative list per model.

## Reusable references: Soul Characters vs Reference Elements

Higgsfield has two reusable-reference systems. Pick based on the use case (see SKILL.md for the decision tree).

### Soul Characters

```text
# Train a new Soul (requires 5..20 images of one person)
show_characters {
  action: "train",
  name: "Sofia",
  type: "soul_2",                  # or "soul_cinematic"
  medias: [
    { value: "<media_id_1>", role: "image" },
    { value: "<media_id_2>", role: "image" },
    ...
  ]
}
# Returns soul_id; training takes ~10 min, widget polls.

# Use a trained Soul
generate_image {
  params: {
    model: "soul_2",
    soul_id: "<soul_id>",
    prompt: "Sofia in a sun-drenched cafe, laughing, mid-afternoon light"
  }
}
```

Soul is for **ONE person** and only works with `soul_2` / `soul_cinematic`.

### Reference Elements

```text
# Create a reusable Element
show_reference_elements {
  action: "create",
  name: "sofia-hero",
  category: "auto",
  medias: [
    { id: "<media_id>", url: "https://d20rwh69pn04qo.cloudfront.net/...", type: "media_input" }
  ]
}
# Returns element_id

# Use in a prompt by embedding <<<element_id>>>
generate_image {
  params: {
    model: "nano_banana_pro",
    prompt: "Cinematic portrait of <<<element_id>>> on a rooftop"
  }
}
```

Elements support multi-subject scenes and many image/video models. **Not** Soul V2 / Cinema.

## Marketing Studio (DTC ads)

For brand-kit-aware product ads:

```text
# Browse the library
show_marketing_studio { action: "list", type: "product" }
show_marketing_studio { action: "list", type: "avatar" }
show_marketing_studio { action: "list", type: "brand_kit" }
show_marketing_studio { action: "list", type: "ad_format" }

# Fetch a product from a URL (creates an in-progress product, returns next_step)
show_marketing_studio { action: "fetch", url: "https://shop.example.com/widget", type: "product" }

# Then generate
generate_video {
  params: {
    model: "marketing_studio_video",
    ad_reference_id: "<id>",
    hook_id: "<hook_id from show_marketing_studio type=hook>",
    setting_id: "<setting_id from show_marketing_studio type=setting>",
    duration: 10,
    resolution: "720p",
    generate_audio: true
  }
}
```

For DTC ad images via `ms_image`, `style_id` is **required** (from `show_marketing_studio action=list type=ad_format`).

`get_cost: true` is **not supported** on Marketing Studio models.

## Polling and delivery

Unlike Arcads's external API, Higgsfield's MCP exposes a single submit-and-return pattern: `generate_image` / `generate_video` returns the job synchronously (with `id`, `status`, `result_url`, `cost`). To re-display a past job, call `job_display` with its `id`. To browse history, `show_generations` (paginated).

`adjustments` on the response describe automatic fallbacks (e.g. duration clamped to nearest allowed). Surface them when reporting back.

## Recovery: out of credits

When a generation fails because the user is out of credits, the response includes `structuredContent.recovery_tool='show_plans_and_credits'` plus `structuredContent.recovery_tool_args`. Call that recovery tool immediately with the provided args. Do not summarize, ask, or apologize. Just hand the user the upgrade widget.

## Errors

Higgsfield's MCP returns structured errors. Common shapes:

- **Invalid declared-param value:** the response identifies the bad field; correct and retry.
- **Missing required field:** e.g. `ms_image` without `style_id`. Fetch the right list via `show_marketing_studio` and retry.
- **Media validation:** wrong CDN host, missing `media_confirm` step, expired upload URL. Re-upload, confirm, retry.
- **Out of credits:** trigger the recovery tool flow above.

## Logs

The agent appends one line per generation call to `logs/higgsfield-mcp.jsonl`. Schema in `logs/README.md`. Use this file to recover historical `cost` values when `get_cost: true` is unsupported (Marketing Studio).
