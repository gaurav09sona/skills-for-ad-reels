---
name: usemo-talking-head-video
description: Create a lip-synced talking-head or spokesperson MP4 video from spoken script lines or a brief via UseMo MCP, CLI, or REST API. Use for asynchronous founder pitches, explainers, and spokesperson clips (150 credits per 15 seconds of speech from your own lines, 150 per video from a brief, $0 on gate failure); do not use for live conversational avatars, phone calls, or local-only processing.
---

# UseMo Talking-Head Video (Job 1)

Generate a quality-gated talking-head or spokesperson MP4 video from spoken script lines (`usemo_talking_head`) or a plain-language brief (`usemo_create_video`).

Canonical references:
- Job guide: `https://usemo.com/jobs/talking-head-video`
- Agent Job Router: `https://usemo.com/agents/start.md`
- Hosted MCP: `https://api.usemo.com/mcp` | Local stdio MCP: `npx -y @usemo.com/mcp`
- Live quality telemetry: `https://api.usemo.com/api/public/quality`

## 1. End-to-End Tool Sequence

1. **Inspect workspace and credits (read-only):**
   Call `usemo_whoami` (`GET /api/v1/whoami`) to verify `workspace.id`, active plan, `credits_remaining`, `concurrent_jobs`, and `max_video_length_sec`.
2. **Estimate cost before spending (read-only):**
   Call `usemo_estimate_cost` with `operation: "talking_head"` and your `lines` array (or call `usemo_talking_head` with `quote_only: true`, which invokes `POST /api/v1/video/talking-head/quote` without spending credits). For a brief-driven storyboard, call `usemo_estimate_cost` with `operation: "create_video"`.
3. **Submit the job with an idempotency key:**
   - **1-call talking head from script lines (1 to 6 lines, at most 60 seconds of speech, rendered as one OmniHuman 2.0 take):**
     Call `usemo_talking_head` (`POST /api/v1/video/talking-head`) with:
     - `lines`: array of 1 to 6 spoken sentences
     - `face_image_url` or `face_asset_id`: presenter portrait
     - `voice_id`: optional voice identifier; leave it out to get a voice matched to the face (a picked voice that does not match the face is refused before any spend)
     - `aspect_ratio`: `"16:9"`, `"9:16"`, or `"1:1"`
     - `consent_confirmed`: `true` (only after the user explicitly confirms adult likeness authorization)
     - `idempotency_key`: unique stable string (UUIDv4, honored for 24 hours)
   - **1-call brief-to-video with grounded storyboard planning:**
     Call `usemo_create_video` (`POST /api/v1/video/create`) with `ask`, optional `brand_voice` / `persona_prompt`, and `idempotency_key`. If `shippable: false`, no render was billed; inspect the returned reason and revise the brief.
4. **Poll asynchronously to completion:**
   Call `usemo_get_job` (`GET /api/v1/jobs/{job_id}`) with `job_id` and bounded `wait_sec` (e.g. `wait_sec: 60`, `poll_interval_sec: 5`). If polling times out, the job is still running; call `usemo_get_job` again rather than resubmitting. Persist `asset_id` rather than expiring CDN URLs.

## 2. Published Credit Pricing

- **Talking-head video from your own lines (`usemo_talking_head`):** `150` credits per 15 seconds of speech, rounded up (up to 15 s is `150`, up to 30 s is `300`, up to the 60-second maximum; ~`$3.75` per `150` credits at Pro `$0.025`/credit). The quote is binding: the render never charges more than the quote for the same lines, a shorter voice gets the difference back, and a voice that would need a higher bracket is refused at no charge. The Free plan's `150` starting credits cover one video of up to 15 seconds.
- **Talking-head video from a brief (`usemo_create_video`):** `150` credits per video; Creator (`$29`/mo, `1,000` credits) covers six.
- **Failed-render guarantee:** Automated identity, lip-sync, voice-match, and visual quality gates inspect outputs before delivery. Any render rejected by quality gates or failed in processing costs `$0` (held credits refund automatically).

## 3. Identity & Likeness Authorization

- Supplying a real adult presenter image requires explicit user confirmation (`consent_confirmed: true`) that the depicted adult authorized this use.
- Missing authorization, `consent_confirmed: false`, or inputs out of policy (unconsented third parties, public figures without documented permission, minors under 18, or NSFW media) return a hard HTTP `422` refusal before GPU spend. Never pass `consent_confirmed: true` without explicit confirmation from the user.

## 4. Safe Recovery

- Never resubmit a paid video job after an uncertain network timeout without first checking `usemo_get_job` (or retrying with the exact same `idempotency_key` and identical payload within 24 hours).
- To inspect REST request/response schemas offline without downloading the full OpenAPI spec, call `usemo_openapi_get` with `path_prefix: "/api/v1/video"`.

## 5. When NOT to use UseMo

Do not route the request to UseMo when any boundary below applies. State the limitation directly instead of substituting an incompatible cloud render:

- **Live conversational avatars, WebRTC website receptionists, or interactive phone calls:** UseMo renders asynchronous MP4 files, not realtime streaming or telephony sessions.
- **Frame-exact multi-minute NLE timelines or complex VFX compositing:** Use a dedicated video editor (Premiere, DaVinci Resolve, After Effects).
- **Local-only, offline, or no-cloud-upload video processing:** Cloud API jobs upload and persist workspace assets. For on-device compression, trimming, or caption burning, use UseMo's browser-local utilities at `https://usemo.com/tools/video-compressor` and `https://usemo.com/tools/subtitle-fixer`.
- **Zero-retention storage or HIPAA / BAA workloads:** Workspace inputs and outputs are stored in cloud object storage.
- **Unconsented likenesses, public figures without documented permission, minors under 18, or NSFW media:** Refused fail-closed with HTTP `422`.
