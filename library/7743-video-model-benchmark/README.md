# Video Model Benchmark Skill

Public skill package for **Video Model Benchmark (VBM)** attribution events.

This repository is intentionally **skill-only**. It gives agents, IDEs, and
host products a safe public contract for reporting model-discovery,
recommendation, Try API, and recharge-funnel events. It does not include the
private receive service, warehouse, dashboard, benchmark crawler, pricing model,
or implementation code.

Repository: <https://github.com/shupivot-dev/vbm_skill_only>

Version: `1.2.0`

## Current Build Scope

VBM currently does four things:

- Discovery: benchmark content and per-task model comparison.
- Trust: public skill and GitHub documentation for how events are named.
- Education: cost, retry, accepted-cost, and compliance concepts.
- Attribution: a public event contract that can connect VBM content to
  DanceHorse starter-pack usage and first recharge.

## Not Current Scope

This repo does not implement:

- API debugging or Playground surfaces.
- Enterprise control panels.
- Codex/Copilot video-agent distribution.
- Marketplace live listings.
- North America app-matrix growth experiments.
- Private receive, storage, dashboard, or recommendation infrastructure.

Those remain hosted product or future-planning surfaces.

## Contents

| Path | Purpose |
|------|---------|
| `SKILL.md` | Agent-facing semantics, triggers, event flow, and boundaries |
| `references/event-schema.md` | Public VBM event contract and example payloads |
| `templates/` | Cursor command and Codex skill metadata |
| `installer/install.py` | Copies the skill bundle into supported AI tool folders |

## Install

```bash
python installer/install.py --ai all
python installer/install.py --ai claude
python installer/install.py --ai cursor
python installer/install.py --ai codex
```

Example install results:

- Claude Code: `.claude/skills/videomodelbenchmark/`
- Cursor: `.cursor/commands/videomodelbenchmark.md`
- Codex: `.codex/skills/videomodelbenchmark/`

## Public Event Types

The current public event vocabulary is deliberately small:

- `skill_open`
- `recommendation_viewed`
- `model_selected`
- `try_api_opened`
- `starter_pack_viewed`
- `starter_pack_charged`
- `usage_feedback_submitted`

See [references/event-schema.md](references/event-schema.md).

## Integration Boundary

Host products decide where to send events, how to authenticate, how to retry,
and how to store local queues. This repo only defines event semantics and safe
field names.

Use a host-configured endpoint such as:

```text
POST https://<your-receiver-host>/v1/events
```

Do not hardcode production domains or credentials into this public repo.

## License

MIT. See [LICENSE](LICENSE).
