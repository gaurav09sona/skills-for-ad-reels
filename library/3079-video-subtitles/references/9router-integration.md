# 9router API Integration Notes

## Response Format

9router returns SSE (Server-Sent Events) format, not standard JSON.

**Response body:**
```
data: {"id":"...","choices":[{"finish_reason":"stop","index":0,"message":{"content":"...","role":"assistant"}}]}
```

**How to parse:**
```python
import json

resp_text = response.text
if resp_text.startswith("data: "):
    resp_text = resp_text[6:]
content = json.loads(resp_text)["choices"][0]["message"]["content"]
```

**NOT:** `response.json()` — this fails because the response starts with `data: `.

## Available Models

```bash
curl https://rk7xybk.abc-tunnel.us/v1/models \
  -H "Authorization: Bearer sk-..."
```

Returns:
- `mimo/mimo-v2.5-pro`
- `mimo/mimo-v2.5`
- `mimo/mimo-v2-omni`
- `mimo/mimo-v2-flash`

## Test Connection

```python
import requests

response = requests.post(
    "https://rk7xybk.abc-tunnel.us/v1/chat/completions",
    headers={
        "Authorization": "Bearer sk-...",
        "Content-Type": "application/json",
    },
    json={
        "model": "mimo/mimo-v2.5",
        "messages": [{"role": "user", "content": "Hello"}],
        "max_tokens": 50,
    },
    timeout=30,
)
# response.text starts with "data: " prefix
```

## Common Errors

- **400 "Param Incorrect"** — Wrong model name. Use `mimo/mimo-v2.5` not `mimo-v2-pro`.
- **404 "No active credentials"** — Model not available on this provider.
- **Rate limiting** — Add delays between requests. Use exponential backoff on 429.
