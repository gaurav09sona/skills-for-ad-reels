```
███╗   ██╗  ██████╗  ████████╗     ███████╗  ██████╗  ██████╗  ██████╗  ██╗   ██╗
████╗  ██║ ██╔═══██╗ ╚══██╔══╝     ██╔════╝ ██╔═══██╗ ██╔══██╗ ██╔══██╗ ╚██╗ ██╔╝
██╔██╗ ██║ ██║   ██║    ██║        ███████╗ ██║   ██║ ██████╔╝ ██████╔╝  ╚████╔╝
██║╚██╗██║ ██║   ██║    ██║        ╚════██║ ██║   ██║ ██╔══██╗ ██╔══██╗   ╚██╔╝
██║ ╚████║ ╚██████╔╝    ██║        ███████║ ╚██████╔╝ ██║  ██║ ██║  ██║    ██║
╚═╝  ╚═══╝  ╚═════╝     ╚═╝        ╚══════╝  ╚═════╝  ╚═╝  ╚═╝ ╚═╝  ╚═╝    ╚═╝
                    ▶  V I D E O   E D I T I N G   S K I L L  ◀
```

An agent skill for Claude Code and Codex that turns raw footage into short vertical
videos (Reels, TikTok, Shorts): storyboarding, cropping, subtitles, audio cleanup,
and checked 1080 × 1920 exports. It also recognizes editable composition projects,
including nested HyperFrames projects with an `index.html` and `compositions/` folder.

`SKILL.md` is what the agent reads. This file is for humans.

## Install

> [!IMPORTANT]
> **Requirements**
> - `ffmpeg` + `ffprobe` — cutting, cropping, audio cleanup, export, export checks
> - `python3` 3.9+ — bundled scripts
> - Speech-to-text — reuse a local Whisper runtime and model, preferably with acceleration suited to the machine (`whisper-cli` / whisper.cpp, or `faster-whisper` where appropriate)
> - Optional Python libs — `numpy`, `opencv-python`, `mediapipe` (tracking, punch-ins, title-behind-head masks)
>
> Missing something? The agent checks and installs it for you (Python packages into a project `.venv`, system tools via pacman / apt / brew / winget). If `sudo` is needed, it shows you the exact command to run.

Transcription first checks the installed runtime, model, CPU, GPU, and available backend. Pedro's desktop uses the existing Vulkan `whisper-cli` and `ggml-large-v3-turbo.bin`; other machines select a suitable backend and verify it on a short sample. See [transcription setup](references/transcription.md) for commands, shared-library troubleshooting, and performance checks.

```bash
# dependencies
sudo pacman -S ffmpeg                    # or apt / brew / winget

# make the skill visible to Claude Code and Codex
python3 scripts/install-skill.py
```

The installer links Claude Code at `~/.claude/skills/video-editing` and Codex at `~/.agents/skills/video-editing`. If this folder already lives directly in `~/.agents/skills`, Codex already discovers it and no extra link is created. Existing files or links pointing elsewhere are preserved; rerunning is safe. Keep this folder in place while either app uses it.

Invoke `/video-editing` in Claude Code or `$video-editing` in Codex; both also pick it up automatically for video-editing requests. These paths are for local Claude Code and Codex, not the Claude web app. See the [Claude Code skill docs](https://code.claude.com/docs/en/skills) and [Codex skill docs](https://learn.chatgpt.com/docs/build-skills).

## Project folder layout

Run the agent inside one folder per client/shoot. For a new project, the skill can scaffold this with `scripts/init_project.sh` (creates only missing folders and never moves or overwrites files):

```
<project>/
├── brief.md                  # audience, goal, language, clips wanted
├── sources/                  # raw footage (never modified)
├── assets/
│   ├── logos/                # signature / logo
│   ├── fonts/
│   └── music/
├── references/               # example videos + notes.md
├── work/                     # derived media (proxies, cleaned audio, masks)
├── transcripts/
├── compositions/             # storyboards, edit records, project files
└── exports/                  # <topic>-reel-01-v01.mp4 + .srt
```

HyperFrames edits live in `compositions/<slug>/` (own `index.html`, `hyperframes.json`, `assets/`). To avoid two copies of the same media, clip-specific files are rendered straight into the composition's `assets/`, and shared campaign assets (logos, outro, fonts, music) are **hard-linked** from the top-level `assets/` instead of copied. Run `scripts/dedupe_assets.sh <project>` to find existing duplicates (`--apply` links them).

Projects with a different structure still work: the skill maps what's there and tells you what it will use.

## Scripts

| Script | What it does |
|---|---|
| `init_project.sh [dir]` | Create the folder layout above |
| `dedupe_assets.sh [dir] [--apply]` | Find media duplicated into `compositions/*/assets/` and replace with hard links (dry-run by default) |
| `check-video-export.py video.mp4 [--width W --height H]` | Read-only geometry, timing and decode checks for an export |
| `install-skill.py [--home DIR]` | Link the skill into Claude Code and Codex |

## Docs

- `references/storyboard.md`: footage review, clip recommendation, storyboard fields
- `references/style.md`: references & assets, story and pacing, framing, titles, branding
- `references/formats.md`: export sizes and platform safe zones
- `references/captions.md`: caption rules
- `references/transcription.md`: local Whisper reuse, CPU/GPU backend selection, transcription commands and checks
- `references/audio.md`: audio treatment
- `references/export.md`: export settings, verification checklist, delivery
- `references/ffmpeg-recipes.md`: inspect, cut, reframe, clean audio, burn captions
