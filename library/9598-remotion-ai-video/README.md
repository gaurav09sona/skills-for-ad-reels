# remotion-ai-video

> End-to-end pipeline that turns a Chinese narration script (or a reference video URL) into a polished 1920×1080 hand-drawn explainer MP4, with the same character and visual style across every video.

This is the distilled workflow from a multi-month production series on 抖音. It packages every working piece — Remotion template, character assets, BGM, TTS scripts, the CodexNovel 39-beat reference, the SkillGuide 31-beat reference — into one repo that anyone can clone and run locally to produce the same style of video.

## What you get

- A **Remotion 4** project template that renders horizontal 1920×1080 MP4s at 30 fps.
- A **fixed watercolor girl character** in six poses (`book / think / write / push / magnifier / point`) — every new video reuses these assets so the host looks the same.
- A **standard BGM** already normalized to -30 LUFS so it never overpowers the narration.
- An **`edge-tts` script** that synthesizes one MP3 per beat, probes its real duration, and locks the video's per-beat timing to the speech.
- **Pre-rendered examples** (`final/codex-novel-horizontal.mp4`, `final/codex-skill-guide-horizontal.mp4`) and their contact sheets.
- A **distilled 8-lesson course** (`course/00..08`) and **production checklist** that walks you from a fresh clone to a finished video.

## Quick start

```powershell
git clone https://github.com/zhaosenlin12-creator/remotion-ai-video.git
cd remotion-ai-video

# 1) install
python -m pip install edge-tts
cd project-template
npm.cmd install
cd ..

# 2) render the 3-beat demo
python scripts/make_video.py --script examples/demo-3-beats.json
#   -> out/demo-3-beats.mp4  (with contact sheet)
```

To make your own video, copy `examples/demo-8-beats.json` to a new file, edit the `beats` array, and run the same command.

## Project layout

```
remotion-ai-video/
├── README.md                     <- you are here
├── LICENSE
├── .gitignore
├── SKILL.md                      <- the canonical skill (also at .agents/skills/)
├── scripts/                      <- end-to-end automation
│   ├── make_video.py             <- script -> verified MP4
│   └── normalize_bgm.py          <- process a new BGM to -30 LUFS
├── examples/                     <- ready-to-run JSON scripts
│   ├── demo-3-beats.json
│   ├── demo-8-beats.json
│   └── SCHEMA.md
├── project-template/             <- the Remotion project
│   ├── README.md
│   ├── package.json
│   ├── Root.tsx                  <- compositions are registered here
│   ├── src/
│   │   ├── index.ts
│   │   ├── compositions/
│   │   │   ├── CodexNovel.tsx    <- 39-beat reference (hand-crafted visuals)
│   │   │   └── SkillGuide.tsx    <- 31-beat reference (reuses CodexNovel atoms)
│   │   └── data/
│   └── public/
│       ├── audio-novel/          <- CodexNovel TTS (39 clips)
│       ├── audio-skill-guide/    <- SkillGuide TTS (31 clips)
│       ├── bgm/default-tutorial-bgm.mp3   <- standard BGM, -30 LUFS
│       └── presenter-minimax/    <- the 6 fixed character poses
├── course/                       <- 8-lesson walkthrough
│   ├── 00-prerequisites.md
│   ├── 01-reference-analysis.md
│   ├── 02-storyboard-and-script.md
│   ├── 03-minimax-assets.md
│   ├── 04-remotion-animation.md
│   ├── 05-audio-and-mixing.md
│   ├── 06-hyperframes-validation.md
│   ├── 07-student-rebuild.md
│   ├── 08-troubleshooting.md
│   ├── production-checklist.md
│   └── reference-analysis/
│       ├── codex-novel-7669822357413981523.md
│       └── codex-skills-7655913180538998016.md
├── final/                        <- reference outputs
│   ├── codex-novel-horizontal.mp4
│   ├── codex-skill-guide-horizontal.mp4
│   ├── novel-contact.png
│   ├── guide-contact.png
│   └── manifest.json
└── .agents/skills/
    └── reference-driven-handdrawn-video/
        └── SKILL.md
```

## For AI agents

This repo's `SKILL.md` (also at `.agents/skills/reference-driven-handdrawn-video/SKILL.md`) is the canonical instruction set. When the user asks for a reference-driven hand-drawn explainer video, an AI agent should:

1. Read `SKILL.md` and `examples/SCHEMA.md`.
2. Take a topic or a narration script from the user.
3. Break it into 6–10 chapters × 3–5 beats each.
4. Write the JSON to `examples/<name>.json`.
5. Run `python scripts/make_video.py --script examples/<name>.json`.
6. Inspect the contact sheet and iterate.

## The hard rules

- **Character assets are fixed.** Never regenerate the watercolor girl. If a new pose is needed, append it under the same identity prompt and add it to `PRESENTER_BY_CHAPTER` in the composition.
- **BGM loudness is fixed.** `public/bgm/default-tutorial-bgm.mp3` is normalized to -30 LUFS. Use `scripts/normalize_bgm.py` to process any replacement.
- **Output is 1920×1080@30fps, H.264 + AAC 48kHz.** Vertical only when explicitly requested.
- **Validate every output** with `ffprobe + blackdetect + volumedetect` + 8s contact sheet before delivery.
- **Do not put production instructions, prompt text or generation notes in the on-screen captions.**

## Provenance

This repo distils a 2-month production series on 抖音 about Codex-based creative tooling. The first two reference videos are committed in `final/` and the raw 31/39-beat scripts are in `project-template/src/data/`.