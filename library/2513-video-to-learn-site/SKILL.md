---
name: video-to-learn-site
description: Turn a recorded talk, webinar, lecture, or screen-recording video into a searchable VuePress learning site. Use when the user has a video and wants to study/learn from it — extract distinct slides/frames, transcribe the speech, OCR the slide text, and assemble a navigable documentation site with the transcript and slides inline.
---

# Video to Learn Site

## Purpose

Convert a long recorded video (talk, sharing session, webinar, course, screen recording) into a structured, searchable VuePress learning site so the user can quickly study the content. The pipeline extracts the distinct slides/frames, transcribes the speech, OCRs the slide text, and assembles a navigable doc site.

## Use When

Use this skill when the user:

- Has a video (mp4/mov) of a talk/lecture/sharing/webinar and wants to "study from it" or "turn it into notes / a notes site".
- Asks to extract slides from a video, transcribe the audio, or OCR the slides.
- Wants a VuePress (or similar docs) site generated from a video.

Do NOT use it for: short clips, pure video editing, or when the user only wants a transcript with no site.

## Default Operating Mode

- Assume the user wants a learning site (VuePress) unless they ask only for raw materials (frames / transcript / OCR).
- Keep the final site minimal: a home page, one page per major section/talk, and a summary page.
- Embed the extracted slides as figures alongside the corrected transcript so text and the original slide are viewable together.
- macOS Apple Silicon default for transcription via `mlx_whisper`; on other platforms fall back to `faster-whisper` / `openai-whisper` (see `references/workflow.md`).

## Workflow

1. Prepare the working directory and extract audio.
   - Put the source video in a working folder.
   - Run `scripts/extract_audio.sh <video> audio_16k.wav` to get a 16k mono wav for whisper.

2. Extract distinct slides/frames.
   - Run `scripts/extract_slides.py <video>` (optional 2nd arg = sample step seconds, default 5).
   - It samples one frame every N seconds, drops near-duplicate consecutive frames via perceptual hash, renames kept frames with timestamps, and writes `slides_manifest.txt` (`idx \t seconds \t path`).
   - Output: `slides/slide_NNN_MMmSSs.jpg`.

3. Transcribe the speech.
   - Run `scripts/transcribe.py audio_16k.wav`.
   - Produces `transcript.txt` (full text) and `transcript_timed.txt` (`[HH:MM:SS - HH:MM:SS] segment text`).
   - Note the detected language and segment count.

4. OCR the slides.
   - Run `scripts/ocr_slides.py`.
   - Reads `slides_manifest.txt`, runs tesseract `chi_sim+eng` on each slide, drops text-near-duplicate slides, and writes `slides_ocr.md` (`## [MM:SS] file` + OCR text).
   - If OCR is poor, treat the slide images as figures only and rely on the transcript.

5. Cross-check transcript + OCR and author the content.
   - Read `transcript_timed.txt` and `slides_ocr.md`.
   - Merge them into a corrected, sectioned narrative. Where the transcript is vague, use slide OCR to disambiguate numbers/terms; where slides are sparse, follow the speech.
   - This is the AI reasoning step — do not script it.

6. Scaffold and build the VuePress site.
   - Run `scripts/scaffold_vuepress.py <site_dir>` to create the project, copy `slides/` into `docs/.vuepress/public/slides/`, and write `package.json` + `config.js` + a `README.md` skeleton.
   - Write one Markdown page per major section (embedding the relevant slide figures), a home page, and a summary page.
   - `cd <site_dir> && pnpm install && pnpm docs:build` (or `docs:dev` to preview). Add `sass-embedded` if the build asks for it.

## Script Usage

```bash
# 1. audio
bash scripts/extract_audio.sh talk.mp4 audio_16k.wav

# 2. frames / slides
python3 scripts/extract_slides.py talk.mp4 5

# 3. transcript
python3 scripts/transcribe.py audio_16k.wav

# 4. OCR
python3 scripts/ocr_slides.py

# 5. (author content — done by the assistant)

# 6. scaffold + build
python3 scripts/scaffold_vuepress.py learn-site
cd learn-site && pnpm install && pnpm docs:build
```

## Prerequisites

See `references/workflow.md` for install commands. Required: `ffmpeg`, `tesseract` with `chi_sim`+`eng` (or your languages), Python `Pillow`+`imagehash`+`mlx_whisper` (Apple Silicon) or `faster-whisper`, and Node 20+ with `pnpm` for VuePress.

## Quality Bar

- Slides: keep only visually distinct frames; do not flood the site with near-duplicate images.
- Transcript: prefer timestamped segments for navigation; correct obvious OCR/ASR errors in the authored narrative.
- Site: minimal and navigable; embed slides next to the related text; surface a summary page for "quick study".
