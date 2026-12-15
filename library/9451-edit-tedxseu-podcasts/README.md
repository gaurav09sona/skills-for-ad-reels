# TEDxSEU Long-Form Podcast Editing Skill

A portable Codex skill for turning raw TEDxSEU long-form interview recordings into reproducible, reviewable podcast releases.

It keeps a declarative `episode_plan.json` as the source of truth, then provides helpers to validate source ranges and exclusions, generate a readable transcript from ASR segments, and render a WAV/MP3 master with FFmpeg.

## Included workflow

- Inventory source recordings without overwriting them.
- Build a speaker-aware paper edit and a multi-quote cold open.
- Test restoration choices on short auditions before processing the full episode.
- Record cuts, music provenance, chapters, and requested removals in `episode_plan.json`.
- Validate the plan, render the episode, and complete automated plus full-listening QA.

Read [SKILL.md](SKILL.md) for the full operating procedure. The references directory contains the editorial rules, plan schema, and production checklist.

## Requirements

- Python 3.10+
- FFmpeg and FFprobe on `PATH`

The helper scripts use only the Python standard library. Music generation, ASR, and denoising are intentionally provider-agnostic: keep their credentials and project-specific configuration outside this repository.

## Quick start

```bash
python3 scripts/validate_episode_plan.py episode_plan.json \
  --selection work/editorial/selection.json

python3 scripts/build_plan_transcript.py episode_plan.json \
  --asr-dir work/asr \
  --output 剪辑文字版.md

python3 scripts/render_episode.py episode_plan.json \
  --output-dir deliverables/review-v1
```

Use relative source paths in portable plans. Never commit raw recordings, ASR output containing private speech, generated releases, API keys, or client/project-specific notes.

## Install as a Codex skill

Clone this repository into your Codex skills directory and use the `edit-tedxseu-podcasts` skill in a task. The skill entrypoint is [SKILL.md](SKILL.md).

## License

[MIT](LICENSE)
