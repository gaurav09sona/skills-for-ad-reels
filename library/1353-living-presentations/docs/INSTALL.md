# Installation Guide

Living Presentations follows the `SKILL.md` + supporting `references/` structure. Install the **entire repository**, not only `SKILL.md`. Every reference contains operational instructions.

## Requirements

- Git, **or** access to GitHub's **Code → Download ZIP**.
- A compatible AI assistant that reads local agent skills, or an assistant that can read these files as explicit instructions.
- For editing slides: a PowerPoint-compatible authoring environment. **Microsoft PowerPoint** is recommended for real Morph/animation playback verification. The skill itself does not install PowerPoint or any authoring dependencies.

## A. Codex-compatible personal skill

Choose the instructions for your operating system.

### Windows — PowerShell

```powershell
New-Item -ItemType Directory -Force "$HOME/.agents/skills" | Out-Null
git clone https://github.com/aihamawd/living-presentations.git "$HOME/.agents/skills/living-presentations"
Test-Path "$HOME/.agents/skills/living-presentations/SKILL.md"
```

### macOS / Linux — shell

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/aihamawd/living-presentations.git ~/.agents/skills/living-presentations
test -f ~/.agents/skills/living-presentations/SKILL.md && echo "Living Presentations found"
```

Reload or restart your agent if it caches skills. If explicit skills are supported, invoke `$living-presentations` in your prompt.

### Project-only alternative

To install for a single repository rather than your whole account, from that project's root:

```bash
mkdir -p .agents/skills
git clone https://github.com/aihamawd/living-presentations.git .agents/skills/living-presentations
```

Use this only if your particular agent discovers project-scoped skills under `.agents/skills`.

## B. Claude Code

Claude Code users can put the same skill files under their personal `.claude/skills` directory.

### Windows — PowerShell

```powershell
New-Item -ItemType Directory -Force "$HOME/.claude/skills" | Out-Null
git clone https://github.com/aihamawd/living-presentations.git "$HOME/.claude/skills/living-presentations"
```

### macOS / Linux

```bash
mkdir -p ~/.claude/skills
git clone https://github.com/aihamawd/living-presentations.git ~/.claude/skills/living-presentations
```

Reload Claude Code and ask it to use Living Presentations when planning or building decks. Exact activation syntax and auto-discovery depend on your Claude Code version and configuration.

## C. Without Git (ZIP)

1. Open [the repository](https://github.com/aihamawd/living-presentations).
2. Choose **Code → Download ZIP**.
3. Extract the contents.
4. Rename the extracted top-level directory to `living-presentations` (remove any `-main` suffix).
5. Place the directory in your agent's supported personal or project skills folder.
6. Ensure `living-presentations/SKILL.md` and all files in `living-presentations/references/` exist.
7. Reload the agent.

## D. Other assistants and ChatGPT

If your assistant supports local skill directories, install the directory in its configured skill discovery location and ask it to read `SKILL.md`. The other references are linked there.

**ChatGPT in a browser/mobile app does not read files from your computer** just because you cloned this repository. Import the instructions using a supported ChatGPT skill/plugin workflow, or attach the skill materials to a ChatGPT project, if your plan/workflow supports it. Do not assume the local install is a cloud install.

## Updating an existing installation

Personal Codex-compatible installation:

```bash
git -C ~/.agents/skills/living-presentations pull --ff-only
```

PowerShell:

```powershell
git -C "$HOME/.agents/skills/living-presentations" pull --ff-only
```

For Claude Code, replace `.agents` with `.claude`. If you installed by ZIP, download and replace the folder again. Preserve your local changes elsewhere before replacing any modified files.

## Verify

The top-level layout should be:

```text
living-presentations/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── advanced-powerpoint-toolbox.md
│   ├── art-direction.md
│   ├── construction-and-qa.md
│   ├── continuity-and-motion.md
│   └── visual-proof.md
└── docs/INSTALL.md
```

**Prompt test:** “Use `$living-presentations`. Explain your narrative spine, prototype plan, cross-slide continuity, native PowerPoint motion plan, and what you will verify through rendered playback.”

A successful prompt response should refer to the actual skill and its reference guides rather than merely claiming it can design cinematic slides.

## Troubleshooting

- **Skill not discovered:** Check the folder path and `SKILL.md`, reload the assistant, and verify the agent's configured skill paths.
- **`git clone` reports destination exists:** The skill may already be installed. Use `git -C <path> pull --ff-only` instead, after confirming the folder is this repository.
- **No animations:** This is a capability/verification problem, not an installation issue. The skill requires native motion authoring and real PowerPoint playback verification where possible; report unsupported effects honestly.
- **Missing visual prototypes:** The skill needs access to actual render/visual inspection facilities. Do not pretend a written concept is an inspected visual.
- **PowerPoint differs from PDF:** A PDF is static. Test Morph, object matching, timing and entrance effects in Slide Show mode.
