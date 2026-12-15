# Seedance 2.5 Parameter Reference

## Shared

| Field | Type | Values / constraints |
|---|---|---|
| `model` | string | Exact text, image, or reference model ID |
| `prompt` | string | Required; maximum 10,000 tokens |
| `duration` | integer | 4 to 30; default 5 |
| `quality` | string | `480p`, `720p`; default `720p` |
| `aspect_ratio` | string | `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `21:9`, `adaptive` |
| `output_format` | string | `mp4`, `mov`; default `mp4` |
| `generate_audio` | boolean | Default true |
| `content_filter` | boolean | Default true; false is documented at 1.1x billing |
| `callback_url` | string | Optional HTTPS URL, maximum 2048 characters, no private networks |

## Text-to-Video

- Model: `seedance-2.5-text-to-video`
- No media arrays
- Optional: `model_params.web_search`

## Image-to-Video

- Model: `seedance-2.5-image-to-video`
- `image_urls`: required, one or two public JPEG, PNG, or WebP URLs
- Each image: up to 30 MB, 300 to 6000 px, ratio 0.4 to 2.5
- One image is the first frame; two images are first and last frames

## Reference-to-Video

- Model: `seedance-2.5-reference-to-video`
- At least one of `image_urls`, `video_urls`, or `audio_urls`
- Images: up to 30
- Videos: up to 10, 2 to 30 seconds each, 30 seconds total, 24 to 60 FPS, up to 200 MB each
- Audio: up to 10, 2 to 30 seconds each, 30 seconds total, up to 15 MB each
- Use `@image1`, `@video1`, and `@audio1` to map prompt instructions to URL order
- Use public URLs; Base64 media is unsupported

## Shared Media Notes

- Total request body is documented with a 64 MB limit
- URLs must be directly accessible by the EvoLink server
- Reference inputs can guide generation, video editing, and video extension
