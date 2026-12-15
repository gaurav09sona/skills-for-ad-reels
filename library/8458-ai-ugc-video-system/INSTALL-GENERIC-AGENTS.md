# Install For Generic AI Coding Agents

Install this skill from GitHub and follow its README:
https://github.com/TheVault-by-SASA/skill-ai-ugc-video-system

## How To Use With Another Agent

Give the agent the repo URL and ask it to use:

```text
SKILL.md
references/workflow-stages-full.md
```

`SKILL.md` contains the compact operating behavior. `references/workflow-stages-full.md` contains the full stage-by-stage workflow.

## Suggested Agent Prompt

```text
Use the workflow in this repo to guide me through creating a hyper-real AI UGC video package for my product:
https://github.com/TheVault-by-SASA/skill-ai-ugc-video-system
```

## Provider Credentials

This repo does not include API keys or provider credentials.

If the agent will run model jobs, bring your own provider keys, such as:

- `FAL_KEY` for fal.ai.

Prompt-only planning and manual generation instructions do not require API credentials.

## Expected Behavior

The agent should:

- Ask for the missing creative brief ingredients.
- Create a project package folder if it has filesystem access.
- Ask before using likeness references.
- Ask before paid model runs.
- Review stills/videos before continuing.
- Never rerun images or videos without approval.

