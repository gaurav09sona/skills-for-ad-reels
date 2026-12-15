# Workflow Reference

End-to-end pipeline for turning a video into a VuePress learning site.

## Pipeline at a glance

```
video.mp4
  ├─ extract_audio.sh      → audio_16k.wav
  ├─ extract_slides.py     → frames/ (sampled) → slides/ + slides_manifest.txt
  ├─ transcribe.py         → transcript.txt + transcript_timed.txt
  ├─ ocr_slides.py         → slides_ocr.md
  └─ (assistant authors content from transcript + OCR)
       └─ scaffold_vuepress.py → learn-site/ → pnpm install && pnpm docs:build
```

## Prerequisites

### macOS (Homebrew)

```bash
brew install ffmpeg
brew install tesseract
brew install tesseract-lang   # provides chi_sim, chi_tra, eng, etc.
pip install Pillow imagehash
pip install mlx-whisper       # Apple Silicon only; fast
npm install -g pnpm           # Node 20+
```

### Linux

```bash
sudo apt install ffmpeg tesseract-ocr tesseract-ocr-chi-sim tesseract-ocr-eng
pip install Pillow imagehash
# Transcription:
pip install faster-whisper    # CPU/GPU, cross-platform
# Then edit scripts/transcribe.py to use faster-whisper instead of mlx_whisper.
npm install -g pnpm           # Node 20+
```

### Non-Apple transcription (faster-whisper)

Replace the `mlx_whisper.transcribe(...)` call in `scripts/transcribe.py` with:

```python
from faster_whisper import WhisperModel
model = WhisperModel("large-v3", device="auto")
segments, info = model.transcribe(AUDIO, word_timestamps=False)
# iterate `segments` (generator of objects with .start/.end/.text)
```

## Step notes

1. **Audio** — 16k mono wav is what Whisper expects. `extract_audio.sh` is a thin ffmpeg wrapper.
2. **Slides** — sample step (default 5s) trades coverage vs. frame count. Lower it for fast-cut videos. `THRESH` (perceptual-hash hamming distance) controls dedup strictness; raise to keep more similar frames.
3. **Transcript** — timestamped segments (`transcript_timed.txt`) are the backbone for sectioning the site.
4. **OCR** — tesseract `chi_sim+eng` with `--psm 3`. Text similarity > 0.85 drops duplicate slides. If OCR is garbage (e.g. heavy design slides), skip it and use images as figures only.
5. **Authoring** — read both `transcript_timed.txt` and `slides_ocr.md`; cross-check numbers/terms. This step is AI reasoning, not scripted.
6. **VuePress** — `scaffold_vuepress.py` writes a working skeleton. Fill in `config.js` navbar/sidebar and author the Markdown pages. `pnpm docs:build` may ask for `sass-embedded` (already in devDependencies).

## Output artifacts

| File | Produced by | Purpose |
|---|---|---|
| `audio_16k.wav` | extract_audio.sh | Whisper input |
| `slides_manifest.txt` | extract_slides.py | idx / seconds / path map |
| `slides/*.jpg` | extract_slides.py | distinct slide images |
| `transcript.txt` | transcribe.py | full speech text |
| `transcript_timed.txt` | transcribe.py | timestamped segments |
| `slides_ocr.md` | ocr_slides.py | OCR text per slide |
| `learn-site/` | scaffold_vuepress.py | VuePress project to fill + build |
