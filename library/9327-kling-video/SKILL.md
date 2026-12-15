---
name: kling-video
description: >
  Kling AI video generation tool. Trigger when user requests video generation,
  AI video, video creation, "generate a video of XX", "make a video for me",
  text-to-video, image-to-video, 生成视频, 文生视频, 图生视频, etc.
---

# Kling AI Video Generation

## Overview
Use Kling AI to generate high-quality videos:
- Text-to-Video
- Image-to-Video

## Usage

### Text-to-Video

```powershell
powershell -ExecutionPolicy Bypass -File "skills/kling-video/scripts/generate.ps1" -Mode text -Input1 "video description" -Duration 5 -AspectRatio "16:9"
```

**Parameters:**
| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| Input1 | Video description prompt | - | Any text |
| Duration | Video length | 5 | 5, 10 (seconds) |
| AspectRatio | Aspect ratio | 16:9 | 16:9, 9:16, 1:1 |

**Examples:**
```powershell
# Generate 5s landscape video
powershell -File "skills/kling-video/scripts/generate.ps1" -Mode text -Input1 "A cute orange cat dancing ballet on grass, sunny day" -Duration 5 -AspectRatio "16:9"

# Generate 10s portrait video
powershell -File "skills/kling-video/scripts/generate.ps1" -Mode text -Input1 "Cyberpunk city night scene with neon lights" -Duration 10 -AspectRatio "9:16"
```

### Query Task Status

```powershell
powershell -ExecutionPolicy Bypass -File "skills/kling-video/scripts/generate.ps1" -Mode query -Input1 "task_id"
```

## Workflow

1. Receive user request -> Extract video description, duration, ratio
2. Submit generation task -> Call Kling API
3. Return task ID -> Inform user of estimated wait time (2-5 min)
4. Poll for result -> Query task status
5. Return video -> Provide download link when done

## Example Interaction

**User says:** "Generate a video of a cat walking on the beach"

**Execute:**
```powershell
powershell -ExecutionPolicy Bypass -File "skills/kling-video/scripts/generate.ps1" -Mode text -Input1 "A cute orange cat walking on beach sand, ocean waves, sunset, warm and healing atmosphere" -Duration 5 -AspectRatio "16:9"
```

**Expected Output:**
```
Mode: text
Input: A cute orange cat walking on beach sand...
Duration: 5
AspectRatio: 16:9
[Kling Video] Configured
Access Key: ANtMF4***
```

## Notes

- Generation time: 2-5 minutes
- Better prompts produce better results
- Requires network access to Kling API

## API Credentials

Configured:
- Access Key: ANtMF4***HDAa
- Secret Key: PTCrRY***CNCk
- API: https://api.klingai.com
