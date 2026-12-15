# Higgsfield API Reference (v1 REST)

Base URL: `https://platform.higgsfield.ai`
Auth headers (every request): `hf-api-key: <KEY_ID>`, `hf-secret: <KEY_SECRET>`, `Content-Type: application/json`
All generation endpoints are async: POST returns a job set → poll `GET /v1/job-sets/{id}` until jobs reach a terminal status.

## Contents

- POST /v1/text2image/soul — text-to-image
- POST /v1/image2video/dop — image-to-video
- POST /v1/speak/higgsfield — lip-sync talking video
- GET /v1/job-sets/{id} — status/results
- GET /v1/text2image/soul/styles — style presets
- GET /v1/motions — motion presets
- Characters (SoulIds)
- Status lifecycle, errors, best practices

## POST /v1/text2image/soul

Body: `{ "params": {...}, "webhook": {"url": "...", "secret": "..."} | null }`

| param | type | notes |
|---|---|---|
| `prompt` | string | required |
| `width_and_height` | string | one of 13 official sizes — landscape: `2048x1152`, `2048x1536`, `2016x1344`, `1696x960`, `1632x1088`; portrait: `1152x2048`, `1536x2048`, `1344x2016`, `960x1696`, `1088x1632`; square/mixed: `1536x1536`, `1536x1152`, `1152x1536` |
| `quality` | string | `"720p"` or `"1080p"` |
| `batch_size` | int | 1 or 4 (official BatchSize values) |
| `enhance_prompt` | bool | Higgsfield rewrites/expands the prompt |
| `seed` | int | 0–1,000,000; reproducibility |
| `style_id` + `style_strength` | uuid + float 0–1 | from GET /v1/text2image/soul-styles |
| `image_reference` | `{type, image_url}` | reference image for style/composition |
| `custom_reference_id` + `custom_reference_strength` | uuid + float | SoulId character consistency |

## POST /v1/image2video/dop

| param | type | notes |
|---|---|---|
| `model` | string | `"dop-lite"` (basic), `"dop-turbo"` (2x speed, priority queue) or `"dop-standard"` (highest quality) |
| `prompt` | string | describe motion, camera movement, what stays static |
| `input_images` | array | `[{ "type": "image_url", "image_url": "https://..." }]` — must be a public URL |
| `motions` | array | `[{ "id": "<motion-uuid>", "strength": 0.0–1.0 }]` — from GET /v1/motions (100+ presets: Zoom In, Orbit, Crash Zoom, etc.). The API requires the motion **UUID**, not the display name |
| `duration`, `aspect_ratio`, `seed` | int / string / int | optional |

Tips: high-quality, well-lit start frames; start with 5s clips; `camera_fixed: true` (param) for subject-only animation without camera movement.

## POST /v1/speak/higgsfield

| param | type | notes |
|---|---|---|
| `input_image` | `{type, image_url}` | avatar/portrait, public URL |
| `input_audio` | `{type, audio_url}` | **WAV only**, public URL |
| `prompt` | string | delivery style, e.g. "professional presentation" |
| `quality` | string | `"mid"` (faster) or `"high"` (best) — official SpeakVideoQuality values |
| `duration` | int | seconds: `5`, `10` or `15` — official SpeakDuration values |

## GET /v1/job-sets/{job_set_id}

Response:

```json
{
  "id": "uuid",
  "type": "text2image_soul | image2video",
  "jobs": [
    {
      "id": "uuid",
      "status": "queued | in_progress | completed | failed | nsfw | canceled",
      "results": {
        "raw": { "type": "...", "url": "https://..." },
        "min": { "type": "...", "url": "https://..." }
      }
    }
  ],
  "input_params": {}
}
```

`raw` = full quality result; `min` = thumbnail/preview. Download promptly — result URLs are temporary CDN links.

## Discovery endpoints

- `GET /v1/text2image/soul-styles` → Soul style presets `[{id, name, ...}]`. Cache ids; pass with `--style-id`.
- `GET /v1/motions` → DoP motion presets `[{id, name, ...}]`. Pass with `--motion "id:strength"`.

## Characters (SoulIds / custom references)

Custom character references for consistent faces across generations (paths verified against the official higgsfield-js SDK source):
- `POST /v1/custom-references` with `{name, input_images: [{type:"image_url", image_url}, ...]}` → returns SoulId (async, poll like a job set).
- `GET /v1/custom-references/list?page=1&page_size=10` → list SoulIds.
- Use the id via `t2i --character-id`.

## Status lifecycle & errors

Job statuses: `queued` → `in_progress` (cannot cancel) → `completed` | `failed` | `nsfw`. On `failed`/`nsfw`, credits are refunded automatically.

HTTP errors:
- 401 — bad credentials
- 402 — insufficient credits (top up at cloud.higgsfield.ai)
- 429 — rate limited; apply exponential backoff
- 400 — invalid params (check size strings, required fields)

## Best practices

1. Iterate at 720p / dop-turbo, finalize at 1080p / dop-standard.
2. Cache style and motion ids at session start instead of refetching per generation.
3. For production/batch, prefer `webhook` over polling; respect rate limits with backoff.
4. Never commit credentials to files or prompts — env vars only.
5. Docs: https://docs.higgsfield.ai — API status: https://status.higgsfield.ai
