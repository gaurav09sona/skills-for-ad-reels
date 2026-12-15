# AI UGC Video System Skill

Install this skill from GitHub and follow its README:
https://github.com/TheVault-by-SASA/skill-ai-ugc-video-system

## What It Does

AI UGC Video System is a Codex skill for planning, prompting, reviewing, and iterating hyper-real AI UGC videos and short-form creator-style ads.

It guides a user through a staged workflow:

1. Project intake.
2. Reference direction and package-folder creation.
3. Script or hook.
4. Character sheet creation.
5. Still image prompt.
6. Still review.
7. Motion prompt.
8. Model execution planning.
9. Video review.
10. Postproduction polish.
11. Optional batch and testing plan.

The skill is designed for workflows using product references, creator references, reusable character sheets, GPT Image, Seedance, fal.ai, MakeUGC, CapCut, or similar image-to-video tooling.

## Why Use It

Most AI UGC output fails because the workflow jumps straight from an idea to a video prompt. This skill slows the process down just enough to protect the parts that make AI UGC believable:

- Character consistency.
- Skin texture and micro-imperfections.
- Handheld phone camera feel.
- Realistic lighting.
- Product physics and label stability.
- Natural voice/lip-sync direction.
- Story flow.
- Review gates before paid generation.

## Creator Copy

```text
Install this skill from GitHub and follow its README:
https://github.com/TheVault-by-SASA/skill-ai-ugc-video-system
```

## Typical Prompt

```text
Use $ai-ugc-video-system to build a hyper-real AI UGC video package for my product.
```

## Repository Contents

```text
SKILL.md
agents/openai.yaml
references/workflow-stages-full.md
scripts/check-no-secrets.ps1
INSTALL-CODEX.md
INSTALL-GENERIC-AGENTS.md
SECURITY-NO-SECRETS.md
LICENSE
```

## Optional Provider Keys

This repo does not include API keys.

Some execution paths may require the user's own provider credentials, for example:

- `FAL_KEY` for fal.ai model runs.

Prompt-only planning and manual MakeUGC workflows do not require provider credentials.

## Safety

Before publishing, this repo is scanned with:

```powershell
powershell -ExecutionPolicy Bypass -File ".\scripts\check-no-secrets.ps1" -Path "."
```

See [SECURITY-NO-SECRETS.md](SECURITY-NO-SECRETS.md) for details.
