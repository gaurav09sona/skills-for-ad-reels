# Task Lifecycle

MiniMax H3 generation is asynchronous.

```text
POST /v1/videos/generations
        |
        v
pending -> processing -> completed
                    \-> failed
```

## Create

The create response contains a task ID:

```json
{
  "id": "task-unified-1774857405-abc123",
  "model": "minimax-h3-text-to-video",
  "object": "video.generation.task",
  "progress": 0,
  "status": "pending",
  "task_info": {
    "can_cancel": false,
    "estimated_time": 165,
    "video_duration": 5
  },
  "type": "video",
  "usage": {
    "billing_rule": "per_second",
    "credits_reserved": 50,
    "user_group": "default"
  }
}
```

The numeric values above illustrate the documented response shape; they are not
a price quote. Treat the real response and dashboard billing as authoritative.

## Poll

```bash
curl --fail-with-body --silent --show-error \
  "https://api.evolink.ai/v1/tasks/${TASK_ID}" \
  -H "Authorization: Bearer ${EVOLINK_API_KEY}"
```

Poll every 10 seconds. Use a bounded client timeout (the included script defaults
to 15 minutes). A local timeout does not cancel the remote task. Resume using the
same task ID rather than resubmitting.

## Complete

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

Download the final asset within 24 hours.

## Failed

```json
{
  "id": "task-unified-1774857405-abc123",
  "status": "failed",
  "error": {
    "code": "content_policy_violation",
    "message": "Content policy violation.",
    "type": "task_error"
  }
}
```

Do not retry automatically until the error is classified. If the create request
already returned a task ID, retrying the create request can spend credits twice.

## Callback alternative

Provide `callback_url` on create to receive the same task-detail body after the
task completes or fails and billing is confirmed. Keep polling available as a
fallback if callback delivery fails.
