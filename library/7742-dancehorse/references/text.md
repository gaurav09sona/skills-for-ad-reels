# Text / Chat / Embeddings / Rerank

## Chat Completions

**Endpoint:** `POST /api/v1/chat/completions`

Standard OpenAI Chat Completions API. Supports streaming via SSE.

```python
from openai import OpenAI

client = OpenAI(base_url="https://api.dancehorse.ai/v1", api_key="dh-xxx")

response = client.chat.completions.create(
    model="qwen-plus",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Explain quantum computing in simple terms"}
    ],
    temperature=0.7,
    max_tokens=1024,
    stream=False
)
print(response.choices[0].message.content)
```

### Streaming

```python
stream = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True
)
for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### Model-specific routing

You can also use the wildcard path: `POST /api/v1/{model_name}/chat/completions`

```bash
curl -X POST https://api.dancehorse.ai/api/v1/qwen-plus/chat/completions \
  -H "Authorization: Bearer dh-xxx" \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Hello"}]}'
```

## Embeddings

**Endpoint:** `POST /api/v1/embeddings`

```python
response = client.embeddings.create(
    model="text-embedding-v3",
    input="The quick brown fox jumps over the lazy dog"
)
vector = response.data[0].embedding
```

## Reranking

**Endpoint:** `POST /api/v1/rerank`

```python
import httpx

resp = httpx.post(
    "https://api.dancehorse.ai/api/v1/rerank",
    headers={"Authorization": "Bearer dh-xxx"},
    json={
        "model": "gte-rerank",
        "query": "machine learning",
        "documents": ["AI is great", "The weather is nice", "Deep learning is a subset of ML"]
    }
)
```

## Claude-format endpoint

**Endpoint:** `POST /api/claude/v1/messages`

For clients that speak Claude Messages API format. No streaming support.

```python
import httpx

resp = httpx.post(
    "https://api.dancehorse.ai/api/claude/v1/messages",
    headers={"Authorization": "Bearer dh-xxx"},
    json={
        "model": "claude-3-sonnet-20240229",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": "Hello"}],
        "system": "You are helpful"
    }
)
```

## Gemini-format endpoint

**Endpoint:** `POST /api/gemini/v1/models/{model}:generateContent`

For clients that speak Gemini format. No streaming support.

```python
import httpx

resp = httpx.post(
    "https://api.dancehorse.ai/api/gemini/v1/models/gemini-pro:generateContent",
    headers={"Authorization": "Bearer dh-xxx"},
    json={
        "contents": [{"role": "user", "parts": [{"text": "Hello"}]}],
        "generationConfig": {"maxOutputTokens": 1024, "temperature": 0.7}
    }
)
```

## Available models

Use `GET /api/v1/models?modality=text` for chat models, `modality=embedding` for embeddings, `modality=rerank` for rerankers.

## Billing

- Chat/completions: per token (input + output)
- Embeddings: per token
- Rerank: per query
- Cost always returned in `cost.amount` and `cost.usage`
