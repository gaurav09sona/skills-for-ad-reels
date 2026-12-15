# Cutscene

A director's cut where every beat gets its own little 3D world.

## What it looks like

- A new world per beat: a laptop on grass, flat orange and red rooms, a theatre stage, a gold price you fly through, a voxel desk, a cloud tunnel, a tron-grid library, a dot cosmos
- Two pixel-art characters: a detective-builder in a flat cap and long coat, and an orange block Claude in a fedora
- Every key word slammed in as extruded 3D type
- Hard cuts, pixel-block wipes, flashes, zoom punches, RGB split and pixelate dissolves
- A comment panel at the end

## Good for

YouTube-style landscape versions of a reel script, motion-graphics explainers, intros and trailers.

## Specs

| | |
|---|---|
| Format | 16:9 landscape (1920x1080), 30-45 s |
| Built with | three.js, rendered frame by frame in headless Chrome, encoded with ffmpeg |
| Voice and sound | One ElevenLabs narrator, a music bed and a synthesized sound kit |
| You need | Node.js, Chrome or Chromium, ffmpeg, and an ElevenLabs API key in `.env` (`ELEVENLABS_API_KEY=...`) |

## Use it

Copy this folder into your Claude skills folder (`~/.claude/skills/cutscene`), then ask:

> make a cutscene video about how one prompt built a whole website

The full build (script rules, the exact look, voice, directing, render, sound, checks) is in [SKILL.md](SKILL.md). Its worked example uses a placeholder topic, so swap in your own.
