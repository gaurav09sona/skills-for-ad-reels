# MiniMax H3 Video API + Agent Skill

> Nota de idioma: La referencia técnica se mantiene en inglés para preservar exactamente los comandos, los identificadores de modelo y el contrato de la API.

<p align="center">
  <strong>Generate 2K MiniMax H3 videos from text, start/end frames, or multimodal references through EvoLink.</strong>
</p>

<p align="center">
  <a href="https://evolink.ai/docs/en/api-manual/video-series/minimax/minimax-h3-text-to-video">
    <img src="assets/banner.jpg" alt="MiniMax-H3-Video-API-and-Agent-Skill-for-EvoLink" width="100%" />
  </a>
</p>

<p align="center">
  <a href="https://www.npmjs.com/package/evolink-minimax-h3-skill"><img src="https://img.shields.io/npm/v/evolink-minimax-h3-skill?color=cb3837&label=npm" alt="NPM version"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License"></a>
  <a href="https://github.com/Evolink-AI/minimax-h3-video-gen-skill/stargazers"><img src="https://img.shields.io/github/stars/Evolink-AI/minimax-h3-video-gen-skill?style=flat" alt="GitHub stars"></a>
  <a href="https://github.com/Evolink-AI/minimax-h3-video-gen-skill/commits/main/"><img src="https://img.shields.io/github/last-commit/Evolink-AI/minimax-h3-video-gen-skill" alt="Last commit"></a>
</p>

<p align="center">
  <a href="#menu">Menu</a> •
  <a href="#installation">Install</a> •
  <a href="#api-quick-start">API</a> •
  <a href="#showcase">Showcase</a> •
  <a href="#getting-an-api-key">API Key</a> •
  <a href="https://evolink.ai/dashboard/keys?utm_source=github&utm_medium=readme&utm_campaign=minimax-h3-video-gen">EvoLink</a>
</p>

<p align="center">
  <strong>Languages:</strong>
  <a href="README.md">English</a> |
  <a href="README.es.md">Español</a> |
  <a href="README.pt.md">Português</a> |
  <a href="README.ja.md">日本語</a> |
  <a href="README.ko.md">한국어</a> |
  <a href="README.de.md">Deutsch</a> |
  <a href="README.fr.md">Français</a> |
  <a href="README.tr.md">Türkçe</a> |
  <a href="README.zh-TW.md">繁體中文</a> |
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.ru.md">Русский</a>
</p>

---

> **AI Agent?** Skip the README and follow [**llms-install.md**](llms-install.md) for Agent-first installation and key handoff.

---

<!-- release-agent fixed anchors start -->
<a id="menu"></a>

## 📑 Menu

- [Agent Skill First](#agent-skill-first)
- [Installation](#installation)
- [Agent Auto-Install](#agent-auto-install)
- [Getting an API Key](#getting-an-api-key)
- [API Quick Start](#api-quick-start)
- [Full First-Run Flow](#full-first-run-flow)
- [API Reference](#api-reference)
- [Showcase](#showcase)
- [Troubleshooting](#troubleshooting)
- [Compatibility](#compatibility)
- [Community](#community)
- [License](#license)

<a id="agent-skill-first"></a>

## Agent Skill First

MiniMax H3 is a family of three asynchronous video APIs for developers and
agents that need a final 2K video URL, not just a task-creation snippet. The
primary Agent install command is:

```bash
npx skills add https://github.com/Evolink-AI/minimax-h3-video-gen-skill/tree/main/skills/minimax-h3-video-gen
```

The npm package is a fallback/direct CLI path:

```bash
npx evolink-minimax-h3-skill@latest -y --path ~/.claude/skills
```

The installed skill validates `EVOLINK_API_KEY` through the non-generating
credits endpoint and confirms the selected model in `GET /v1/models` before a
paid generation call.

## MiniMax H3 Family

| Workflow | Model ID | Required input | Key boundary |
|---|---|---|---|
| Text-to-Video | `minimax-h3-text-to-video` | Non-empty prompt | No image, video, or audio fields |
| Image-to-Video | `minimax-h3-image-to-video` | Prompt plus `image_start` or `image_end` | Input image controls output ratio |
| Reference-to-Video | `minimax-h3-reference-to-video` | Prompt plus at least one image or video | Up to 9 images, 3 videos, 3 audio clips; no audio-only input |

Shared output controls:

- Duration: integer from 5 through 15 seconds.
- Quality: `2k` only.
- Aspect ratio: `adaptive`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, or `9:16`.
- Result URLs expire after 24 hours.
- MiniMax H3 tasks cannot be canceled.

See the [full API reference](docs/api-reference.md).

---

<a id="installation"></a>

## Installation

### Primary Agent Install

```bash
npx skills add https://github.com/Evolink-AI/minimax-h3-video-gen-skill/tree/main/skills/minimax-h3-video-gen
```

### Install via npm (Fallback / Direct CLI)

```bash
npx evolink-minimax-h3-skill@latest
```

Non-interactive:

```bash
npx evolink-minimax-h3-skill@latest -y
```

Specific skills directory:

```bash
npx evolink-minimax-h3-skill@latest -y --path ~/.claude/skills
```

### Manual Install

```bash
git clone https://github.com/Evolink-AI/minimax-h3-video-gen-skill.git
cd minimax-h3-video-gen-skill
node bin/cli.js -y --path ~/.claude/skills
```

### OpenClaw

```bash
npx skills add https://github.com/Evolink-AI/minimax-h3-video-gen-skill/tree/main/skills/minimax-h3-video-gen
```

---

<a id="agent-auto-install"></a>

## Agent Auto-Install

Copy this message to Claude Code, Codex, OpenCode, Cursor, or OpenClaw:

```text
Install the MiniMax H3 skill by running:

npx skills add https://github.com/Evolink-AI/minimax-h3-video-gen-skill/tree/main/skills/minimax-h3-video-gen

Then read the installed minimax-h3-video-gen/SKILL.md. If EVOLINK_API_KEY is
missing, show me the tracked key URL, ask me to paste the key back, validate it
through GET /v1/credits, and dry-run my chosen MiniMax H3 workflow before any
paid generation call.
```

---

<a id="getting-an-api-key"></a>

## Getting an API Key

1. Open the [EvoLink API key page](https://evolink.ai/dashboard/keys?utm_source=github&utm_medium=readme&utm_campaign=minimax-h3-video-gen). The same page handles sign-in or account creation and returns you to key management.
2. Create or select a key.
3. Return to your Agent and paste the key when asked.
4. Save it for the current session:

```bash
export EVOLINK_API_KEY="your_key_here"
```

5. Validate without generating:

```bash
curl --fail-with-body --silent --show-error \
  https://api.evolink.ai/v1/credits \
  -H "Authorization: Bearer ${EVOLINK_API_KEY}"
```

Never commit API keys to this repository.

The runtime also verifies that the chosen H3 model ID appears in
`GET /v1/models`. If it is absent for the current key/group, the script stops
without submitting a generation task.

---

<a id="api-quick-start"></a>

## API Quick Start

Create a 5-second Text-to-Video task:

```bash
curl --fail-with-body --silent --show-error \
  --request POST \
  --url https://api.evolink.ai/v1/videos/generations \
  --header "Authorization: Bearer ${EVOLINK_API_KEY}" \
  --header "Content-Type: application/json" \
  --header "X-EvoLink-Source: skill" \
  --header "X-EvoLink-Skill: minimax-h3-video-gen" \
  --header "X-EvoLink-Package: evolink-minimax-h3-skill" \
  --header "X-EvoLink-Campaign: minimax-h3-video-gen" \
  --header "X-EvoLink-Touchpoint: first_run" \
  --data '{
    "model": "minimax-h3-text-to-video",
    "prompt": "A cinematic macro shot of a green glass frog breathing on a rain-covered leaf",
    "duration": 5,
    "quality": "2k",
    "aspect_ratio": "16:9"
  }'
```

Initial response:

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

The numeric `usage` values above illustrate the documented response shape and
are not a price quote.

---

<a id="full-first-run-flow"></a>

## Full First-Run Flow

Run the complete create → poll → final URL example:

```bash
bash examples/curl/complete-flow.sh
```

The script:

1. Validates the key with `GET /v1/credits`.
2. Creates one task with `POST /v1/videos/generations`.
3. Prints `TASK_SUBMITTED` immediately after the paid task is accepted.
4. Polls `GET /v1/tasks/{task_id}` until `completed` or `failed`.
5. Prints each final video as `RESULT_URL=...`.

Once `TASK_SUBMITTED` appears, do not resubmit. Resume a timed-out task without
creating another billable task:

```bash
./scripts/minimax-h3-video-gen.sh --task-id task-unified-...
```

Completed response:

```json
{
  "id": "task-unified-1774857405-abc123",
  "model": "minimax-h3-text-to-video",
  "object": "video.generation.task",
  "progress": 100,
  "results": [
    "https://result-host.invalid/generated-video.mp4"
  ],
  "status": "completed",
  "task_info": {
    "can_cancel": false
  },
  "type": "video"
}
```

---

<a id="api-reference"></a>

## API Reference

| Purpose | Method | Endpoint |
|---|---|---|
| Validate key / inspect credits | `GET` | `https://api.evolink.ai/v1/credits` |
| Check model availability | `GET` | `https://api.evolink.ai/v1/models` |
| Create MiniMax H3 video | `POST` | `https://api.evolink.ai/v1/videos/generations` |
| Query task | `GET` | `https://api.evolink.ai/v1/tasks/{task_id}` |

Examples:

- [cURL](examples/curl/complete-flow.sh)
- [Python](examples/python/complete_flow.py)
- [JavaScript](examples/javascript/complete-flow.mjs)

Detailed docs:

- [Read the quickstart](docs/quickstart.md)
- [Review all three API workflows](docs/api-reference.md)
- [Understand the task lifecycle](docs/task-lifecycle.md)
- [Inspect the response schema](docs/response-schema.md)
- [Recover safely from errors](docs/errors.md)
- [Configure callbacks](docs/callbacks.md)
- [Review the pricing evidence boundary](docs/pricing.md)

---

<a id="showcase"></a>

## 🖼️ Showcase

| Text-to-Video | Image-to-Video | Reference-to-Video |
|---|---|---|
| Prompt → 2K video | Start/end frame → 2K video | Images/video/audio references → 2K video |
| `--mode text` | `--mode image` | `--mode reference` |
| No media input | `--image-start` / `--image-end` | Repeat `--image-url`, `--video-url`, `--audio-url` |

Dry-run every workflow before spending credits:

```bash
./scripts/minimax-h3-video-gen.sh "A short cinematic scene" --mode text --dry-run

./scripts/minimax-h3-video-gen.sh "The camera slowly pushes in" \
  --mode image \
  --image-start "$PUBLIC_START_IMAGE_URL" \
  --dry-run

./scripts/minimax-h3-video-gen.sh "Use Image 1 as the character reference" \
  --mode reference \
  --image-url "$PUBLIC_CHARACTER_IMAGE_URL" \
  --dry-run
```

---

## Pricing

MiniMax H3 documentation does not publish a fixed public credit price. Duration
affects billing, and Reference-to-Video also treats reference-video duration as
billable. The create response returns `usage.billing_rule`,
`usage.credits_reserved`, and `usage.user_group`.

On 2026-07-31, a real smoke test on the tested EvoLink account observed `44.2`
credits reserved and deducted for each minimum 5-second, 2K request across
Text-to-Video, Image-to-Video, and image-only Reference-to-Video. All three
completed successfully. This dated observation is a planning estimate, not a
guaranteed fixed price.

Use the returned `usage` object and dashboard billing as the source of truth.
Start with the minimum 5-second duration and an explicit credit boundary. See
[pricing evidence guidance](docs/pricing.md) and [EvoLink pricing](https://evolink.ai/pricing).

---

<a id="troubleshooting"></a>

## Troubleshooting

| Issue | What to do |
|---|---|
| `EVOLINK_API_KEY is not set` | Export the key, then validate with `GET /v1/credits` |
| HTTP 400 | Check the workflow-specific input rules and 5-15 second duration |
| HTTP 401 | Replace the invalid or expired API key |
| HTTP 402 | Add credits; do not retry until the cost boundary is approved |
| HTTP 403 | Confirm the key has access to the selected MiniMax H3 model ID |
| HTTP 429 | Back off before retrying |
| Task `failed` | Surface the task error; do not automatically resubmit |
| `POLL_TIMEOUT` | Resume with `--task-id`; do not create another task |
| Completed but no URL | Save the task response and report it as an API/schema failure |

---

<a id="compatibility"></a>

## Compatibility

| Agent / environment | Primary method |
|---|---|
| Codex / Claude Code | `npx skills add <GitHub skill directory>` |
| OpenCode / Cursor | `npx skills add <GitHub skill directory>` |
| OpenClaw | `npx skills add <GitHub skill directory>` |
| Direct CLI / CI | `npx evolink-minimax-h3-skill@latest -y --path <skills-dir>` |
| Manual shell | `git clone` + `node bin/cli.js -y --path <skills-dir>` |

Requirements: Node.js 18+ for the JavaScript example, plus `curl` and `jq` for
the shell script and installer.

---

<a id="community"></a>

## Community

- [Read the MiniMax H3 API docs](https://evolink.ai/docs/en/api-manual/video-series/minimax/minimax-h3-text-to-video)
- [Explore MiniMax H3 prompts](https://github.com/Evolink-AI/awesome-minimax-H3-prompts)
- [Manage EvoLink API keys](https://evolink.ai/dashboard/keys?utm_source=github&utm_medium=readme&utm_campaign=minimax-h3-video-gen)
- [Report an API bug](https://github.com/Evolink-AI/minimax-h3-video-gen-skill/issues/new?template=api-bug.yml)

---

<a id="license"></a>

## License

<!-- release-agent fixed anchors end -->

MIT. See [LICENSE](LICENSE).

<p align="center">
  <strong>Powered by EvoLink</strong> · <a href="https://evolink.ai/hailuo-3?utm_source=github&utm_medium=readme&utm_campaign=minimax-h3-video-gen">Open the MiniMax H3 model page</a>
</p>
