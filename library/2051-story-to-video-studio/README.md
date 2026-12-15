# Story to Video Studio

> Give Codex a story. Get an editable AI-video production package powered by Dreamina/即梦.

`story-to-video-studio` is an open-source Codex Skill that turns a story, novel excerpt, treatment, or screenplay into a complete video workflow:

**story adaptation → character bible → shot list → Dreamina generation → rough cut → subtitles → aligned audio stems → QA**

It is built for creators who want more than a flattened MP4. Every project remains editable in Premiere Pro, DaVinci Resolve, Final Cut Pro, or CapCut.

## Why this project

Most AI-video tools stop after generating isolated clips. This Skill gives Codex the production discipline to finish the job:

- adapts prose into a self-contained dramatic arc;
- locks characters, costumes, props, and locations before bulk generation;
- writes still-image and motion prompts for every shot;
- controls the official Dreamina CLI;
- estimates and guards credit spending;
- assembles a text-free picture master;
- exports SRT and role-separated dialogue text;
- delivers music, ambience, SFX, narration, and dialogue stems from `00:00`;
- catches one-frame flashes, duration drift, squeals, clipping, and missing files.

## Dreamina integration

The included provider adapter supports:

| Workflow | Dreamina command |
|---|---|
| Text to image | `text2image` |
| Image to video | `image2video` |
| First/last frame video | `frames2video` |
| Multi-frame story | `multiframe2video` |
| All-around reference | `multimodal2video` |
| Text to video | `text2video` |
| Credits and tasks | `user_credit`, `list_task`, `query_result` |

Generation is **dry-run by default**. Credits can only be spent when `--execute` is explicitly supplied.

## Production flow

```mermaid
flowchart LR
    A["Story or script"] --> B["Adaptation and timed screenplay"]
    B --> C["Character and location bible"]
    C --> D["Shot manifest and prompts"]
    D --> E{"Approval and budget gate"}
    E --> F["Dreamina generation"]
    F --> G["Picture assembly"]
    G --> H["Narration, dialogue, music and SFX"]
    H --> I["SRT and aligned stems"]
    I --> J["Frame-level and audio QA"]
    J --> K["Editable delivery package"]
```

## Install

### 1. Install the official Dreamina CLI

```bash
curl -s https://jimeng.jianying.com/cli | bash
dreamina login
```

### 2. Install the Skill

Copy this repository into your Codex Skills directory:

```text
~/.codex/skills/story-to-video-studio
```

Restart Codex, then invoke:

```text
Use $story-to-video-studio to turn this story into an editable 90-second video package.
```

## Quick start

Create a project:

```bash
python scripts/init_project.py "./my-video" "My Video"
```

After Codex creates the screenplay and shot manifest, inspect the estimated cost:

```bash
python scripts/estimate_budget.py "./my-video"
```

Dry-run a Dreamina job:

```bash
python scripts/dreamina_provider.py submit assets/dreamina-job.example.json
```

Submit only after approval:

```bash
python scripts/dreamina_provider.py submit assets/dreamina-job.example.json --execute
```

Export dialogue and subtitles:

```bash
python scripts/export_dialogue.py voice_plan.json delivery/subtitles
```

Validate the final editing package:

```bash
python scripts/qa_package.py delivery
```

## Delivery package

```text
09_delivery/
├── picture_silent_textless_1080p.mp4
├── full_mix_48k_24bit.wav
├── stems/
│   ├── music_48k_24bit.wav
│   ├── original_ambience_48k_24bit.wav
│   ├── designed_sfx_48k_24bit.wav
│   ├── narration_48k_24bit.wav
│   └── dialogue_character_name_48k_24bit.wav
└── subtitles/
    ├── all_dialogue.srt
    ├── narrator.srt
    ├── character_name.srt
    └── character_name.txt
```

## Privacy and safety

- No credentials are stored by this repository.
- OAuth state remains inside the official Dreamina CLI.
- Executable paths are discovered through `PATH` or `DREAMINA_CLI`.
- Logs redact tokens, cookies, authorization values, device codes, user codes, and home paths.
- `.env`, OAuth files, cookies, tokens, logs, downloads, and generated media are ignored.
- Run `python scripts/privacy_scan.py .` before publishing.

## Requirements

- Codex with local Skills support
- Python 3.10+
- FFmpeg
- Official Dreamina CLI for Dreamina generation

## Status

The project currently provides a complete local production framework and official Dreamina CLI adapter. Model availability, credit prices, and provider limits may change; verify them before large generation batches.

## License

MIT
