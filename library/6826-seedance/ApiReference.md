# Seedance API Reference

## Provider: fal.ai

**Authentication:** `FAL_KEY` environment variable (get key at https://fal.ai/dashboard/keys)

## Endpoints

### Text-to-Video (Current: v1.5 Pro)
```
fal-ai/bytedance/seedance/v1.5/pro/text-to-video
```

### Image-to-Video (Current: v1.5 Pro)
```
fal-ai/bytedance/seedance/v1.5/pro/image-to-video
```

### Future: Seedance 2.0
When available on fal.ai, endpoints will likely be:
```
fal-ai/bytedance/seedance/v2/text-to-video
fal-ai/bytedance/seedance/v2/image-to-video
```

## Parameters

### Text-to-Video

| Parameter | Type | Required | Default | Values |
|-----------|------|----------|---------|--------|
| `prompt` | string | YES | - | Descriptive text |
| `aspect_ratio` | string | no | "16:9" | "21:9", "16:9", "4:3", "1:1", "3:4", "9:16" |
| `resolution` | string | no | "720p" | "480p", "720p", "1080p" |
| `duration` | string | no | "5" | "4" through "12" (STRING, not number) |
| `seed` | number | no | -1 | Any integer, -1 for random |
| `generate_audio` | boolean | no | true | Native audio-visual sync |
| `camera_fixed` | boolean | no | false | Lock camera position |
| `enable_safety_checker` | boolean | no | true | Content filter |

### Image-to-Video (additional params)

| Parameter | Type | Required | Default | Notes |
|-----------|------|----------|---------|-------|
| `image_url` | string | YES | - | URL or data URI of source image |
| `end_image_url` | string | no | - | Optional ending frame |

## Response Format

```json
{
  "video": {
    "url": "https://v3b.fal.media/files/.../video.mp4",
    "content_type": "video/mp4",
    "file_name": "video.mp4",
    "file_size": 1234567
  },
  "seed": 42
}
```

## SDK Usage

```typescript
import { fal } from "@fal-ai/client";

const result = await fal.subscribe("fal-ai/bytedance/seedance/v1.5/pro/text-to-video", {
  input: {
    prompt: "A cat walking through a neon alley",
    resolution: "720p",
    duration: "5",
    generate_audio: true,
  },
  logs: true,
  onQueueUpdate: (update) => {
    if (update.status === "IN_PROGRESS") {
      update.logs?.forEach((log) => console.log(log.message));
    }
  },
});

// result.data.video.url -> download this
```

## Pricing

Approximate fal.ai pricing for Seedance:
- 480p: ~$0.10/min
- 720p: ~$0.25/min
- 1080p: ~$0.50/min

## Seedance 2.0 Capabilities (when available)

Features coming with v2.0 API:
- Up to 12 multimodal reference inputs (9 images + 3 videos + 3 audio)
- 2K native resolution
- Up to 15 second duration
- Multi-shot narrative generation
- Motion/camera transfer from reference videos
- Audio reference matching

## Sources

- fal.ai Text-to-Video: https://fal.ai/models/fal-ai/bytedance/seedance/v1.5/pro/text-to-video/api
- fal.ai Image-to-Video: https://fal.ai/models/fal-ai/bytedance/seedance/v1.5/pro/image-to-video/api
- fal.ai SDK: https://github.com/fal-ai/fal-js
