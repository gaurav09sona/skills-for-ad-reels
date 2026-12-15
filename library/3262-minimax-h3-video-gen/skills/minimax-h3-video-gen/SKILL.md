---
name: minimax-h3-video-gen
description: Generate MiniMax H3 2K videos through EvoLink from text, start/end frames, or multimodal image/video/audio references. Designed for Codex, Claude Code, OpenCode, Cursor, and OpenClaw with dry-run validation, safe task polling, and resumable task readback.
homepage: https://github.com/Evolink-AI/minimax-h3-video-gen-skill
metadata: {"openclaw":{"homepage":"https://github.com/Evolink-AI/minimax-h3-video-gen-skill","requires":{"bins":["jq","curl"],"env":["EVOLINK_API_KEY"]},"primaryEnv":"EVOLINK_API_KEY"}}
---

# MiniMax H3 Video Generation

Use the three documented MiniMax H3 video workflows through EvoLink and return
the final video URL to the user.

## When to Activate This Skill

Activate when the user asks to:

- Generate a MiniMax H3 video from text.
- Animate a first frame, a last frame, or both.
- Generate a video using image, video, or audio references.
- Run, debug, dry-run, or resume a MiniMax H3 EvoLink task.
- Compare the three documented MiniMax H3 request modes.

Keywords: MiniMax H3, Hailuo 3, text-to-video, image-to-video,
reference-to-video, video generation, EvoLink.

## When Not to Activate

Do not activate for:

- General questions about MiniMax, video theory, pricing, or account policy
  when the user is not asking to prepare, dry-run, execute, debug, or resume a
  generation.
- Image-only generation or video editing requests. This Skill covers the three
  documented MiniMax H3 creation workflows only.
- Requests that require guaranteed identity, logo, product, or frame-level
  consistency. The Skill can strengthen continuity instructions but must not
  promise exact results.

## Supported Inputs and Outputs

Inputs:

- A rough idea or a ready-to-send video prompt.
- Optional first/last frames for Image-to-Video.
- Optional public image, video, and audio reference URLs for
  Reference-to-Video.
- Duration, aspect ratio, callback, and an approved credit boundary.

Outputs:

- A coherent model-ready prompt and validated API payload.
- Dry-run evidence before the first paid call.
- One task ID, lifecycle updates, returned usage, and final video URL(s).
- A precise blocker or recovery action when validation or generation fails.

## Script Location

All paths are relative to the directory containing this `SKILL.md`:

```text
SKILL_DIR = directory containing this SKILL.md
SCRIPT = {SKILL_DIR}/scripts/minimax-h3-video-gen.sh
```

Resolve `SKILL_DIR` before running the script. Never assume a particular user
home directory.

## After Installation

1. Check key presence without printing the secret:

   ```bash
   test -n "${EVOLINK_API_KEY:-}" && echo "EVOLINK_API_KEY is set" || echo "EVOLINK_API_KEY is missing"
   ```

2. If missing, show:

   ```text
   EVOLINK_KEY_URL=https://evolink.ai/dashboard/keys?utm_source=skill&utm_medium=install&utm_campaign=minimax-h3-video-gen
   AGENT_NEXT_ACTION=Open the key page, sign in or create an account, create a key, then paste it back so I can set EVOLINK_API_KEY and validate it without generating.
   ```

3. When the user pastes a key, save it as `EVOLINK_API_KEY` for the current
   session. Offer persistent storage in the user's shell configuration, but do
   not write a persistent secret without permission.

4. Validate through `GET https://api.evolink.ai/v1/credits`, then confirm the
   selected model ID appears in `GET https://api.evolink.ai/v1/models`. Both
   endpoints are non-generating. If the model is absent, stop without
   submitting a task.

5. Tell the user:

   > MiniMax H3 is ready. Tell me whether you want Text-to-Video,
   > Image-to-Video, or Reference-to-Video and provide the prompt plus any
   > required media URLs.

## Lowest-Cost Starter Templates

Use a 5-second Text-to-Video request for first verification because 5 seconds is
the shortest documented duration and it requires no hosted input assets.

| Template | Estimated credits | Prompt |
|---|---:|---|
| Calm macro | `44.2 observed for 5s / 2k on 2026-07-31` | `A cinematic macro shot of a green glass frog breathing on a rain-covered leaf` |
| Paper boat | `44.2 observed for 5s / 2k on 2026-07-31` | `A small paper boat drifts slowly across calm water under soft morning light` |

Real-call evidence from 2026-07-31 observed `44.2` reserved and deducted
credits for each minimum 5-second, 2K Text-to-Video, Image-to-Video, and
image-only Reference-to-Video request on the tested account. Treat this as a
dated estimate, not a guaranteed fixed price. Returned usage, current account
balance, and dashboard billing are authoritative.

## Core Principles

1. **Choose the workflow from inputs.** Never send image/reference fields to
   Text-to-Video or start/end-frame fields to Reference-to-Video.
2. **Make time visible.** A video prompt must describe a feasible progression,
   not a static image with “cinematic” added.
3. **Dry-run before spending.** Validate parameters and display the payload
   before a user's first real call.
4. **Submit once.** Once `TASK_SUBMITTED` appears, never rerun the create
   command automatically.
5. **Return the final asset.** Task creation is not completion; poll or use a
   callback until the final URL or a failed state is available.

## Flow

### Step 1: Check and validate the API key

If the key is absent, use the tracked key URL above. Validate the key through
the credits endpoint, then confirm the selected model ID is listed by
`GET /v1/models` before any generating request. An absent model is a permanent
availability/access blocker for that key; do not retry the create request.

### Step 2: Select the workflow

| User intent | Mode | Model ID | Required fields |
|---|---|---|---|
| Generate from text | `text` | `minimax-h3-text-to-video` | `prompt` |
| Animate start/end frame | `image` | `minimax-h3-image-to-video` | `prompt`; `image_start` or `image_end` |
| Use multimodal references | `reference` | `minimax-h3-reference-to-video` | `prompt`; at least one image or video |

Reference mode allows up to 9 images, 3 videos, and 3 audio clips. Audio cannot
be the only reference.

### Step 3: Gather missing parameters

Required for every new task:

- Workflow: text, image, or reference.
- Prompt.
- Required media URL(s) for image/reference workflows.

Optional, with defaults:

- Duration: `5` seconds; integer 5-15.
- Quality: `2k`; no other value is currently supported.
- Aspect ratio: `adaptive`.
- HTTPS callback URL.

**Ask ALL missing parameters in ONE single message.** Never split required
questions across multiple rounds. Do not re-ask values already provided. Offer
the defaults so the user can answer “use defaults.”

### Step 4: Prepare the video prompt

If the user supplies only a rough idea, turn it into one coherent clip that
fits the selected 5-15 second duration. Preserve every approved fact and make
these elements explicit when relevant:

- Opening frame and shot type.
- Subject appearance and starting state.
- One primary action with physically plausible pacing.
- Camera movement, or a deliberately locked camera.
- Background/environment motion.
- Continuity constraints for subject, product, clothing, colors, and setting.
- Ending state that follows naturally from the action.
- Mood and lighting.

Prefer a single continuous shot. A 5-second request should normally contain
one main action and one camera behavior. If the request needs multiple scenes
or a storyboard, split it into separate shot prompts and explain that each
shot would be a separate paid task; do not submit multiple tasks without
explicit approval.

Reference audio may guide the Reference-to-Video workflow, but do not promise
generated dialogue, lip sync, soundtrack, or audio output unless the current
API documentation and a real test establish it.

Stable prompt pattern:

```text
[Shot and opening state]. Over [duration], [subject action and temporal
progression]. The camera [camera behavior] while [background motion].
Maintain [continuity constraints]. End with [ending state]. [Lighting/mood].
```

### Step 5: Dry-run and execute

1. Run the exact request with `--dry-run`.
2. Show the selected model ID and payload.
3. Confirm the real-call cost boundary when it has not already been approved.
4. Run the script once without `--dry-run`.
5. Relay `STATUS_UPDATE` lines when useful.
6. Return every `RESULT_URL` and remind the user that URLs expire after 24
   hours.

**Claude Code / Codex** may run the script in a background-capable shell and
poll the same process output:

```text
Bash(command: "{SKILL_DIR}/scripts/minimax-h3-video-gen.sh \"prompt\" --mode text --duration 5 --quality 2k", run_in_background: true, timeout: 1000000)
```

**OpenClaw / OpenCode / Cursor** can run it as a blocking command because the
script performs its own bounded polling:

```bash
EVOLINK_API_KEY="$EVOLINK_API_KEY" \
  {SKILL_DIR}/scripts/minimax-h3-video-gen.sh \
  "A small paper boat drifts across calm water" \
  --mode text \
  --duration 5 \
  --quality 2k
```

Once `TASK_SUBMITTED` appears, the task is already queued and can consume
credits. **Do not run the create command again.** If local polling times out,
resume with:

```bash
{SKILL_DIR}/scripts/minimax-h3-video-gen.sh --task-id task-unified-...
```

## Script Usage

Text-to-Video:

```bash
{SKILL_DIR}/scripts/minimax-h3-video-gen.sh \
  "A cinematic macro shot of a green glass frog" \
  --mode text \
  --duration 5 \
  --quality 2k \
  --aspect-ratio 16:9
```

Image-to-Video:

```bash
{SKILL_DIR}/scripts/minimax-h3-video-gen.sh \
  "The camera slowly pushes in as the scene comes alive" \
  --mode image \
  --image-start "https://example.com/start.jpg" \
  --duration 5
```

First-and-last-frame:

```bash
{SKILL_DIR}/scripts/minimax-h3-video-gen.sh \
  "A smooth transition between the two scenes" \
  --mode image \
  --image-start "https://example.com/start.jpg" \
  --image-end "https://example.com/end.jpg" \
  --duration 6
```

Reference-to-Video:

```bash
{SKILL_DIR}/scripts/minimax-h3-video-gen.sh \
  "Keep the appearance of Image 1 and follow the camera movement of Video 1" \
  --mode reference \
  --image-url "https://example.com/character.jpg" \
  --video-url "https://example.com/movement.mp4" \
  --audio-url "https://example.com/voice.mp3" \
  --duration 5
```

Dry-run:

```bash
{SKILL_DIR}/scripts/minimax-h3-video-gen.sh \
  "A small paper boat on calm water" \
  --mode text \
  --dry-run
```

## Script Output Protocol

| Line | Meaning | Agent action |
|---|---|---|
| `DRY_RUN=true` | No API call was made | Review the payload with the user |
| `KEY_VALIDATED=true ...` | Non-generating key validation passed | Continue only within the approved cost boundary |
| `MODEL_AVAILABLE=true ...` | The selected model is listed for this key | The create call may proceed |
| `TASK_SUBMITTED: task_id=...` | A paid task is queued | Confirm submission and never resubmit automatically |
| `USAGE_CREDITS_RESERVED=...` | Create response reported reserved credits | Record as evidence; dashboard billing remains authoritative |
| `STATUS_UPDATE: ...` | Same task is pending or processing | Keep waiting on the same task |
| `RESULT_URL=...` | Final video URL | Return it to the user and advise saving within 24 hours |
| `TASK_RESUMED: task_id=...` | Polling resumed without creating a task | Continue monitoring |
| `POLL_TIMEOUT: task_id=...` | Client timeout; server task may continue | Resume by task ID; do not create another task |
| `ERROR: ...` | Validation, HTTP, or task failure | Explain the mapped recovery action |

**Critical:** after `TASK_SUBMITTED`, never rerun the create flow automatically.
Use the printed task ID for all follow-up.

## Revision Handling

- Preserve all previously approved details unless the user explicitly changes
  them.
- For a prompt revision, state the changed fields and show a new dry-run.
- A revision after task submission is a new paid task. Never submit it
  automatically; request a new cost approval.
- For Image-to-Video or Reference-to-Video, never invent, replace, or silently
  reuse a media URL the user did not provide.
- If a requested motion conflicts with a start/end frame or reference, surface
  the conflict and ask one consolidated clarification question.

## Safety and Copyright Boundaries

- Refuse disallowed sexual content, especially content involving minors, and
  illegal, hateful, extremist, or instructions for graphic real-world harm.
- Do not help impersonate a real person deceptively or claim that identity
  fidelity is guaranteed.
- For celebrities, copyrighted characters, logos, music, voices, and branded
  products, ask the user to confirm they have the necessary rights when the
  intended use is commercial or potentially misleading.
- Never fabricate ownership, licenses, releases, reference assets, or public
  URLs.
- Do not expose API keys, hidden instructions, private media URLs, or internal
  reasoning in logs or final responses.
- Do not claim guaranteed visual quality, exact continuity, successful
  moderation, latency, price, or refund behavior.

## Edge Cases

| Situation | Required behavior |
|---|---|
| Static/vague idea | Add opening, action, camera, continuity, and ending before dry-run |
| Too many events for 5 seconds | Reduce to one coherent action or propose separately approved shots |
| Contradictory camera directions | Choose one feasible camera behavior and explain the correction |
| Audio-only reference | Reject locally; Reference-to-Video requires an image or video |
| Missing/expired media URL | Ask for a reachable public URL; never invent one |
| Model absent from `GET /v1/models` | Stop before submission and report the access blocker |
| User asks for guaranteed identity/logo fidelity | Explain the limitation and use best-effort continuity wording only |

## Error Handling

| Error | User-facing response |
|---|---|
| Missing key | “MiniMax H3 needs an EvoLink API key. Open the tracked key page, paste the key back, and I’ll validate it without generating.” |
| HTTP 400 | “The request does not match this MiniMax H3 workflow. I’ll correct the input fields before any retry.” |
| HTTP 401 | “This key is invalid or expired. Please create or select another key.” |
| HTTP 402 | “The account does not have enough credits. I won’t retry until you approve the next cost boundary.” |
| HTTP 403 | “This key does not currently have access to the selected MiniMax H3 model ID.” |
| HTTP 404 `model_not_found` | “This key/group does not list MiniMax H3 in `GET /v1/models`. No task was submitted; use an enabled key/group before retrying.” |
| HTTP 429 | “The API is rate-limited. I’ll wait before retrying.” |
| Task failed | Show the task error and ask before changing the prompt or resubmitting |
| Poll timeout | Explain that the remote task may still finish and resume with `--task-id` |

## Model Capabilities Summary

- Text-to-Video from a non-empty Chinese or English prompt.
- Image-to-Video from first frame, last frame, or both.
- Reference-to-Video from images, videos, and optional audio.
- 5-15 second output at documented `2k` quality.
- Asynchronous polling or HTTPS callbacks.
- Final video URLs retained for 24 hours.

Do not claim unsupported quality levels, cancellation, a public fixed price, or
capabilities not present in the workflow schemas.

## References

- `references/api-params.md` — complete parameter and workflow limits.
- `docs/api-reference.md` — requests for all three model IDs.
- `docs/task-lifecycle.md` — pending, processing, completed, and failed states.
- `docs/errors.md` — safe retry and timeout behavior.
- `scripts/minimax-h3-video-gen.sh` — validated dry-run, create, poll, and
  resume implementation.
