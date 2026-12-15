# Image Generation

**Endpoint:** `POST /api/v1/images/generations`

DanceHorse proxies image generation requests to upstream vendors (Alibaba Bailian/DashScope, MiniMax, Tencent, Volcengine). Async tasks are polled automatically.

## Request

```json
{
  "model": "wanx2.1-t2i",
  "prompt": "A futuristic cityscape at sunset, photorealistic",
  "n": 1,
  "size": "1024x1024"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model` | string | Yes | Model ID |
| `prompt` | string | Yes | Image description |
| `n` | int | No | Number of images (default 1) |
| `size` | string | No | Resolution, e.g. `"1024x1024"`, `"512x512"` |
| `negative_prompt` | string | No | What to avoid in the image |

## Response

```json
{
  "id": "chatcmpl-xxx",
  "choices": [{
    "message": {
      "content": [{"type": "image_url", "image_url": {"url": "https://..."}}]
    }
  }],
  "cost": {
    "amount": 0.04,
    "usage": { "image_count": 1 }
  }
}
```

## Available models

Use `GET /api/v1/models?modality=image` to list current models.

## Code examples

### Python (OpenAI SDK)

```python
from openai import OpenAI

client = OpenAI(base_url="https://api.dancehorse.ai/v1", api_key="dh-xxx")

response = client.images.generate(
    model="wanx2.1-t2i",
    prompt="A product photo of sneakers on white background",
    n=1,
    size="1024x1024"
)
image_url = response.data[0].url
```

### cURL

```bash
curl -X POST https://api.dancehorse.ai/api/v1/images/generations \
  -H "Authorization: Bearer dh-xxx" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "wanx2.1-t2i",
    "prompt": "E-commerce product photo, studio lighting",
    "n": 1,
    "size": "1024x1024"
  }'
```

## Billing

- Billed per image generated
- Cost returned in `cost.amount` and `cost.usage.image_count`
- Failed generations are not charged
