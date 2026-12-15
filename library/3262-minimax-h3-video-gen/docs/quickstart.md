# MiniMax H3 Quickstart

## 1. Install the Agent skill

```bash
npx skills add https://github.com/Evolink-AI/minimax-h3-video-gen-skill/tree/main/skills/minimax-h3-video-gen
```

The npm package is a fallback/direct CLI path:

```bash
npx evolink-minimax-h3-skill@latest -y --path ~/.claude/skills
```

## 2. Configure and validate the key

```bash
export EVOLINK_API_KEY="your_key_here"

curl --fail-with-body --silent --show-error \
  https://api.evolink.ai/v1/credits \
  -H "Authorization: Bearer ${EVOLINK_API_KEY}"
```

The credits endpoint is non-generating. Do not make a paid request until key
validation succeeds and the intended cost boundary is approved.

Confirm that the intended H3 model is enabled for this key:

```bash
curl --fail-with-body --silent --show-error \
  https://api.evolink.ai/v1/models \
  -H "Authorization: Bearer ${EVOLINK_API_KEY}" |
  jq -e '.data[] | select(.id == "minimax-h3-text-to-video")'
```

`GET /v1/models` is also non-generating. If the model is absent, stop; do not
submit or retry the create request.

## 3. Preview a request

```bash
./scripts/minimax-h3-video-gen.sh \
  "A cinematic macro shot of a glass frog breathing on a rain-covered leaf" \
  --mode text \
  --duration 5 \
  --quality 2k \
  --aspect-ratio 16:9 \
  --dry-run
```

## 4. Run the complete flow

Remove `--dry-run` to create exactly one task. The script validates the key,
checks model availability, creates the task, prints `TASK_SUBMITTED`, polls
until `completed` or `failed`, and prints each final URL as `RESULT_URL=...`.

Once `TASK_SUBMITTED` appears, do not run the script again. To resume a timed-out
task without creating another billable task:

```bash
./scripts/minimax-h3-video-gen.sh --task-id task-unified-...
```

Generated video URLs remain available for 24 hours. Download or copy the asset
promptly.
