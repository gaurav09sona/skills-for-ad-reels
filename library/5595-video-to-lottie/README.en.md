# video-to-lottie

[中文说明](README.zh-CN.md) | [English README](README.en.md)

Codex skill for converting short action videos into delivery-ready embedded Lottie JSON files.

It is designed for short action MP4 clips, especially green-screen, blue-screen, or AI-matted videos. The output is a clean delivery folder containing a 512x512 embedded Lottie JSON, `preview.html`, and the transparent PNG first frame.

## What It Does

- Extracts frames from MP4 with ffmpeg.
- Removes the background using one of several matting modes.
- Normalizes early-frame exposure jumps from Seedance videos.
- Scales the subject close to the 512x512 canvas edge so the character does not look too small in production.
- Encodes each transparent frame as WebP alpha.
- Embeds all image frames directly into a Lottie JSON file.
- Generates a local preview page, first-frame PNG, and process reports beside the source video.
- Supports a two-stage workflow: extract and matte frames into `matted` PNG, then package approved transparent PNG frames into WebP, Lottie, previews, and reports.

## Default Output

```text
Canvas: 512x512
Timeline: 24 fps
Image format: WebP alpha
WebP quality: 80
Assets: embedded as data:image/webp;base64
Subject margin: about 18 px from canvas edge
Typical size target: 5-7 MB per normal action
```

## Repository Layout

```text
SKILL.md
README.md
README.zh-CN.md
README.en.md
scripts/
  video_to_lottie.py
references/
  manifest.md
  seedance-prompts.md
agents/
```

The Hugging Face FastAPI backend for BiRefNet batch matting is kept in the same GitHub repository on a separate branch:

```text
hf-birefnet-fastapi-space
```

## Requirements

```text
Python 3.10+
Pillow
NumPy
ffmpeg
```

Install Python packages:

```powershell
pip install Pillow numpy
```

## Basic Usage

Create a project folder like this:

```text
inputs/
  default.mp4
  hungry.mp4
manifest.json
outputs/
```

Run:

```powershell
python scripts\video_to_lottie.py `
  --manifest manifest.json `
  --output outputs `
  --ffmpeg ffmpeg `
  --keep-work
```

`--keep-work` is optional, but useful while checking frame edges and matting quality.

For batch matting review, set an action to `mode: "matte-only"`. After deleting bad PNG frames, run `mode: "package-from-matted"` to package the current `matted` folder without re-matting.

## Local Run With Cloud Matting

Use the fixed wrapper when running locally against the GPU matting server. It reuses the configured SSH key, opens the local tunnel, loads the server token, finds the bundled Python/ffmpeg runtime, and passes the FastAPI endpoint to the converter:

```powershell
.\scripts\run-local-cloud.ps1 `
  -Manifest D:\path\to\job\manifest.json
```

Optional overrides:

```powershell
.\scripts\run-local-cloud.ps1 `
  -Manifest D:\path\to\job\manifest.json `
  -Output D:\path\to\job\outputs `
  -MattingBatchSize 8 `
  -MattingTimeoutSec 900
```

The wrapper maps `http://127.0.0.1:7860/matte/batch` to the remote server through SSH. The manifest only needs `external-matting-batch`; endpoint and token can stay out of per-job files:

```json
{
  "schemaVersion": 2,
  "outputDir": "outputs",
  "matting": {
    "mode": "external-matting-batch"
  },
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" }
  ]
}
```

## Manifest Example

```json
{
  "canvas": [512, 512],
  "timelineFps": 24,
  "webpQuality": 80,
  "backgroundMode": "green-screen",
  "normalizeExposure": true,
  "fitSubjectToCanvas": true,
  "subjectMarginPx": 18,
  "defaultMaxSizeMB": 7,
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" },
    { "name": "hungry", "input": "inputs/hungry.mp4" }
  ]
}
```

See [references/manifest.md](references/manifest.md) for the full manifest reference.

## Matting Modes

```text
green-screen
blue-screen
direct-matting
external-matting-batch
```

`green-screen` and `blue-screen` are fast local chroma-key modes.

`direct-matting` is a local edge-connected color matte for non-standard greenish backgrounds. It is fast, but not model-quality.

`external-matting-batch` calls a batch matting API such as the companion BiRefNet FastAPI or Gradio service. It uploads a zip of frames and expects a zip of same-name RGBA PNG files.

Example external matting config:

```json
{
  "backgroundMode": "external-matting-batch",
  "mattingEndpoint": "https://your-space.hf.space",
  "mattingEndpointType": "gradio",
  "mattingApiName": "matte_zip",
  "mattingBatchSize": 8,
  "mattingTimeoutSec": 600,
  "normalizeExposure": true,
  "fitSubjectToCanvas": true,
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" }
  ]
}
```

If the server uses an API token, set `mattingTokenEnv` to the name of an environment variable that contains the token. FastAPI mode sends it as `Authorization: Bearer <token>`; Gradio mode passes it as the second `matte_zip` argument. Local Gradio calls require `gradio_client`.

## Outputs

For each action, the script writes:

```text
outputs/
  preview.html
  default.json
  default_first_frame.png
```

Intermediate files and reports are kept beside the source video:

```text
<source-video-dir>/_spl_work/
  size-report.json
  run-report.json
  <outputName>/
    frames/
    matted/
    webp/
```

## Review Checklist

- Lottie `w` and `h` are `512`.
- Lottie `fr` is `24`.
- Assets are embedded WebP data URLs.
- Background is transparent.
- Subject is large enough and close to canvas edges.
- First few frames do not flicker due to exposure shift.
- JSON size is within the action budget.
