---
name: dancehorse
description: >-
  DanceHorse AI video API integration guide for short-drama, animated-drama,
  commerce, and creative-tool developers. Use when writing code that calls
  api.dancehorse.ai, debugging DanceHorse API issues, checking credits or usage,
  choosing the right video model for a task, or preparing Apifox-first API tests.
  Also covers image, audio, chat, embeddings, reranking, and compatibility
  endpoints when a scene pack requires them.
---

DanceHorse AI is a developer-facing API at **https://api.dancehorse.ai** for
turning AI video models into production workflows: model selection, video
generation, credits, usage logs, and repeatable scene packs for short drama,
animated drama, and commerce.

The current public integration surface is:

- **GitHub + Skills / Scene Packs** for developer trust and repeatable examples
- **Apifox-first Try API** for manual testing and parameter inspection
- **Credits / usage / recharge** for first-purchase and repeat-purchase loops

Do not present this public skill as an account pool, relay product, reseller, or
internal control-plane product. Private supply logic, commerce code, and
attribution infrastructure remain in the hosted product.

## Authentication

All API calls use Bearer token auth:

```text
Authorization: Bearer <DANCEHORSE_API_KEY>
```

Optional header `X-User-Id` may be used by a host application for sub-user usage
segmentation.

## API Key Discovery

When writing or executing code that calls DanceHorse, resolve the API key in
this order:

1. **Environment variable** — check `DANCEHORSE_API_KEY` in the process env or
   `.env` file.
2. **Project config** — look for `.dancehorse.json` in the project root:
   ```json
   { "api_key": "dh_your_key_here", "base_url": "https://api.dancehorse.ai" }
   ```
3. **Existing code** — search for `dancehorse` or `api.dancehorse.ai` in the
   project to find existing config references.
4. **Auto-login** — if no key is found, run the login script:
   ```bash
   python scripts/login.py
   python scripts/login.py --provider google
   python scripts/login.py --password
   ```

When generating code, always use environment variables such as
`process.env.DANCEHORSE_API_KEY` or `os.environ["DANCEHORSE_API_KEY"]`. Never
hardcode API keys.

## Quick Routing

| Task | Endpoint | Details |
|------|----------|---------|
| Video generation | `POST /api/v1/video/generations` | <references/video.md> |
| Image generation | `POST /api/v1/images/generations` | <references/image.md> |
| Text-to-speech / audio | `POST /api/v1/audio/speech` | <references/audio.md> |
| Chat completions | `POST /api/v1/chat/completions` | <references/text.md> |
| Embeddings | `POST /api/v1/embeddings` | <references/text.md> |
| Reranking | `POST /api/v1/rerank` | <references/text.md> |
| Balance, bills, recharge | `GET /api/v1/balance`, `/api/v1/bills` | <references/account.md> |
| Debugging & errors | Common issues and solutions | <references/debugging.md> |

Read the relevant reference file before writing integration code.

## SDK Compatibility

DanceHorse AI is OpenAI SDK compatible for supported OpenAI-format endpoints.
Point the SDK to `https://api.dancehorse.ai/v1` and use the DanceHorse API key:

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://api.dancehorse.ai/v1",
    api_key=os.environ["DANCEHORSE_API_KEY"],
)
```

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  baseURL: "https://api.dancehorse.ai/v1",
  apiKey: process.env.DANCEHORSE_API_KEY,
});
```

## API Format Compatibility

In addition to OpenAI-format endpoints, DanceHorse may expose compatibility
routes for scene-pack needs:

- Claude Messages API: `POST /api/claude/v1/messages`
- Gemini generateContent: `POST /api/gemini/v1/models/{model}:generateContent`

Check the console or model list before relying on compatibility routes in
production.

## Response Enrichment

Successful API responses may include a public usage or cost summary when the
endpoint supports it:

```json
{
  "cost": {
    "amount": 0.0012,
    "usage": { "input_tokens": 150, "output_tokens": 42 }
  }
}
```

For video workflows, use the bill and task history endpoints to build a visible
cost and retry loop for creators.

## Key Documentation

- [Console](https://console.dancehorse.ai/) — manage API keys, credits, usage,
  and recharge
- [API Guide EN](https://www.dancehorse.ai/guide-en.html)
- [API Guide ZH](https://www.dancehorse.ai/guide.html)
