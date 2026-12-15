# Video Model Benchmark Skill Usage

This repository contains only the public skill contract and install templates.
It does not ship a CLI, MCP server, hosted receiver, dashboard, or SDK.

## Read Order

1. `SKILL.md` — agent-facing boundaries, triggers, slash semantics, and current
   scope.
2. `references/event-schema.md` — public event envelope, event types, and sample
   payloads.
3. `templates/` — Cursor and Codex discovery surfaces.

## Install

```bash
cd /path/to/vbm_skill_only
python installer/install.py --ai claude
python installer/install.py --ai cursor
python installer/install.py --ai codex
python installer/install.py --ai all
```

Python 3.9+ is enough; the installer uses only the standard library.

## Integration Responsibilities

The host product is responsible for:

- Receiver endpoint configuration.
- Authentication.
- Retry and queue behavior.
- User/session ID generation.
- Storage, warehouse, dashboard, and recommendation logic.

This repo is responsible only for safe event names and payload conventions.

## Current vs Future

Current:

- VBM discovery, comparison, trust, and attribution events.
- DanceHorse Try API and starter-pack attribution.
- Recharge and usage-feedback event semantics.

Future:

- Codex/Copilot video-agent surfaces.
- Marketplace live-listing attribution.
- App-matrix growth events.
- Enterprise governance events.
