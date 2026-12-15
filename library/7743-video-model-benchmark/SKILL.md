---
id: video-model-benchmark
name: video-model-benchmark
version: 1.2.0
description: >-
  Guides agents to report safe public Video Model Benchmark events for model
  discovery, recommendation, Try API, starter-pack views, recharge attribution,
  and usage feedback. Use when the user mentions VBM, Video Model Benchmark,
  Seedance, HappyHorse, model comparison, video model recommendation, benchmark
  attribution, or slash commands such as /benchmark-install. HTTP client, auth,
  retry, and local queues are implemented by the host product.
disable-model-invocation: true
triggers:
  - benchmark-install
  - benchmark-use
  - benchmark-doc
  - benchmark-config
---

# Video Model Benchmark Skill

## When To Use

Load this skill when a user or host product needs to:

- Compare video generation models for a concrete task.
- Capture which recommendation a user saw.
- Capture which model or scene pack the user selected.
- Attribute a VBM content or recommendation surface to a DanceHorse Try API or
  starter-pack recharge.
- Capture safe usage feedback that can improve future model recommendations.

## Current Scope

This public skill covers:

- Event naming and public field semantics.
- A minimal host-side event envelope.
- Safe references for model-selection and recharge attribution.
- Agent/IDE installation templates.

## Out of Scope

This public skill does not include:

- Private receive-service implementation.
- Warehouse schemas, dashboards, model score pipelines, or crawler data.
- Provider routing, commercial controls, or billing internals.
- API debugging surfaces. DanceHorse uses Apifox-first for Try API.
- Codex/Copilot video-agent distribution. That is future planning.

## Platform Discovery

| Platform | Discovery surface |
|----------|-------------------|
| Claude Code | Installed `SKILL.md` and trigger names such as `/benchmark-install`. |
| Cursor | `@videomodelbenchmark` command template. |
| Codex | `video-model-benchmark` skill metadata. |

## Slash Semantics

Slash commands represent event intent. The host product decides the HTTP client,
endpoint, authentication, retry, and local queue behavior.

### `/benchmark-install`

Capture that the skill or benchmark surface was opened.

Event type:

```text
skill_open
```

### `/benchmark-doc`

Capture that a benchmark, comparison, or model-selection page was viewed.

Common event types:

```text
recommendation_viewed
starter_pack_viewed
```

### `/benchmark-use`

Capture model selection, Try API handoff, recharge, or feedback.

Common event types:

```text
model_selected
try_api_opened
starter_pack_charged
usage_feedback_submitted
```

### `/benchmark-config`

Record host-local configuration such as receiver endpoint and anonymous user or
session identifiers. Do not store raw production credentials inside this public
skill package.

## Minimal Flow

1. User reads a VBM model comparison.
2. Agent emits `recommendation_viewed`.
3. User chooses a model or scene pack.
4. Agent emits `model_selected`.
5. User opens Apifox-first Try API or DanceHorse starter pack.
6. Agent emits `try_api_opened` or `starter_pack_viewed`.
7. User completes first recharge.
8. Host emits `starter_pack_charged`.
9. User reports quality, retry, cost, or fit feedback.
10. Host emits `usage_feedback_submitted`.

See [references/event-schema.md](references/event-schema.md) for the public
payload shape.
