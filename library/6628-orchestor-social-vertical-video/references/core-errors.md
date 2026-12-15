# Read errors and recover

The service returns an `error` object. Use its string `code` and `category` to decide what to do, and use `message` to explain the failure. Record `request_id` for support. Follow `retryable`, `retry_after_seconds`, and `next_action` when present. Some responses include `doc_url` for recovery steps.

With `--json`, the CLI emits `success: false` with a normalized numeric `error.code`, `error.category`, and `error.message`. This code is a CLI exit category. The CLI can carry the service request ID in the message, the docs URL in a hint, and details or context on some failures. An error can omit service fields, so use the available context and the job record. Preserve both the job ID and request ID and omit secrets when reporting an error.

| Failure | Action |
| --- | --- |
| `400` / validation | Check the installed command schema and the model's input constraints. Fix the named field before retrying. |
| `401` / authentication | Run `orc auth login` or reauthorize the MCP connection. In CI, check secret injection without printing the key. |
| `402` / credits or entitlement | Stop. Tell the user to check the workspace credit balance or plan before resuming. |
| `403` / workspace access | Check the selected workspace and the credential's scope or membership. Ask for access when needed. |
| `404` / missing resource | Check the ID and workspace. |
| `409` / idempotency conflict | Check the original request. An in-progress request should be polled or retried with the identical key and payload after the indicated delay. A key tied to a different payload must stay with that original request. |
| `422` / unprocessable input | Inspect the field details, media type, and model constraints. Correct the input before submitting again. |
| `429` / rate or concurrency limit | Honor the retry delay if present. Otherwise back off with jitter. Resume the existing job or reuse the original key for an identical request where supported. |
| `5xx` / service failure | Check whether a job was accepted. Retry safe reads with backoff. For an uncertain submit, use the same key and exact request only when the operation supports idempotency. |
| Model `Unavailable` | Check the model catalog and ask the user before switching models. |
| Job `FAILED` | Inspect the job error and events. Report the cause, any finished outputs, and the job ID. Ask before a paid retry with a different model. |
| Job `CANCELED` | Stop polling and report the job ID and state. Any new job needs the cost gate. |

[Error reference](https://orchestor.io/docs/errors)
