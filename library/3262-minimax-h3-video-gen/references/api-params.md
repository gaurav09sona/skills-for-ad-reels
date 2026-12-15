# MiniMax H3 Parameter Reference

## Shared

| Parameter | Type | Required | Default | Limits |
|---|---|---:|---|---|
| `model` | string | yes | workflow-specific | One of the three documented MiniMax H3 IDs |
| `prompt` | string | yes | none | Non-empty; recommended <=500 Chinese characters or <=1,000 English words |
| `duration` | integer | no | `5` | 5-15 seconds |
| `quality` | string | no | `2k` | `2k` only; `768p` is unavailable |
| `aspect_ratio` | string | no | `adaptive` | `adaptive`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16` |
| `callback_url` | URI | no | none | HTTPS only; <=2048 characters; no private IP targets |

## Text-to-Video

Model: `minimax-h3-text-to-video`

No media parameters are accepted.

## Image-to-Video

Model: `minimax-h3-image-to-video`

| Parameter | Type | Required | Limits |
|---|---|---:|---|
| `image_start` | URI | conditional | At least one start/end image is required |
| `image_end` | URI | conditional | Last-frame-only input is supported |

Images: JPG/JPEG/PNG/WEBP/HEIC/HEIF, <=30 MB, width and height 256-5760 px,
aspect ratio 0.4-2.5. The input image controls output ratio.

## Reference-to-Video

Model: `minimax-h3-reference-to-video`

| Parameter | Type | Required | Limits |
|---|---|---:|---|
| `image_urls` | URI[] | conditional | <=9; at least one image or video is required |
| `video_urls` | URI[] | conditional | <=3; 2-15s each, <=15s total, <=50 MB each |
| `audio_urls` | URI[] | no | <=3; 2-15s each, <=15s total, <=15 MB each |

Audio cannot be the only reference. Refer to array items in prompts as `Image
1`, `Video 1`, and `Audio 1`.
