---
name: video-generator
description: Create and render free/open-source educational explainer videos for high-school math, physics, biology, chemistry, and similar problem walkthroughs. Use when Codex needs to automatically generate narrated lesson videos, problem-solution videos, subtitles, scripts, slides, ffmpeg video assembly, or batch educational video production without paid APIs.
---

# Video Generator

## Overview

Use this skill to turn a topic, textbook problem, or solved outline into a short educational MP4. Default to free, local, and open-source tooling; do not use paid APIs or hosted proprietary video services unless the user explicitly asks for them.

## Workflow

1. Clarify the input only when required facts are missing: subject, problem statement, target grade, desired length, aspect ratio, or language.
2. Read `references/lesson-video-workflow.md` when building a new high-school lesson plan or checking subject-specific explanation quality.
3. Create a lesson plan JSON using `assets/lesson_plan_template.json` as the shape.
4. Keep slide text short and put the full teacher-style explanation in each slide's `narration`.
5. Render with `scripts/render_lecture_video.py`.
6. Verify the MP4 exists, has the expected duration, and that the first rendered frame is not blank.

## Rendering

Required local tools:

- Python 3
- `ffmpeg` available on `PATH`, or Python package `imageio-ffmpeg`
- Python package `Pillow`

Optional local/free tools:

- `pyttsx3` for offline OS text-to-speech
- `edge-tts` for more natural free online narration voices
- `matplotlib` or `manim` for custom diagrams and formula animations
- `piper` for higher-quality local TTS when the user has models installed

Basic command:

```bash
python scripts/render_lecture_video.py --plan lesson.json --out lesson.mp4
```

Useful options:

```bash
python scripts/render_lecture_video.py --plan lesson.json --out lesson.mp4 --aspect 9:16 --tts auto
python scripts/render_lecture_video.py --plan lesson.json --out lesson.mp4 --aspect 9:16 --tts edge --voice zh-CN-XiaoxiaoNeural
python scripts/render_lecture_video.py --plan lesson.json --out lesson.mp4 --aspect 16:9 --tts none
python scripts/render_lecture_video.py --plan lesson.json --out lesson.mp4 --size 1080x1920 --workdir build/lesson-001
```

The renderer also writes an `.srt` subtitle file next to the MP4. If TTS is unavailable, still deliver the silent video plus the subtitle file and explain the missing local dependency.

## Lesson Plan Rules

Use this JSON shape:

```json
{
  "title": "Video title",
  "subject": "math",
  "grade": "high school",
  "language": "zh-CN",
  "slides": [
    {
      "heading": "Short slide heading",
      "problem": "Optional problem statement",
      "bullets": ["Short visual point 1", "Short visual point 2"],
      "equations": ["Optional equation or formula"],
      "answer": "Optional final answer or key takeaway",
      "narration": "Full spoken explanation for this slide.",
      "duration": 8
    }
  ]
}
```

For math and physics, solve the problem independently before writing the script. Show definitions, formulas, substitutions, units, and final answer. For biology, define key terms, describe mechanisms step by step, and avoid unsupported claims. Prefer clean slide diagrams and formula boards over decorative AI imagery.

## Batch Use

For multiple questions, create one plan JSON per question and render them one at a time. Keep filenames deterministic, such as `math-quadratic-001.json` and `math-quadratic-001.mp4`. When batching, summarize failed renders with the exact command and stderr snippet.
