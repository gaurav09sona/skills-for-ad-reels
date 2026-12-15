# Video Generation

**Endpoint:** `POST /api/v1/video/generations`

Video generation is the core DanceHorse workflow. Use it for short-drama tests,
animated-drama shots, product clips, and creative-tool prototypes.

The service may run jobs asynchronously behind the scenes, but the public API is
designed to make simple workflows easy to call. For production systems, set a
long request timeout and store the returned task or bill metadata for usage
tracking.

## Request

```json
{
  "model": "seedance-2.0-720p",
  "prompt": "A product spinning on a white background, cinematic lighting",
  "duration": 5,
  "size": "9:16",
  "img_url": "https://example.com/image.jpg"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model` | string | Yes | Model ID. Use `GET /api/v1/models?modality=video` for current IDs. |
| `prompt` | string | Yes | Text description of the video. |
| `duration` | int | No | Video length in seconds. Availability is model-dependent. |
| `size` | string | No | Aspect ratio such as `"16:9"`, `"9:16"`, or `"1:1"`. |
| `img_url` | string | No | Reference image URL for image-to-video models. |

## Response

```json
{
  "id": "video_task_xxx",
  "choices": [{
    "message": {
      "content": [{"type": "video_url", "video_url": {"url": "https://..."}}]
    }
  }],
  "cost": {
    "amount": 0.15,
    "usage": { "duration_seconds": 5 }
  }
}
```

## Current Video SKU Pattern

Always call `GET /api/v1/models?modality=video` before hardcoding IDs. Public
model IDs may change as providers, resolutions, and availability change.

Common public-facing SKU pattern:

| Model ID pattern | Best use | Notes |
|------------------|----------|-------|
| `seedance-2.0-720p` | Low-friction entry, tests, short-drama drafts | Good for cost-sensitive iteration. |
| `seedance-2.0-1080p` | Higher-trust production clips | Use when quality and resolution matter more. |
| `happyhorse-1.0-1080p` | Margin-positive creative tests where it performs well | Validate task fit before recommending broadly. |

The selection rule should be task-based rather than leaderboard-based:

- For short-drama drafts: optimize for accepted cost, retry rate, and speed.
- For commerce clips: optimize product consistency and controllable camera
  motion.
- For animated drama: optimize style consistency and character persistence.
- For production 1080p: show users the real per-second cost and expected retry
  budget before they recharge.

## Code Examples

### Python with httpx

```python
import os
import httpx

resp = httpx.post(
    "https://api.dancehorse.ai/api/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['DANCEHORSE_API_KEY']}"},
    json={
        "model": "seedance-2.0-720p",
        "prompt": "A cat dancing in the rain, handheld cinematic shot",
        "duration": 5,
        "size": "9:16"
    },
    timeout=600
)
resp.raise_for_status()
data = resp.json()
video_url = data["choices"][0]["message"]["content"][0]["video_url"]["url"]
```

### cURL

```bash
curl -X POST https://api.dancehorse.ai/api/v1/video/generations \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.0-720p",
    "prompt": "A product showcase with smooth rotation",
    "duration": 5,
    "size": "16:9"
  }'
```

### Image-to-Video

```python
import os
import requests

response = requests.post(
    "https://api.dancehorse.ai/api/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['DANCEHORSE_API_KEY']}"},
    json={
        "model": "seedance-2.0-720p",
        "prompt": "The person starts walking forward",
        "img_url": "https://example.com/reference.jpg",
        "duration": 5,
        "size": "9:16"
    },
    timeout=600
)
```

## Billing and Usage

- Video usage is normally metered by generated seconds and model SKU.
- Cost summaries are returned when the endpoint supports them.
- Production apps should show users balance, task status, retry count, and bill
  history rather than hiding generation cost.
- If a generation fails, check the response and bill/task history before
  retrying automatically.

## Task History

```text
GET /api/v1/video/tasks?page=1&page_size=20
GET /api/v1/video/tasks/{task_id}
```

## Important Notes

- Set HTTP timeout to **600 seconds** for long generations.
- The `model` field determines the requested SKU.
- Store model ID, prompt version, duration, size, source image URL, and output URL
  if your workflow needs compliance or retry analysis.
