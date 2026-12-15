# shopping-shorts-factory

> End-to-end Korean shopping/product shorts video factory — Claude Code skill.
> ElevenLabs TTS + Higgsfield CLI (Nano Banana Pro + Kling 3.0) + ffmpeg → 9:16 vertical MP4 (~30s).

한국어 쇼츠 대본(.md) 한 개와 ElevenLabs API 키 하나만 있으면, 30초짜리 쇼핑/제품 광고 쇼츠가 5분 안에 완성되는 Claude Code 스킬입니다.

## What it does

- Parses a Korean script with Hook / Body / CTA structure (e.g., `04-scripts/위크XX-제품-포맷.md`)
- Generates Korean narration via **ElevenLabs** (default voice: Brian, 서울 억양 광고용 남성)
- Generates reference images via **Higgsfield Nano Banana Pro** (9:16, 2K)
- Generates i2v video clips via **Higgsfield Kling 3.0** (3–15s segments)
- Composes everything with **ffmpeg** — tpad freeze, atempo speed, ASS subtitle burn-in (Pretendard)
- Output: 9:16 720×1280 h264/aac MP4 with Korean burned-in subtitles
- Built-in **A/B testing**: shared body + alternate hook → single-variable clean variant production

## Why this exists

The same workflow was repeated 3 times manually (Hera Black Cushion 비포애프터, A/D안 hook variants, Week04 plan). Repeated patterns + recurring failure modes (ElevenLabs rate limit, atempo > 1.4x rushed Korean, Kling 15s max, libass missing Pretendard) deserved to be captured once so the next run is ~5 minutes instead of ~40.

## Install

```bash
# Clone into your Claude Code global skills directory
cd ~/.claude/skills
git clone https://github.com/ninestonelee/shopping-shorts-factory.git
chmod +x shopping-shorts-factory/scripts/*.sh
```

Or use it as a project-local skill: clone into `.claude/skills/` inside your project.

## Prerequisites

| Tool | How to install |
|------|----------------|
| Higgsfield CLI (authenticated) | `npm i -g @higgsfield/cli && higgsfield auth login` |
| ElevenLabs API key | Sign up at elevenlabs.io, set `export ELEVENLABS_API_KEY=sk_...` |
| ffmpeg + ffprobe | `brew install ffmpeg` |
| Pretendard font (macOS) | `brew install --cask font-pretendard` |

## Usage

In Claude Code, just describe what you want:

```
04-scripts/위크03-헤라블랙쿠션-비포애프터.md 로 쇼츠 만들어줘
```

The skill triggers automatically and Claude orchestrates the pipeline.

For A/B testing:

```
A안과 D안 두 버전 만들어줘. 본문은 같고 훅만 달라
```

The skill will produce two variants sharing body clips (single-variable A/B test condition).

## What it produces

```
output/<topic>/
├── <topic>.mp4              ← final 9:16 30s shorts
├── audio/                   (segment mp3s from ElevenLabs)
├── video/                   (reference pngs + raw mp4s from Higgsfield)
└── final/                   (subs.ass + intermediate)
```

## Cost (Higgsfield credits)

| Scenario | Total credits |
|----------|--------------:|
| Single 28s shorts (3 segments) | ~41 |
| Single 33s shorts (4 segments) | ~60 |
| A/B test (2 videos, shared body) | ~71 |

ElevenLabs cost is negligible (<500 chars per video → free on Creator plan).

## Structure

```
shopping-shorts-factory/
├── SKILL.md                         Main workflow document (~12K)
├── scripts/
│   ├── tts_korean.sh                ElevenLabs TTS (rate-limit defensive)
│   ├── gen_image.sh                 Nano Banana Pro 9:16
│   ├── gen_video.sh                 Kling 3.0 i2v
│   ├── wait_higgsfield.sh           Poll job + extract URL
│   └── assemble_shorts.sh           ffmpeg full pipeline (auto atempo/tpad)
├── references/
│   ├── elevenlabs.md                Voice settings, error handling
│   ├── higgsfield.md                CLI usage, model selection, cost math
│   ├── ffmpeg-pipeline.md           tpad / atempo / concat / ASS recipes
│   └── ab-testing.md                Single-variable methodology + KPIs
└── assets/
    └── subs-template.ass            Pretendard 5-style subtitle template
```

## Default ElevenLabs voice

| Field | Value |
|-------|-------|
| Voice ID | `r2b2z8wPmZeh7CQksHSs` |
| Name | Brian — Korean Seoul accent, male, advertisement |
| Model | `eleven_multilingual_v2` |

Override via `VOICE_ID` env var to use a different voice (e.g., female for cosmetics).

## Notable defenses

- TTS response validated as audio (not JSON error from rate-limit) before saving
- `atempo > 1.4` auto-falls back to freeze-frame video extension (avoids rushed Korean narration)
- All clips renormalized to 720×1280 24fps to handle Kling's 716×1284 / 768×1344 variance
- `fontsdir=~/Library/Fonts` passed to ass filter to prevent Korean glyph rendering failures
- No API keys ever written to skill files; key is read from `$ELEVENLABS_API_KEY` env var only

## License

MIT. See [LICENSE](LICENSE).

## Author

Built by [Ninestone Lee](https://github.com/ninestonelee) as part of the 바이브 코딩 4주 과정 series, refined across Hera/AHC product shorts experiments.
