# Higgsfield Skill for Claude Code

A Claude Code skill for generating cinematic AI videos and images via the [Higgsfield Cloud API](https://cloud.higgsfield.ai/).

## What it does

- **Text-to-Video** — describe a scene, get a cinematic video
- **Image-to-Video** — animate a still image with motion effects
- **Presets** — cinematic, UGC, commercial, documentary, anime styles
- **Status polling** — tracks generation progress automatically

## Quick Start

1. **Get an API key** at [cloud.higgsfield.ai](https://cloud.higgsfield.ai/)
2. **Set the env var:**
   ```bash
   export HIGGSFIELD_API_KEY="hfsk_your_key_here"
   ```
3. **Install the skill:**
   ```bash
   ln -s /path/to/higgsfield-skill ~/.claude/skills/higgsfield
   ```
4. **Use it:** Ask Claude Code to "generate a video of..." or "create a cinematic video..."

## Skill Details

See [SKILL.md](./SKILL.md) for full documentation including API endpoints, presets, error handling, and examples.

## License

MIT
