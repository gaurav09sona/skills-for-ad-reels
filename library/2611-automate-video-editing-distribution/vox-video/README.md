# Vox Video

An Agent Skill for Claude Code and Codex that storyboards, builds, verifies, and hands off Vox-style editorial motion graphics made with Remotion.

Agents should begin with [`AGENTS.md`](AGENTS.md), then follow the hard approval gates in [`SKILL.md`](SKILL.md).

## One-line agent handoff

Copy this instruction to your agent:

```text
Clone https://github.com/CutbackVideo/automate-video-editing-distribution, read and follow vox-video/AGENTS.md, and use the vox-video skill for my request. Installing the skill is not completion; continue until an approval checkpoint or a verified blocker.
```

## Install

Review [`install.sh`](install.sh), then choose the target agent.

Claude Code:

```bash
./vox-video/install.sh --claude
```

Codex:

```bash
./vox-video/install.sh --codex
```

The installer uses `~/.claude/skills/vox-video` for Claude Code and `${CODEX_HOME:-$HOME/.codex}/skills/vox-video` for Codex. It refuses to overwrite an existing installation.

## What's in here

| | |
|---|---|
| `AGENTS.md` | the cross-runtime entry point and approval rules |
| `SKILL.md` | the operating procedure, implementation traps, and Selects handoff contract |
| `agents/openai.yaml` | Codex skill metadata and default prompt |
| `references/VOX-STYLE-CHARACTERISTICS.md` | the style contract that the implementation follows |
| `references/components.md` | component map and surface stocks |
| `references/craft.md` | visual authoring, scene connections, and assembly rules |
| `references/design-tokens.md` | colour, timing, and texture values |
| `references/remotion-mapping.md` | After Effects technique to Remotion implementation |
| `remotion/` | the component system to copy into a project as `src/vox/` |
| `scripts/` | foley synthesis, placeholder assets, and offline paper treatment |

## Getting started

Follow the Setup section in `SKILL.md`: install the dependencies, copy `remotion/` into the target project, add `VoxCompositions` to the Remotion root, and render `StarterScene`. The install check uses no external assets.

Making an actual editorial piece is different. Supply source documents, footage, photographs, screenshots, or data as evidence, and approve the storyboard before the agent writes scene code.

Requires **Remotion 4.x** and `ffmpeg` on the PATH for the foley script.
