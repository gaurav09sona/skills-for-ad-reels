---
name: tinywan-digital-human
description: MiniMax 国内版（minimaxi）声音复刻 + 阿里云百炼 EMO 图生口播视频的数字人制作流程。Use when asked to make, automate, QA, or batch-produce authorized 数字人/口播 videos from a script, portrait, voice sample, MiniMax voice cloning, DashScope EMO image-to-video, a 15-second preview, full-video generation, or job-state tracking. Fork of rachel-digital-human-production, retargeted to China-mainland providers.
---

# Tinywan Digital Human Production

## Core Rule

Use MiniMax 国内版（api.minimaxi.com）for cloned narration and 阿里云百炼 DashScope EMO for image-driven video. If a MiniMax audio file is available, drive EMO with that audio (public URL). Do not switch to provider-built-in `script + voice_id` TTS unless the user explicitly asks.

Always preserve the production gate:

```text
asset check -> MiniMaxi narration -> EMO preview -> user approval -> final EMO video -> download QA -> archive state
```

This skill is a workflow guide. It does not grant MiniMax, DashScope, network, billing, or workspace permissions.

## Start Here

Before creating or modifying any project artifact:

1. Ask the user to confirm the exact absolute project workdir. Never infer the workdir from the current directory.
2. Ask the user whether to create the `inputs/`, `work/`, `outputs/` layout, and whether to copy named source files into `inputs/`. Never create or overwrite directories silently.
3. Create `work/job-state.json` first (via `scripts/init_job_state.py`) and record the workdir and directory decisions there.

## Operating Boundaries

- Read secrets only from `MINIMAX_API_KEY` and `DASHSCOPE_API_KEY`.
- Never print full API keys, Authorization headers, signed temporary URLs, or full request headers.
- Treat MiniMax clone/TTS calls and EMO video generation as paid or quota-consuming external actions. Request or rely on explicit user approval before the first paid/network action in a run.
- Keep generated assets under `inputs/`, `work/`, and `outputs/` unless the user names another directory.
- Write or update `work/job-state.json` before and after every external job stage.
- If a previous state file exists, reuse existing `voice_id`, bbox values, and `task_id` when the corresponding source file has not changed.
- If the user asks for a full video, still create a preview first unless they explicitly waive the preview gate.
- Require the user to confirm that the voice, portrait, script, and final use are authorized before cloning a voice or generating a video.
- Do not provide legal advice. When compliance, disclosure, consent, labor rights, biometric data, or platform policy questions are material, tell the user to verify the applicable rules before publishing.

## Required Workflow

### 1. Ingest

Follow `Start Here` first: workdir confirmed and directory creation approved. Then collect these inputs:

- Script: usually `inputs/script.md`.
- Portrait: usually `inputs/portrait.jpg` or `inputs/portrait.png`.
- Voice source: usually `inputs/voice-source.mp3`, `.m4a`, or `.wav`.
- Optional project name, target platform, aspect ratio (`1:1` or `3:4` for EMO), and output naming.

If files live outside the workspace, ask for permission or tell the user what exact file access is needed.

If available, run `scripts/preflight_assets.py` to check file presence, extensions, sizes, and best-effort media duration before external API calls.

### 2. Validate Assets

Check before calling any API:

- Voice source format must be MP3, M4A, or WAV.
- Voice source duration must be 10 seconds to 5 minutes (MiniMax clone limit).
- Voice source size must be 20 MB or less.
- Narration audio fed to EMO must be 60 seconds or less and 15 MB or less per job; split longer scripts into segments.
- Portrait must be PNG or JPEG, min side >= 400 px, max side <= 7000 px, clear front-facing face with visible mouth.
- EMO needs **public HTTP/HTTPS URLs** for both image and audio. If local files have no public URL, upload them to a public object store or reuse an existing public asset URL; DashScope also offers temporary file URLs.
- The script should be reviewed for long sentences, brand names, numbers, and acronyms that may need pronunciation testing.

If an input fails validation, stop and propose the smallest fix.

For exact public API facts, read `references/api-facts.md`. If a user asks for current parameters, pricing, or production code, verify against official MiniMax and DashScope documentation before taking paid action.

### 3. Generate MiniMaxi Narration

All calls go to `https://api.minimaxi.com` with `Authorization: Bearer $MINIMAX_API_KEY`.

- Upload the source voice: `POST /v1/files/upload` (multipart, `purpose=voice_clone`) -> `file_id`.
- Create or reuse a stable `voice_id` such as `brand_person_yyyymmdd` via `POST /v1/voice_clone`. The body MUST include `model` (e.g. `speech-2.8-hd`) together with `file_id` and `voice_id`; omitting `model` yields 2013 invalid params.
- Handle clone errors: 2038 = account lacks voice-clone permission (real-name verification / service activation needed); 1008 = insufficient balance (top up in console).
- Generate the full narration with `POST /v1/t2a_v2`; `voice_id` goes inside `voice_setting`, and `data.audio` in the response is hex-encoded MP3 that must be decoded to bytes.
- Save the full audio as `work/voiceover-full.mp3`.
- Save the first 15 seconds (or the whole file when <= 15s) as `work/preview-15s.mp3`.

If no state file exists, use `scripts/init_job_state.py` or the template in `references/checklists.md` to create `work/job-state.json`.

Prefer natural speaking speed (0.95–1.05) for EMO lip sync. If Chinese lip sync looks strained, remake narration in that speed range before regenerating video.

### 4. Generate EMO Preview

- Ensure public URLs exist for the portrait and `work/preview-15s.mp3`.
- Run face detection: `POST /api/v1/services/aigc/image2video/face-detect` with `model: emo-detect-v1`, `input.image_url`, and `parameters.ratio` (`1:1` for headshots, `3:4` for half-body). It returns `face_bbox` and `ext_bbox`.
- Submit generation: `POST /api/v1/services/aigc/image2video/video-synthesis` with header `X-DashScope-Async: enable`, `model: emo-v1`, `input` containing `image_url`, `audio_url`, `face_bbox`, `ext_bbox`, and optional `parameters.style_level` (`calm` / `normal` / `active`).
- Poll `GET /api/v1/tasks/{task_id}` until `SUCCEEDED` or `FAILED`; a timeout is not a failure.
- Download `output.results.video_url` (valid ~24h) to `outputs/preview-15s.mp4`.
- Decode-check the downloaded MP4 before marking preview complete.
- Optional: compose a 16:9 landscape variant with ffmpeg (center subject, blurred fill) for landscape platforms, since EMO only outputs 1:1 or 3:4.

### 5. Pause For Approval

After preview generation, stop and ask the user to review:

- voice similarity
- Chinese lip sync
- face shape and mouth distortion
- blinking, head movement, shoulder movement
- framing and platform fit

Do not generate the final video until the user clearly approves the preview.

### 6. Generate Final

Only after approval:

- Reuse the approved narration; if the preview already covers the full script (<= 60s), the final may simply be a re-run with the desired `ratio` / `style_level`, or the approved preview file itself when the user accepts it.
- Submit the final EMO job with the same face/ext bbox; poll by `task_id` without duplicate submission.
- Download to `outputs/final.mp4` or the user-specified output name before the signed URL expires.
- Use retry/resume for downloads when available.
- Decode-check the entire MP4, not just the first few seconds.
- Update `work/job-state.json`.

## Batch Mode

For multiple scripts:

- Create one state record per video.
- Generate previews only by default (EMO concurrency is 1 running task; extra jobs queue).
- Place previews under `outputs/previews/`.
- Produce a review sheet listing preview path, duration, `task_id`, and review notes.
- Do not generate any full videos until the user approves specific previews.

## Failure Policy

- If an API call returns a clear `failed` status, record the failure reason and ask before retrying paid generation.
- If polling times out, do not assume generation failed. Resume polling by `task_id` (valid 24h).
- If download fails or the MP4 is corrupt, retry download before regenerating the video.
- If a signed URL expires, refetch task status instead of creating a new paid job.

## Public Distribution Policy

- Treat this skill as shareable workflow instructions, not a hosted service.
- Do not bundle `.env` files, API keys, private portraits, voice samples, generated videos, job-state files from real clients, or signed download URLs.
- If publishing the skill publicly, include only `SKILL.md`, `agents/openai.yaml`, `references/`, and `scripts/`.
- Make the user bring their own MiniMax and Aliyun/DashScope accounts, keys, billing, and rights to the source materials.
- For public use, prefer explicit invocation with `$tinywan-digital-human` so paid workflows do not trigger accidentally.
- If publishing through a repository, marketplace, or team distribution channel, choose a package-level license outside the skill instructions.

## References

Read these only when needed:

- `references/checklists.md` for the state template, reusable prompts, and QA checklist.
- `references/api-facts.md` for the currently documented MiniMaxi and DashScope EMO facts this workflow relies on.
- `references/public-safety.md` for consent, disclosure, sharing, and public-release guidance.

If exact API parameters, pricing, availability, or provider behavior matters, verify against official MiniMax and DashScope documentation before coding or running paid requests.
