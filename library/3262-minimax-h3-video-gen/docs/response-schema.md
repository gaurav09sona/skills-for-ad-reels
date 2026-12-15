# Response Schema

## Create response

| Field | Type | Meaning |
|---|---|---|
| `created` | integer | Unix task creation timestamp |
| `id` | string | Task ID used for polling |
| `model` | string | Actual model ID |
| `object` | string | `video.generation.task` |
| `progress` | integer | 0-100 |
| `status` | string | `pending`, `processing`, `completed`, or `failed` |
| `task_info.can_cancel` | boolean | Always `false` for MiniMax H3 |
| `task_info.estimated_time` | integer | Estimated seconds |
| `task_info.video_duration` | integer | Output duration |
| `type` | string | `video` |
| `usage.billing_rule` | string | Billing basis, documented as `per_second` for examples |
| `usage.credits_reserved` | number | Reserved-credit estimate; not a public price |
| `usage.user_group` | string | Account group applied to billing |

## Pending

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
  "type": "video"
}
```

## Processing

```json
{
  "id": "task-unified-1774857405-abc123",
  "progress": 54,
  "status": "processing",
  "task_info": {
    "can_cancel": false
  },
  "type": "video"
}
```

## Completed

```json
{
  "id": "task-unified-1774857405-abc123",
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

The task-level `error.code` is a string business error code, not an HTTP status.
