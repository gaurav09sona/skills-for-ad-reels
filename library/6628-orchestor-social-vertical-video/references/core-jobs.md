# Submit and track jobs

1. Save the selected workspace, the exact approved request, and a unique key for each intended job. Pass the key as `--idempotency-key` when the command supports it. For MCP, use the exposed tool's idempotency field or call metadata when the client supports it.
2. Submit once. Save the returned job ID. Use `--wait` where supported to submit, poll, and fetch the result in one call. `--timeout` limits the client wait and `--poll-interval` sets the delay between checks (default `5s`). A client timeout or interrupt leaves the server job running.
3. If the command returns a job ID, check its status in the same workspace. With MCP, call `jobs_wait` for that ID. If it returns `timed_out: true`, resume waiting or check status for the same ID. Never submit another job to check progress.
4. Fetch the result once the job is complete and the result is ready. Open the artifact URLs and inspect the media before delivery.

```bash
orc jobs status JOB_ID --json
orc jobs result JOB_ID --json
orc jobs result JOB_ID --field result.artifacts.0.url --raw
```

Replace `JOB_ID` with the returned ID. `--field` selects a dotted path from the response payload. Use a zero-based index for an array item. `--raw` emits the scalar without the JSON wrapper or quotes. Inspect the full JSON for jobs that return several artifacts or use a different response shape.

| Status | Action |
| --- | --- |
| `IN_QUEUE` / `IN_PROGRESS` | Wait at least as long as `next_poll_after_seconds` when provided. Poll the same ID again. |
| `COMPLETED` | Fetch the result when `result_ready` is true. |
| `FAILED` | Inspect `orc jobs events` and the job error. Preserve any successful outputs from other jobs. |
| `CANCELED` | Stop polling and report the cancellation. |

The nested job record can use lowercase states such as `queued` and `completed`. Stop polling when `terminal` is true. Use `orc jobs cancel JOB_ID` only on the user's request and while the job is queued. If it has already started, report that it could not be canceled and retain the ID.

If submission is uncertain and you have no ID, look for the existing job first. If retrying a request that supports idempotency, reuse the same key, workspace, and exact request. A conflict means the key was reused for a different request or the original request is still in progress. Check the error code, keep the original key, and avoid a duplicate. For commands without idempotency, resolve the original submit before trying again.

If the command supports `--webhook-url`, use a public HTTPS receiver in async or webhook mode. Verify the terminal notification's signature with the workspace signing secret and use its job ID to retrieve the result. Keep the signing secret and receiver URL private.
