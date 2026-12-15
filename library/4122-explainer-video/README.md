# explainer-video

A Claude-compatible skill for producing narrated **explainer videos** on [fal.ai](https://fal.ai).

It chains: ElevenLabs voice (clone + single-pass `eleven-v3` TTS) + `scribe-v2` word timestamps, Krea 2 LoRA scene images, `veo3.1/lite` image-to-video with `grok-imagine` as a fallback, ffmpeg stop-motion assembly, and ElevenLabs music + placed sound effects mixed under the narration.

Pairs well with the companion [`krea-2-lora`](https://github.com/<you>/krea-2-lora) skill, which produces the custom style LoRA used for the scene images (any Krea 2 LoRA works).

## Install (Claude Code)

```bash
git clone https://github.com/<you>/explainer-video ~/explainer-video
ln -s ~/explainer-video ~/.claude/skills/explainer-video
```

The skill lives at the repo root (`SKILL.md` + `references/`).

## Requirements

- `FAL_KEY` in the environment (read via `fal_client`; never hardcode it).
- Python 3 with `fal_client` and `Pillow`; `ffmpeg` / `ffprobe`.

## Layout

- `SKILL.md` — the skill entry point (pipeline + hard rules)
- `references/` — endpoints, voice & timing, images & clips, assembly/audio/QA
- `references/scripts.md` — runnable Python templates (as code blocks): `build_scenes.py`, `gen_clips.py`, `assemble.py`, `add_music_sfx.py`

Set your own ElevenLabs voice id and trained LoRA URL in each template's `CONFIG` block. Keep API keys and private URLs out of the repo (`.gitignore` excludes `.env*`).
