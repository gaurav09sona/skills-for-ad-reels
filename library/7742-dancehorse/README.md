# DanceHorse AI Video API Skill

Public developer skill for building with the DanceHorse AI video API.

DanceHorse is positioned as an **AI video production API for short-drama,
commerce, and creative-tool developers**. This skill gives AI coding agents and
developers a clean integration surface: model discovery, video generation,
account usage, Apifox-first API testing, and production-oriented scene packs.

## Current Build Scope

This public repo is for the current developer front door:

- GitHub trust layer for DanceHorse AI API usage
- Apifox-first API debugging and request examples
- Video generation examples for short drama, animated drama, and commerce
- Credits, usage, and recharge-oriented developer flows
- Public integration docs that avoid exposing private supply, commerce, or
  control-plane internals

## Not This Repo

This repo does not contain account pools, relay infrastructure, private supply
logic, commercial control-plane code, anti-fraud rules, or private attribution
infrastructure.

## Install

```bash
mkdir -p .claude/skills
git clone https://github.com/shupivot-dev/dancehorse-skill.git .claude/skills/dancehorse
```

You can also place this folder under `.agents/skills/dancehorse/` for agents
that read Agent Skills.

## Quick Start

Set an API key:

```bash
export DANCEHORSE_API_KEY="dh_your_key_here"
```

Generate a short video:

```bash
curl -X POST https://api.dancehorse.ai/api/v1/video/generations \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.0-720p",
    "prompt": "A cinematic e-commerce product shot, soft studio light, slow orbit camera",
    "duration": 5,
    "size": "9:16"
  }'
```

Use `GET /api/v1/models?modality=video` for the current model IDs before
building production workflows.

## Apifox-first Try API

For manual API testing, the default flow is Apifox-first:

1. Import the OpenAPI spec from the DanceHorse starter repository or console.
2. Set `DANCEHORSE_API_KEY` as an Apifox environment variable.
3. Test `/api/v1/video/generations`, `/api/v1/models`, `/api/v1/balance`, and
   `/api/v1/bills`.

The legacy Playground can remain available, but it is not the default
developer-facing testing surface.

## What It Covers

- Video generation and video task history
- Image generation
- Text-to-speech / audio
- Chat completions, embeddings, and reranking when needed by a scene pack
- Account balance, bills, recharge packages, and usage checks
- Common integration and debugging issues

## Structure

```text
dancehorse/
├── SKILL.md
├── scripts/
│   └── login.py
└── references/
    ├── video.md
    ├── image.md
    ├── audio.md
    ├── text.md
    ├── account.md
    └── debugging.md
```

## License

MIT. See [LICENSE](LICENSE).
