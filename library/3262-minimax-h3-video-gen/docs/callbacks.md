# Callbacks

Set an HTTPS URL in the create request:

```json
{
  "model": "minimax-h3-text-to-video",
  "prompt": "A cinematic macro shot of a glass frog",
  "duration": 5,
  "quality": "2k",
  "aspect_ratio": "16:9",
  "callback_url": "https://your-domain.example/webhooks/minimax-h3"
}
```

Documented delivery behavior:

- Triggered when the task completes or fails.
- Sent after billing confirmation.
- Response body matches the task-query response format.
- Receiver timeout is 10 seconds.
- A 2xx response acknowledges delivery.
- Failed delivery is retried up to three times, after 1, 2, and 4 seconds.
- Only HTTPS is accepted.
- Private IP destinations are prohibited.
- URL length is limited to 2048 characters.

Example completed payload:

```json
{
  "id": "task-unified-1774857405-abc123",
  "model": "minimax-h3-text-to-video",
  "object": "video.generation.task",
  "progress": 100,
  "results": [
    "https://example.com/generated-video.mp4"
  ],
  "status": "completed",
  "task_info": {
    "can_cancel": false
  },
  "type": "video"
}
```

Verify the task ID belongs to your account, make processing idempotent, and store
the task ID so polling can recover from callback delivery failure.
