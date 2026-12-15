# Audio / Text-to-Speech

**Endpoints:**
- `POST /api/v1/audio/speech` (OpenAI TTS compatible)
- `POST /api/v1/audio/generations` (alternative path)

## Request

```json
{
  "model": "cosyvoice-v2",
  "input": "Hello, welcome to our store!",
  "voice": "alloy",
  "response_format": "mp3",
  "speed": 1.0
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model` | string | Yes | TTS model ID |
| `input` | string | Yes | Text to synthesize |
| `voice` | string | No | Voice preset (model-dependent) |
| `response_format` | string | No | Output format: `"mp3"`, `"wav"`, `"opus"`, `"flac"` |
| `speed` | float | No | Playback speed (0.25–4.0, default 1.0) |

## Response

Returns audio binary data with appropriate `Content-Type` header, plus a `cost` object.

## Available models

Use `GET /api/v1/models?modality=audio` to list current models.

## Code examples

### Python (OpenAI SDK)

```python
from openai import OpenAI

client = OpenAI(base_url="https://api.dancehorse.ai/v1", api_key="dh-xxx")

response = client.audio.speech.create(
    model="cosyvoice-v2",
    voice="alloy",
    input="欢迎来到我们的店铺！今天有特别优惠活动。"
)
response.stream_to_file("output.mp3")
```

### Python (httpx, save to file)

```python
import httpx

resp = httpx.post(
    "https://api.dancehorse.ai/api/v1/audio/speech",
    headers={"Authorization": "Bearer dh-xxx"},
    json={
        "model": "cosyvoice-v2",
        "input": "Hello world",
        "voice": "alloy"
    },
    timeout=60
)
with open("output.mp3", "wb") as f:
    f.write(resp.content)
```

### cURL

```bash
curl -X POST https://api.dancehorse.ai/api/v1/audio/speech \
  -H "Authorization: Bearer dh-xxx" \
  -H "Content-Type: application/json" \
  -d '{"model": "cosyvoice-v2", "input": "Hello world"}' \
  --output output.mp3
```

## Billing

- Billed per character or per audio second (model-dependent)
- Cost included in response headers or `cost` object
