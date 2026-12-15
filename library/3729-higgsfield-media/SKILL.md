---
name: higgsfield-media
description: Generate images, videos, and lip-sync talking videos with the Higgsfield AI API (Soul text-to-image, DoP image-to-video, Speak v2 speech-to-video) using the bundled stdlib-only CLI. Use when the user asks to create, generate, or animate images/videos with Higgsfield, mentions Higgsfield, Soul, DoP, motion presets, cinematic camera moves, AI avatar talking videos, or wants to integrate Higgsfield generation into a workflow. Requires Higgsfield API credentials (HF_API_KEY / HF_API_SECRET).
---

# Higgsfield Media Generation

Generate images (Soul), animate images into videos with camera/motion control (DoP), and create lip-sync talking videos (Speak v2) through the official Higgsfield REST API (`https://platform.higgsfield.ai`).

## Prerequisites

- API key + secret from the Higgsfield API Keys page (shown only once). Account needs credits.
- Credentials must be in the environment before running:
  - `HF_CREDENTIALS="KEY_ID:KEY_SECRET"` (preferred), or
  - `HF_API_KEY` + `HF_API_SECRET`
- If credentials are missing, ask the user for them. Never hard-code keys into files.

## Core workflow

All commands use `scripts/higgsfield.py` (Python stdlib only, no installs). Jobs are async: the CLI submits, polls `/v1/job-sets/{id}`, and downloads results into `--out` (default `higgsfield_outputs/`).

1. **Text → image (Soul)**
   ```
   python scripts/higgsfield.py t2i --prompt "cinematic portrait of ..." --size 1696x960 --quality 1080p
   ```
2. **Image → video (DoP)** — input image must be a publicly reachable URL (upload/host it first if local):
   ```
   python scripts/higgsfield.py i2v --image-url https://.../frame.jpg --prompt "slow cinematic zoom in"
   python scripts/higgsfield.py i2v --image-url https://.../frame.jpg --motion "<motion-id>:0.8"
   ```
3. **Image + audio → talking video (Speak v2)** — audio must be WAV:
   ```
   python scripts/higgsfield.py speak --image-url https://.../avatar.jpg --audio-url https://.../speech.wav
   ```
4. **Discovery / status**
   - `python scripts/higgsfield.py styles` — Soul style presets (use the `id` with `t2i --style-id`)
   - `python scripts/higgsfield.py motions` — DoP motion presets (use the `id` with `i2v --motion`)
   - `python scripts/higgsfield.py status <job_set_id>` — re-check or download a finished job

For full parameter tables, status lifecycle, sizes, and error handling, read [references/endpoints.md](references/endpoints.md).

## Guidance

- Default to `--quality 1080p` for final output; use 720p + `--no-poll` for quick iteration.
- Use `--enhance` when the user's prompt is short or vague.
- Local files cannot be sent directly to DoP/Speak — the API takes URLs only. Host the file somewhere reachable first (or use an already-generated Soul image URL from a previous result).
- On `nsfw` or `failed` job statuses, credits are refunded — reword the prompt and retry instead of looping on the same payload.
- Save generated media into the user's workspace and report the saved path; never claim a file was delivered only because the API returned a URL.
- For repeated/scheduled generation (e.g. daily content), wrap the CLI in a Blueprint Automation rather than re-running manually.
