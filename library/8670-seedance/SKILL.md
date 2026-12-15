---
name: seedance
description: Generate AI videos using Seedance 2.0 (doubao-seedance) via Volcano Ark API. Supports text-to-video, image-to-video (first/last frame), multi-modal references (image+video+audio), video editing, draft mode, and batch jobs. Use when creating videos, generating video content, or automating Seedance video production with Codex.
---

# Seedance Video Generation (Volcano Ark)

Uses `scripts/seedance_api.py` to call Seedance 2.0 via Volcano Ark API.

**Models**: `doubao-seedance-2-0-260128` (standard) / `doubao-seedance-2-0-fast-260128` (fast)
**Docs**: https://www.volcengine.com/docs/82379/2291680

## Setup

```powershell
$env:ARK_API_KEY = "ark-xxxxxxxxx"
```

## Quick Start

```bash
# Text-to-video, standard quality
python scripts/seedance_api.py -p "A cat in a sunny garden, cinematic slow pan" -d 5

# Fast model + draft (cheapest test)
python scripts/seedance_api.py -p "test prompt" --fast --draft -d 5

# Portrait, 1080p, 10s
python scripts/seedance_api.py -p "Product showcase" --portrait --resolution 1080p -d 10

# Image-to-video with first/last frame control
python scripts/seedance_api.py -p "Smooth transition" --image https://.../first.png --image https://.../last.png -d 5

# Multi-modal: images + reference video + audio
python scripts/seedance_api.py -p "First-person fruit tea ad..." --image https://.../pic1.jpg --image https://.../pic2.jpg --video https://.../ref.mp4 --audio https://.../bgm.mp3 -d 11

# Query existing task
python scripts/seedance_api.py --query cgt-xxxxxxxxxxx

# Batch mode
python scripts/seedance_api.py --batch jobs.json
```

## Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `-p / --prompt` | (required) | Video generation prompt |
| `-d / --duration` | 5 | Duration in seconds (4-15) |
| `--ratio` | 16:9 | Aspect ratio: 21:9, 16:9, 4:3, 1:1, 3:4, 9:16, adaptive |
| `--portrait` | - | 9:16 shortcut |
| `--landscape` | - | 16:9 shortcut |
| `--square` | - | 1:1 shortcut |
| `--ultrawide` | - | 21:9 shortcut |
| `--adaptive` | - | Auto-match input image ratio |
| `--resolution` | 720p | 480p, 720p, 1080p (fast: 480p/720p only) |
| `--fast` | - | Use doubao-seedance-2-0-fast (cheaper, faster) |
| `--draft` | - | Draft mode (fastest, cheapest) |
| `--image` | - | Reference image URL (repeatable, max 9) |
| `--video` | - | Reference video URL (repeatable, max 3) |
| `--audio` | - | Reference audio URL (repeatable, max 3) |
| `--no-audio` | - | Disable audio generation |
| `--return-last-frame` | - | Also download last-frame PNG |
| `--service-tier` | default | default or flex (offline) |
| `--query <id>` | - | Check existing task, download if ready |

## Prompt Rules (from official docs)

Use "素材类型+序号" format to reference media:
- `图片1` = first `--image` in the content array
- `视频1` = first `--video`
- `音频1` = first `--audio`

Example: "全程使用视频1的第一视角构图，首帧为图片1，背景音乐为音频1"

## Batch JSON Format

```json
[
  {
    "prompt": "video description...",
    "duration": 5,
    "ratio": "portrait",
    "resolution": "1080p",
    "fast": true,
    "images": ["https://..."],
    "output": "video_01.mp4"
  }
]
```

## Automation

Schedule with Codex Automations:

```
$seedance Generate a portrait 1080p video of [topic], save to outputs/
```

## Troubleshooting

- **401**: Check ARK_API_KEY
- **Timeout**: Generation takes ~3-5 min. Increase `--timeout`
- **No video_url**: Use `--json` to inspect raw response
- **Frame jumping**: Use `--adaptive` ratio or crop input image to target resolution
- **Personal RPM limit**: 180 req/min; Enterprise: 600
