# Grok Video Editing Skill

[![License](https://img.shields.io/github/license/AlizayAyesha/grok-video-editing-skill)](LICENSE) [![GitHub stars](https://img.shields.io/github/stars/AlizayAyesha/grok-video-editing-skill?style=social)](https://github.com/AlizayAyesha/grok-video-editing-skill/stargazers) [![Last commit](https://img.shields.io/github/last-commit/AlizayAyesha/grok-video-editing-skill)](https://github.com/AlizayAyesha/grok-video-editing-skill/commits/main) [![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/AlizayAyesha/grok-video-editing-skill/pulls) ![ffmpeg](https://img.shields.io/badge/ffmpeg-required-green) ![Playwright](https://img.shields.io/badge/Playwright-Chromium-2EAD33)

![Demo: sample render built from the synthetic test recording](docs/demo.gif)

_Demo: the first 14 s of `./build.sh v1` run on the bundled synthetic sample recording._

If this is useful, a ⭐ helps others find it.

Make polished, on-brand product videos with code. Record your screen, cut the best moments, animate titles and captions in your brand colours, add a generated soundtrack, and render a 1080p MP4, all without a video editor.

Grok Bot used this workflow to make the launch video for Zar Labs' open-source [Leads Marketing Tool](https://github.com/AlizayAyesha/leads-marketing-tool). `SKILL.md` is written for AI agents; this README is for people.

## Requirements
- ffmpeg
- Node.js 18+
- Python 3 with `numpy` and `scipy` (`pip install numpy scipy`)
- Linux with X11 for screen recording (rendering works anywhere Chromium runs)

## Quick start
```bash
cp -r template my-video && cd my-video
npm install && npx playwright install chromium
./scripts/sample_recording.sh        # or: ./scripts/record.sh recordings/raw.mp4 :0 1280x800
./build.sh v1                        # -> renders/v1/Video_v1.mp4
./scripts/contact_sheet.sh renders/v1/Video_v1.mp4
```

## Make it yours
| File | What to change |
|---|---|
| `theme.json` | Brand colours, fonts, logo (example: `themes/zarlabs.json`) |
| `clips.json` | Which recording to use and which seconds to cut for each clip |
| `src/data.js` | Scenes, timings, on-screen text, captions |
| `plan/beats.json` | When sound effects hit |
| `src/scenes/*.js` | Scene designs (Canvas 2D) |

Fonts and logos aren't included. Add your own licensed files to `template/assets/`.

## License
MIT © 2026 Zar Labs

---
**Built by [Zar Labs](https://zarlabs.online)**
