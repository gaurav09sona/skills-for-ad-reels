# Errors and Recovery

Create and task-query HTTP errors use:

```json
{
  "error": {
    "code": "invalid_request",
    "message": "Invalid request parameters",
    "type": "invalid_request_error"
  }
}
```

| HTTP | Typical meaning | Safe action |
|---:|---|---|
| 400 | Invalid parameter, input constraint, or task ID | Correct the request; do not retry unchanged |
| 401 | Missing, invalid, or expired key | Validate at `GET /v1/credits` |
| 402 | Insufficient quota | Add credits, then ask before retrying |
| 403 | Model access denied or task access denied | Confirm account/model access |
| 404 `model_not_found` | Model unknown or not enabled for this key/group | Check `GET /v1/models`; do not retry until the model is listed |
| 404 task not found | Task ID is unknown to this account | Check the task ID and account |
| 429 | Rate limit | Back off before retrying |
| 500 | Internal API error | Retry cautiously only when no task ID was created |
| 502/503 | Upstream unavailable | Back off; if a task ID exists, poll it instead of creating another |

Key management:

https://evolink.ai/dashboard/keys?utm_source=github&utm_medium=readme&utm_campaign=minimax-h3-video-gen

## Task failures

A `200` task query can still return `status: "failed"` with:

```json
{
  "error": {
    "code": "content_policy_violation",
    "message": "Content policy violation.",
    "type": "task_error"
  }
}
```

Surface the message to the user and change only the invalid or blocked input.
Never submit the same paid request automatically.

## Timeout rule

Client timeout does not imply server cancellation. MiniMax H3 tasks cannot be
canceled. Save the task ID and resume polling:

```bash
./scripts/minimax-h3-video-gen.sh --task-id task-unified-...
```
