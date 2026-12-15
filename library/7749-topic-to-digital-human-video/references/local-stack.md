# Local Stack and Commands

## Configurable layout

Set a workspace root and keep the component projects below it, or override each component path separately:

```bash
export TOPIC_VIDEO_WORKSPACE=/absolute/path/to/workspace
export GPT_RESEARCHER_DIR="$TOPIC_VIDEO_WORKSPACE/gpt-researcher"
export QWEN_TTS_PROJECT_DIR="$TOPIC_VIDEO_WORKSPACE/digital-human/qwen3-tts-pilot"
export REMOTION_CAPTION_PROJECT_DIR="$TOPIC_VIDEO_WORKSPACE/digital-human/caption-pipeline"
export TOPIC_VIDEO_RESEARCH_API=http://127.0.0.1:8000
```

Optional private-asset overrides:

```bash
export TOPIC_VIDEO_VOICE_REFERENCE=/absolute/path/to/reference.wav
export TOPIC_VIDEO_VOICE_TRANSCRIPT=/absolute/path/to/reference.txt
export TOPIC_VIDEO_PRESENTER_IMAGE=/absolute/path/to/presenter.png
```

Never commit `.env`, API keys, personal voice recordings, generated voice, or presenter images to the Skill repository. Send only generated narration to HeyGen; keep the voice reference local.

## Preflight

GPT Researcher is required before topic production. The workflow depends on the customized endpoints `/api/search/duckduckgo`, `/api/script/fast`, and `/api/script/package`; the unmodified upstream repository does not provide them.

From the installed Skill directory:

```bash
python3 scripts/check_stack.py
python3 scripts/init_production.py --topic "具体话题"
```

Interpret `prerequisite.state` before creating production artifacts:

- `install_required`: install GPT Researcher and the bundled extension first.
- `service_start_required`: start the installed API with the returned command.
- `custom_api_required`: install or restore the bundled extension.
- `dependencies_missing` or `stack_restore_required`: restore the named local components.
- `ready`: proceed.

Install the extension from this repository with:

```bash
python3 gpt-researcher-extension/install.py \
  --target "$GPT_RESEARCHER_DIR" \
  --with-tests
```

Start GPT Researcher:

```bash
cd "$GPT_RESEARCHER_DIR"
uv run python backend/run_server.py
```

Confirm `http://127.0.0.1:8000/openapi.json` contains `/api/script/package`. Prefer the numeric loopback address because some proxy configurations intercept `localhost`.

## Fast research package API

Default request:

```json
{
  "topic": "具体话题",
  "hypotheses": [],
  "audience": "普通中文用户",
  "duration_seconds": 60,
  "script_count": 3,
  "max_sources": 15,
  "include_visuals": true,
  "visual_count": 6,
  "screenshot_timeout_seconds": 20
}
```

Example call:

```bash
curl --fail-with-body --max-time 240 \
  -H 'Content-Type: application/json' \
  -d @request.json \
  "${TOPIC_VIDEO_RESEARCH_API:-http://127.0.0.1:8000}/api/script/package"
```

The API returns evidence status, cards, angles, up to three scripts, sources, metrics, local package paths, screenshots, and a visual plan. It builds deterministic query variants, searches them in parallel with DuckDuckGo, filters and deduplicates sources, and uses one LLM synthesis call.

Copy the generated request, response, reports, scripts, screenshots, and visual plan beneath the production's `sources/` and `scripts/` folders. Preserve every generated candidate as a separate file before selecting the final script.

## Qwen3-TTS and ASR contract

The configured Qwen project must provide:

```text
scripts/generate_voiceover.py
scripts/verify_transcript.py
```

Generate into the topic directory:

```bash
cd "$QWEN_TTS_PROJECT_DIR"
uv run python scripts/generate_voiceover.py \
  --reference-audio "$TOPIC_VIDEO_VOICE_REFERENCE" \
  --reference-text "$TOPIC_VIDEO_VOICE_TRANSCRIPT" \
  --script /absolute/production/scripts/script-spoken.txt \
  --output-dir /absolute/production/audio/qwen \
  --work-dir /absolute/production/editable/qwen
```

Run a dry check first with `--dry-run`. Verify full audio against the canonical script:

```bash
uv run python scripts/verify_transcript.py \
  --audio /absolute/production/audio/qwen/voiceover-full.wav \
  --expected-text /absolute/production/scripts/script-canonical.txt \
  --output /absolute/production/qa/transcript-verification.json
```

Check each local script's `--help` if an option differs. Preserve the output contract and never silently skip verification.

## HeyGen presenter contract

The configured Qwen/HeyGen project must also provide `scripts/generate_heygen_preview.py`, a local `.env` containing `HEYGEN_API_KEY`, and a hash-addressed asset registry. Do not run it until the user approves the exact script, generated voice, portrait, estimated seconds, and expected cost.

Task-scoped shape:

```bash
cd "$QWEN_TTS_PROJECT_DIR"
uv run python scripts/generate_heygen_preview.py \
  --env-file .env \
  --image "$TOPIC_VIDEO_PRESENTER_IMAGE" \
  --audio /absolute/production/audio/heygen-bookends.wav \
  --state /absolute/production/editable/heygen-state.json \
  --asset-registry work/heygen-assets.json \
  --output /absolute/production/editable/heygen-bookends.mp4
```

Never use the voice-reference WAV as `--audio`.

## Remotion contract

The configured caption project must provide `npm run check`, `npm run render`, and `npm run validate` commands. General usage:

```bash
cd "$REMOTION_CAPTION_PROJECT_DIR"
npm run check
npm run render -- --job jobs/<id>/job.json --composition <composition> --output /absolute/production/final/<name>.mp4
npm run validate -- --job jobs/<id>/job.json --output /absolute/production/final/<name>.mp4
```

Keep the editable job and copied assets in the pipeline while also copying state into the production's `editable/` directory. Do not overwrite reviewed caption timings.

Use `ffprobe` to verify 1280×720 H.264 video, AAC audio, and expected duration. Store QA stills and contact sheets in `qa/`.

## Directory contract

```text
productions/<topic>/
├── production.json
├── final/
├── audio/
├── scripts/
├── sources/
├── editable/
└── qa/
```

Do not add topic files or new topic folders at the workspace root.
