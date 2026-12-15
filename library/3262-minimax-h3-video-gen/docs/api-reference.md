# MiniMax H3 API Reference

## Shared contract

- Base URL: `https://api.evolink.ai`
- Create: `POST /v1/videos/generations`
- Query: `GET /v1/tasks/{task_id}`
- Availability preflight: `GET /v1/models`
- Authentication: `Authorization: Bearer $EVOLINK_API_KEY`
- Lifecycle: asynchronous, with optional HTTPS callback
- Duration: integer from `5` through `15`; default `5`
- Quality: `2k` only
- Aspect ratio: `adaptive`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`
- Result retention: 24 hours
- Cancellation: unsupported; `task_info.can_cancel` is always `false`

All create requests used by this package also send:

```text
X-EvoLink-Source: skill
X-EvoLink-Skill: minimax-h3-video-gen
X-EvoLink-Package: evolink-minimax-h3-skill
X-EvoLink-Campaign: minimax-h3-video-gen
X-EvoLink-Touchpoint: first_run or usage
```

## Variant matrix

| Workflow | Model ID | Required input | Unsupported or ignored |
|---|---|---|---|
| Text-to-Video | `minimax-h3-text-to-video` | Non-empty `prompt` | `image_start`, `image_end`, `image_urls`, `video_urls`, `audio_urls` |
| Image-to-Video | `minimax-h3-image-to-video` | Non-empty `prompt`; at least one of `image_start` or `image_end` | `image_urls`, `video_urls`, `audio_urls`; supplied ratio is treated as `adaptive` |
| Reference-to-Video | `minimax-h3-reference-to-video` | Non-empty `prompt`; at least one reference image or video | `image_start`, `image_end`; audio-only input |

## Text-to-Video

```json
{
  "model": "minimax-h3-text-to-video",
  "prompt": "A cinematic macro shot of a glass frog breathing on a rain-covered leaf",
  "duration": 5,
  "quality": "2k",
  "aspect_ratio": "16:9"
}
```

The prompt supports Chinese and English. The source documentation recommends no
more than 500 Chinese characters or 1,000 English words.

## Image-to-Video

First frame:

```json
{
  "model": "minimax-h3-image-to-video",
  "prompt": "The camera slowly pushes in as the scene comes alive",
  "image_start": "https://example.com/first-frame.jpg",
  "duration": 5,
  "quality": "2k",
  "aspect_ratio": "adaptive"
}
```

First and last frame:

```json
{
  "model": "minimax-h3-image-to-video",
  "prompt": "A smooth transition between the two scenes",
  "image_start": "https://example.com/first-frame.jpg",
  "image_end": "https://example.com/last-frame.jpg",
  "duration": 6,
  "quality": "2k",
  "aspect_ratio": "adaptive"
}
```

Accepted image formats are JPG, JPEG, PNG, WEBP, HEIC, and HEIF. Each image may
be up to 30 MB; width and height must be 256-5760 px and aspect ratio 0.4-2.5.
The input image determines the output ratio.

## Reference-to-Video

```json
{
  "model": "minimax-h3-reference-to-video",
  "prompt": "Keep the appearance from Image 1, follow the camera movement of Video 1, and use the voice timbre of Audio 1.",
  "image_urls": ["https://example.com/character.jpg"],
  "video_urls": ["https://example.com/movement.mp4"],
  "audio_urls": ["https://example.com/voice.mp3"],
  "duration": 5,
  "quality": "2k",
  "aspect_ratio": "adaptive"
}
```

Limits:

- Up to 9 reference images.
- Up to 3 reference videos.
- Up to 3 reference audio clips.
- At least one image or video is required; audio-only input is invalid.
- Video: MP4 or MOV, H.264/H.265 video, AAC/MP3 audio, up to 50 MB each,
  2-15 seconds each and 15 seconds total, 23.976-60 fps.
- Audio: WAV or MP3, up to 15 MB each, 2-15 seconds each and 15 seconds total.
- Reference-video duration affects billing.

Refer to items in the prompt as `Image 1`, `Video 1`, or `Audio 1`, following
their order in each URL array.

## Optional callback

```json
{
  "callback_url": "https://your-domain.example/webhooks/minimax-h3"
}
```

Only HTTPS is accepted. Private IP destinations are prohibited and the URL may
not exceed 2048 characters.

## Source pages

- [Text-to-Video](https://evolink.ai/docs/en/api-manual/video-series/minimax/minimax-h3-text-to-video)
- [Image-to-Video](https://evolink.ai/docs/en/api-manual/video-series/minimax/minimax-h3-image-to-video)
- [Reference-to-Video](https://evolink.ai/docs/en/api-manual/video-series/minimax/minimax-h3-reference-to-video)
- [Task status](https://evolink.ai/docs/en/api-manual/task-management/get-task-detail)
