# Install MiniMax H3 for an Agent

Use the GitHub skill directory as the primary Agent install surface:

```bash
npx skills add https://github.com/Evolink-AI/minimax-h3-video-gen-skill/tree/main/skills/minimax-h3-video-gen
```

The npm package is a fallback/direct CLI installer:

```bash
npx evolink-minimax-h3-skill@latest -y --path {SKILLS_DIR}
```

## Step 1: Install

Replace `{SKILLS_DIR}` only when using the npm fallback:

| Agent | `{SKILLS_DIR}` |
|---|---|
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |
| OpenCode / Cursor | `~/.opencode/skills` |
| OpenClaw | `~/.openclaw/skills` |

Example:

```bash
npx evolink-minimax-h3-skill@latest -y --path ~/.codex/skills --no-open
```

The installer copies `SKILL.md`, `_meta.json`, `scripts/`, `references/`,
`docs/`, and `examples/` into `{SKILLS_DIR}/minimax-h3-video-gen/`.

## Step 2: Acquire and validate the API key

Check presence without printing the secret:

```bash
test -n "${EVOLINK_API_KEY:-}" && echo "EVOLINK_API_KEY is set" || echo "EVOLINK_API_KEY is missing"
```

If missing, tell the user:

```text
EVOLINK_KEY_URL=https://evolink.ai/dashboard/keys?utm_source=skill&utm_medium=install&utm_campaign=minimax-h3-video-gen
AGENT_NEXT_ACTION=Open the key page, sign in or create an account, create a key, then paste it back so I can save EVOLINK_API_KEY and validate it without generating.
```

After the user pastes the key:

```bash
export EVOLINK_API_KEY="pasted_key"
```

Offer persistent shell storage, but require permission before writing the key to
`.zshrc`, `.bashrc`, or fish config.

Validate with the non-generating credits endpoint:

```bash
curl --fail-with-body --silent --show-error \
  https://api.evolink.ai/v1/credits \
  -H "Authorization: Bearer ${EVOLINK_API_KEY}"
```

Then confirm the intended MiniMax H3 model is listed by the non-generating
models endpoint:

```bash
curl --fail-with-body --silent --show-error \
  https://api.evolink.ai/v1/models \
  -H "Authorization: Bearer ${EVOLINK_API_KEY}" |
  jq -e '.data[] | select(.id == "minimax-h3-text-to-video")'
```

If the model is absent, stop without submitting or retrying a generation task.

## Step 3: Load the skill

Read:

```text
{SKILLS_DIR}/minimax-h3-video-gen/SKILL.md
```

With the npm fallback, an Agent may also print it directly:

```bash
npx evolink-minimax-h3-skill@latest --skill
```

## Quick Verify

Dry-run Text-to-Video without spending credits:

```bash
{SKILLS_DIR}/minimax-h3-video-gen/scripts/minimax-h3-video-gen.sh \
  "A small paper boat drifts across calm water" \
  --mode text \
  --duration 5 \
  --quality 2k \
  --dry-run
```

Expected machine-readable fields include:

```text
DRY_RUN=true
MODEL=minimax-h3-text-to-video
REQUEST_URL=https://api.evolink.ai/v1/videos/generations
REQUEST_PAYLOAD=...
```

## Lowest-Cost Starter Templates

The shortest documented output is 5 seconds. A 2026-07-31 real smoke test on
the tested account observed `44.2` credits reserved and deducted for each
5-second, 2K request across Text-to-Video, Image-to-Video, and image-only
Reference-to-Video.

| Template | Estimated credits | Prompt |
|---|---:|---|
| Calm macro | `44.2 observed for 5s / 2k on 2026-07-31` | `A cinematic macro shot of a green glass frog breathing on a rain-covered leaf` |
| Paper boat | `44.2 observed for 5s / 2k on 2026-07-31` | `A small paper boat drifts slowly across calm water under soft morning light` |

This is a dated planning estimate, not a guaranteed fixed price. Returned
`usage`, current account balance, and dashboard billing are authoritative. Ask
for an explicit credit boundary before the first paid call.

## One-Liner

Primary Agent install:

```bash
npx skills add https://github.com/Evolink-AI/minimax-h3-video-gen-skill/tree/main/skills/minimax-h3-video-gen
```

Fallback with an explicit path:

```bash
npx evolink-minimax-h3-skill@latest -y --path {SKILLS_DIR} --no-open
```

## Available Commands

| Command | Purpose |
|---|---|
| `npx evolink-minimax-h3-skill@latest --llms` | Print this guide |
| `npx evolink-minimax-h3-skill@latest --skill` | Print `SKILL.md` |
| `npx evolink-minimax-h3-skill@latest -y --path {SKILLS_DIR}` | Non-interactive fallback install |
| `npx evolink-minimax-h3-skill@latest --no-open` | Install without opening a browser; still print `EVOLINK_KEY_URL` |
| `npx evolink-minimax-h3-skill@latest --help` | Show help |
| `npx evolink-minimax-h3-skill@latest --version` | Print package version |

After installation and key validation, ask the user whether they want
Text-to-Video, Image-to-Video, or Reference-to-Video. Collect all missing
required parameters in one message, dry-run first, and submit a paid task only
within the approved cost boundary.
