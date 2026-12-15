# video-to-learn-site

A reusable CodeBuddy skill that turns a recorded talk / webinar / lecture / screen-recording video into a **searchable VuePress learning site**.

Pipeline:

1. **Extract audio** from the video (ffmpeg → 16k mono wav).
2. **Extract distinct slides/frames** (ffmpeg sample + perceptual-hash dedup).
3. **Transcribe the speech** (mlx-whisper / faster-whisper).
4. **OCR the slides** (tesseract chi_sim+eng).
5. **Cross-check transcript + OCR**, then **author the content** (AI step).
6. **Scaffold + build a VuePress site** with the slides embedded inline.

## Install (user-level skill)

Copy this folder to your user skills directory:

```bash
cp -R video-to-learn-site ~/.codebuddy/skills/video-to-learn-site
```

Then it appears in `available_skills` and can be invoked via `use_skill`.

## Quick start

```bash
# in a working folder with talk.mp4
bash scripts/extract_audio.sh talk.mp4 audio_16k.wav
python3 scripts/extract_slides.py talk.mp4 5
python3 scripts/transcribe.py audio_16k.wav
python3 scripts/ocr_slides.py
# (author content from transcript_timed.txt + slides_ocr.md)
python3 scripts/scaffold_vuepress.py learn-site
cd learn-site && pnpm install && pnpm docs:build
```

See [SKILL.md](./SKILL.md) and [references/workflow.md](./references/workflow.md) for details and prerequisites.

## Prerequisites

`ffmpeg`, `tesseract` (+ `chi_sim`/`eng`), Python `Pillow`+`imagehash`+`mlx_whisper` (Apple Silicon) or `faster-whisper`, Node 20+ with `pnpm`.

## License

MIT — see [LICENSE](./LICENSE).
