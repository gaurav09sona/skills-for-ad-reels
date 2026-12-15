# horizon-montage-generic

**English** | [简体中文](README.zh-CN.md)

An [Agent Skill](https://agentskills.io) for making 20–25 second brand films out of 30–40 still images. Every still shows one curved edge (a planet limb, a loaf of bread, a chalk drawing, a petal), and all of those edges are registered to the same arc in frame, so hard cuts between unrelated worlds read as one continuous camera move. A three-beat serif line sits on the horizon, the cuts accelerate from about 1 s to 5 frames, and the film resolves on a planet-limb end card that loops seamlessly.

It works with any image model and any agent that reads `SKILL.md`. The skill writes one prompt per shot; you (or a small adapter) generate the stills with whatever model you like. Horizon registration, the timeline, a cut-synced procedural score, the Remotion render and the QA sheets are all included.

![Eight generated stills from different worlds, all sharing one arc](docs/shots_grid.jpg)

*Honey, the Sun, a chalk drawing, a thermal image, a paper collage, clouds, agate and crayon: different materials, one horizon.*

## What you get

### Horizon registration sheet

![Registration sheet: detected arc overlaid on every shot](docs/registration_sheet.jpg)

`scripts/register_horizons.py` finds the curved edge in every still, fits a parabola, extends the sky where needed and scales/offsets each shot so the edges coincide. The sheet overlays the target arc (green) and the detected arc (magenta) on every tile, so a bad detection is obvious at a glance. Fix those with `data/registration_overrides.json`.

### QA contact sheet

![QA contact sheet of every cut in the rendered film](docs/qa_sheet.jpg)

`scripts/qa_sheet.py` samples the rendered MP4: one frame per shot, the title beats ("Every word / becomes / a world", with the `l` growing in), the end beats and the loop seam. Your agent reads this sheet to check the film before handing it over.

### End card

![End card: brand lockup above the planet limb](docs/poster.jpg)

The film resolves to a code-drawn planet limb with the brand mark and name. This frame doubles as the poster. The example uses the placeholders "Your Brand" and "Your tagline here."

All images come from the worked example in [`examples/every-word-becomes-a-world/`](examples/every-word-becomes-a-world/) (23.5 s, 34 shots).

## Install

### With the `skills` CLI (any agent)

```bash
npx skills add y-wi/horizon-montage-generic
```

[`skills`](https://github.com/vercel-labs/skills) detects the agents you have installed and copies or symlinks the skill into each one's skills folder. Useful flags: `-g` installs for your user instead of the current project, `-a <agent>` picks agents (`claude-code`, `codex`, `cursor`, `gemini-cli`, `github-copilot`, …), and `-y` skips the prompts. For example:

```bash
npx skills add y-wi/horizon-montage-generic -g -a codex -a cursor -y
```

### Manual copy

The skill is the repository root (`SKILL.md` sits at the top), so cloning it into a skills folder is enough. The folder name must stay `horizon-montage-generic`.

```bash
git clone --depth 1 https://github.com/y-wi/horizon-montage-generic <skills-folder>/horizon-montage-generic
```

| Agent | Personal (all projects) | Per project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/`, `.claude/skills/` or `.agents/skills/` |

Any other agent that supports the [Agent Skills](https://agentskills.io) format works the same way. If yours doesn't load skills at all, clone the repo anywhere and tell the agent to read `SKILL.md` and follow it.

### Claude Code plugin (optional)

The repo is also a Claude Code plugin marketplace:

```text
/plugin marketplace add y-wi/horizon-montage-generic
/plugin install horizon-montage-generic@y-wi
```

## Quick start

Ask your agent for something like *"make a 23-second horizon-montage launch film for my app"*. It follows `SKILL.md`; the steps it runs are:

```bash
# 0. copy the template into your project (<skill-dir> = the folder holding SKILL.md)
cp -r <skill-dir>/template promo/my-film && cd promo/my-film && npm install

# 1. (optional) measure a reference video: cut rhythm, arc height, palette
python3 scripts/analyze_reference.py ref.mp4 out/reference

# 2. write data/shotlist.json + data/film.config.json, then export the prompts
python3 scripts/gen_shots.py            # -> out/prompts.json, out/prompts.md

# 3. generate each still with ANY image model, save as public/shots_raw/<id>.png

# 4. register the horizons, then look at out/registration_sheet.jpg
python3 scripts/register_horizons.py

# 5. timeline and score
python3 scripts/build_timeline.py
python3 scripts/score.py && python3 scripts/score_check.py   # out/score_check.png

# 6. render and QA
npm run render                           # out/horizon-film.mp4
python3 scripts/qa_sheet.py out/horizon-film.mp4             # out/qa_sheet.jpg
```

Preview single frames before a full render with `npx remotion still src/index.ts HorizonFilm out/f.jpg --frame=120`.

## Optional: generate the stills automatically

`gen_shots.py` can call a generator for every shot that doesn't have an image yet (it skips existing files, retries, and logs to `data/gen_log.jsonl`):

```bash
# a Python file that defines generate(prompt, size, out_path, *, aspect, ref, refnote, shot)
python3 scripts/gen_shots.py --adapter scripts/adapters/my_adapter.py --jobs 2

# or wrap any command-line tool
python3 scripts/gen_shots.py --cmd 'mytool --prompt-file {prompt_file} --size {size} -o {out}'
```

Start from [`template/scripts/adapters/example_adapter.py`](template/scripts/adapters/example_adapter.py). Keep API keys in your environment, not in the project. Add `--force` to regenerate.

## Requirements

- Node.js 18+ and npm (Remotion 4; the first render downloads a headless Chrome)
- Python 3 with `numpy` and `Pillow` (`pip install numpy pillow`)
- `ffmpeg` and `ffprobe` on `PATH` (reference analysis, QA sheet, web export)
- An image model or tool of your choice; nothing is bundled or required

## Repository layout

```text
SKILL.md        the skill: workflow and rules for the agent
references/     style bible, shot prompting, production lessons, QA checklist
template/       Remotion project + Python scripts, copied per film
examples/       worked example: config, shot list, overrides, sheets, poster
docs/           README images
.claude-plugin/ optional Claude Code marketplace manifest
```

## License

[MIT](LICENSE) © 2026 y-wi
