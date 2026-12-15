# sprite-forge

AI-generated 2D game art for Unity (sprites, icons, 9-slice UI, backgrounds, spritesheets) with in-editor pixel checks, review sheets, reports and feedback routing.

A Claude Code skill. Install it once per machine and type the slash command in any Unity project session.

```
/sprite-forge a gold coin currency icon, casual glossy
/sprite-forge --plan pixel art 8-frame walk cycle for a 32px tall character
```

## Requirements

- Unity 6.0 or newer with Unity AI enabled and the project linked to Unity Cloud; generation spends Unity AI credits.
- The Unity MCP server connected to Claude Code.
- Python 3 with Pillow.

## Install

For every project on this machine:

```bash
git clone https://github.com/Eshannaithani/sprite-forge.git ~/.claude/skills/sprite-forge
```

For one project only, clone into that project's `.claude/skills/sprite-forge` instead. Update with `git pull` in that folder.

## How it works

Read `SKILL.md` for the stages and rules; the `references/` files hold the defaults and checklists the stages use; `assets/` holds the editor script the skill installs into the project on first use; `scripts/` holds the Python helpers; `evals/evals.json` holds plan-only test prompts that cost no credits.

Several of these skills share a project descriptor at `.claude/game-project.json` (written by game-bootstrap, schema in its `references/descriptor.md`). Game-specific details such as palettes, scene paths, capture menus and hooks belong in that file or in the project's own config, not in the skill.

## Related skills

asset-forge (3D assets), sprite-forge (2D art), audio-forge (audio), game-bootstrap (project setup), playtest (verified play sessions), ship (audit, build, listing). Each is its own repo under the same account.

## License

MIT.
