# API Facts

Last reviewed: 2026-08-09

Use this file as a compact factual baseline. If a task depends on exact request fields, pricing, model availability, or provider limits, verify against official MiniMax and DashScope documentation before coding or running paid requests.

## MiniMax 国内版 Voice Clone And TTS

Official docs:

- https://platform.minimaxi.com/docs/api-reference/voice-cloning-clone
- https://platform.minimaxi.com/docs/api-reference/speech-t2a-http

Base URL: `https://api.minimaxi.com` (NOT `api.minimax.io`; overseas keys are rejected there and vice versa). Auth header: `Authorization: Bearer $MINIMAX_API_KEY`.

Workflow facts used by this skill:

- Source voice files are uploaded through `POST /v1/files/upload` (multipart field `file`, `purpose=voice_clone`) -> numeric `file_id`.
- Voice cloning is created through `POST /v1/voice_clone` with body `{"file_id": <int>, "voice_id": "<custom>", "model": "speech-2.8-hd"}`. `model` is effectively required; without it the API returns 2013 invalid params.
- Error codes seen in practice: `2038` = 无复刻权限 (account lacks clone permission; complete real-name verification / activate the service in the console), `1008` = insufficient balance (top up in 账户钱包), `2013` = invalid params.
- Text-to-audio uses `POST /v1/t2a_v2`. `voice_id` must be nested inside `voice_setting` (`{"voice_id": ..., "speed": 1, "vol": 1, "pitch": 0}`), not at top level; top-level `voice_id` yields 2013 "empty field".
- Non-streaming `t2a_v2` returns `data.audio` as a hex string; decode with `bytes.fromhex` and write as MP3.
- Source voice audio should be MP3, M4A, or WAV, 10 seconds to 5 minutes, 20 MB or less.
- Unused cloned voices may be deleted after a short retention window; use or verify the voice soon after cloning.

Recommended production behavior:

- Keep source audio clean: single speaker, no music, no heavy reverb, no unstable volume.
- Generate a short test before producing long narration.
- Keep a stable `voice_id` per speaker when reuse is intended.
- Do not store API keys, Authorization headers, or temporary download URLs in state files.

## 阿里云百炼 DashScope EMO (Image + Audio -> Talking Video)

Official docs:

- https://help.aliyun.com/zh/model-studio/emo-quick-start
- https://help.aliyun.com/zh/model-studio/emo-detect-api
- https://help.aliyun.com/zh/model-studio/emo-api

Requires a 华北2（北京）region API key (`DASHSCOPE_API_KEY`) and activated service. Base URL: `https://dashscope.aliyuncs.com`.

Two-step flow:

1. Face detection (synchronous): `POST /api/v1/services/aigc/image2video/face-detect` with `model: emo-detect-v1`, `input.image_url`, `parameters.ratio` (`"1:1"` headshot or `"3:4"` half-body). Returns `output.check_pass`, `face_bbox`, `ext_bbox` (pixel coords [x1,y1,x2,y2]).
2. Video generation (async): `POST /api/v1/services/aigc/image2video/video-synthesis` with header `X-DashScope-Async: enable`, `model: emo-v1`, `input`: `image_url`, `audio_url`, `face_bbox`, `ext_bbox`; optional `parameters.style_level` (`calm` | `normal` | `active`). Returns `output.task_id`.
3. Poll `GET /api/v1/tasks/{task_id}` until `SUCCEEDED` / `FAILED`; on success read `output.results.video_url` (valid ~24h) and `usage.video_duration` / `video_ratio`.

Input limits:

- Image and audio must be public HTTP/HTTPS URLs (local paths rejected). DashScope offers temporary public URLs for local files.
- Image formats jpg/jpeg/png/bmp/webp; min side >= 400 px, max side <= 7000 px.
- Audio wav/mp3, <= 15 MB and <= 60 s per job; split longer scripts.
- Output ratio is determined by `ext_bbox` (1:1 or 3:4 only). For 16:9, post-compose with ffmpeg (center subject over blurred background).

Quota and pricing (verify current values before paid runs):

- `emo-detect-v1`: free quota 200 images, then ~0.004 CNY/image.
- `emo-v1`: free quota 1800 seconds; ~0.08 CNY/s (1:1) or 0.16 CNY/s (3:4).
- Concurrency: 1 running task per account; extra jobs queue. Task submission QPS limit 5.

Recommended production behavior:

- Generate a short preview first; reuse `face_bbox`/`ext_bbox` for the final run when the image is unchanged.
- Download finished videos immediately; signed URLs expire in ~24h.
- Decode-check the full MP4 after download; do not rely only on file size or the first few seconds.

## Pricing And Availability

- Do not hard-code historical prices in automation.
- Before large batches, ask the user to confirm current MiniMax and DashScope pricing, account limits, and quota.
- Treat network calls to MiniMax or DashScope as paid or potentially billable external actions unless the user says otherwise.
