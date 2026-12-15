# Seedance 2.5 API Reference

## Authentication

Send `Authorization: Bearer ${EVOLINK_API_KEY}` to every API endpoint

Validate a key without creating a task:

```http
GET https://api.evolink.ai/v1/credits
```

## Create Video Task

```http
POST https://api.evolink.ai/v1/videos/generations
Content-Type: application/json
```

## Variant Matrix

| Mode | Model | Required media | Unsupported |
|---|---|---|---|
| Text | `seedance-2.5-text-to-video` | None | `image_urls`, `video_urls`, `audio_urls` |
| Image | `seedance-2.5-image-to-video` | `image_urls`, one or two | `video_urls`, `audio_urls`, `model_params.web_search` |
| Reference | `seedance-2.5-reference-to-video` | At least one media array | `model_params.web_search`, Base64 media |

## Shared Request Fields

| Field | Type | Required | Allowed / default |
|---|---|---:|---|
| `model` | string | yes | Exact model ID from the matrix |
| `prompt` | string | yes | Up to 10,000 tokens |
| `duration` | integer | no | 4 to 30; default 5 |
| `quality` | string | no | `480p`, `720p`; default `720p` |
| `aspect_ratio` | string | no | `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `21:9`, `adaptive` |
| `output_format` | string | no | `mp4`, `mov`; default `mp4` |
| `generate_audio` | boolean | no | Default true |
| `content_filter` | boolean | no | Default true; false has a documented 1.1x multiplier |
| `callback_url` | string | no | HTTPS, maximum 2048 characters, no private IP targets |

## Text-Only Field

```json
{
  "model_params": {
    "web_search": true
  }
}
```

## Image Inputs

- One image: first-frame image-to-video
- Two images: first and last frames
- Formats: JPEG, PNG, WebP
- Each image: up to 30 MB, dimensions 300 to 6000 px, width/height ratio 0.4 to 2.5

## Reference Inputs

- `image_urls`: 1 to 30 when present
- `video_urls`: 1 to 10 when present; 2 to 30 seconds each; 30 seconds total; 24 to 60 FPS; up to 200 MB each
- `audio_urls`: 1 to 10 when present; 2 to 30 seconds each; 30 seconds total; up to 15 MB each
- At least one media array is required
- Use public URLs and tags such as `@image1`, `@video1`, and `@audio1`

## Query Task

```http
GET https://api.evolink.ai/v1/tasks/{task_id}
```

Statuses are `pending`, `processing`, `completed`, and `failed`. Completed tasks contain `results`; failed tasks contain a task-level `error`

## Official Sources

- [Text-to-Video](https://evolink.ai/docs/en/api-manual/video-series/seedance2.5/seedance-2.5-text-to-video)
- [Image-to-Video](https://evolink.ai/docs/en/api-manual/video-series/seedance2.5/seedance-2.5-image-to-video)
- [Reference-to-Video](https://evolink.ai/docs/en/api-manual/video-series/seedance2.5/seedance-2.5-reference-to-video)
