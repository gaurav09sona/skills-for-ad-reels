# Debugging & Common Issues

## Authentication errors

**401 Unauthorized**: API key is missing, invalid, or expired.
- Check `Authorization: Bearer <key>` header is set correctly
- Verify key at https://console.dancehorse.ai/
- Regenerate key if needed via the console

**403 Forbidden**: Account may be suspended or registration disabled.
- Check balance — some endpoints require positive balance

## Insufficient balance

**402 Payment Required**: Account balance is too low.
- Check balance: `GET /api/v1/balance`
- Top up via console or Stripe checkout endpoint

## Model not found

**404 / Model not found**: The model ID doesn't exist or isn't mapped to an active channel.
- List available models: `GET /api/v1/models`
- Check model status is `"active"`
- Verify modality matches endpoint (don't use a video model for chat)

## Timeout on video generation

Video generation can take up to 600 seconds. If your request times out:
- Set HTTP client timeout to 600s+ (e.g., `timeout=600` in httpx/requests)
- The task continues server-side even if your client disconnects
- Check task status later: `GET /api/v1/video/tasks/{task_id}`

## Wrong endpoint for modality

Each modality has a specific endpoint:

| Modality | Endpoint |
|----------|----------|
| Text/chat | `/api/v1/chat/completions` |
| Image | `/api/v1/images/generations` |
| Video | `/api/v1/video/generations` |
| Audio/TTS | `/api/v1/audio/speech` |
| Embedding | `/api/v1/embeddings` |
| Rerank | `/api/v1/rerank` |

Sending a video model to `/api/v1/chat/completions` will fail.

## Streaming issues

- SSE streaming only works with `/api/v1/chat/completions` (OpenAI format)
- Claude and Gemini format endpoints do **not** support streaming
- Ensure your HTTP client handles `text/event-stream` content type

## Image-to-video: missing img_url

Models with `i2v`, `kf2v`, `animate`, `r2v`, or `reference` in the name require the `img_url` field. Omitting it will cause an error.

```json
{
  "model": "wan2.7-i2v",
  "prompt": "The person starts walking",
  "img_url": "https://example.com/frame.jpg",  // REQUIRED for i2v models
  "duration": 5
}
```

## Rate limiting

**429 Too Many Requests**: You've hit per-customer RPM or TPM limits.
- Reduce request frequency
- Contact support to increase limits

## Cost object missing

If the `cost` object is absent from the response, the request may have hit an upstream error. Check the error message in the response body.

## Debugging checklist

1. Is the `Authorization` header set? (`Bearer dh-xxx`)
2. Is the API key valid? (check at console.dancehorse.ai)
3. Is the balance sufficient? (`GET /api/v1/balance`)
4. Is the model ID correct? (`GET /api/v1/models`)
5. Is the endpoint correct for the modality?
6. Is the request body valid JSON with a `model` field?
7. For video: is timeout set to 600s?
8. For i2v: is `img_url` provided?

## Error response format

```json
{
  "error": {
    "message": "Description of what went wrong",
    "type": "invalid_request_error",
    "code": "model_not_found"
  }
}
```
