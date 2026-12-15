---
name: video-style-transfer
description: Analyze a reference video for style and apply it to generated or source content. Extracts text overlays, transitions, pacing, and applies them to new videos.
homepage: https://github.com/openclaw/skills
metadata:
  {
    "openclaw": {
      "emoji": "🎨",
      "requires": { "bins": ["ffmpeg", "python3", "node"], "skills": ["sora-video-gen", "video-ai-edit"] }
    }
  }
---

# Video Style Transfer

Analyze a reference video for its editing style and apply it to content videos.

## Requirements

- **sora-video-gen** - For AI video generation
- **video-ai-edit** - For post-processing
- **ffmpeg** - Video processing
- **moviepy** - Python video compositing
- **canvas** - Node.js for text overlay generation

## Usage

```bash
# Style transfer from reference to content
node style-transfer.cjs --content <content.mp4> --style <reference.mp4> --text "overlay text" --output out.mp4

# Options
--content, -c     Content video to apply style to (required)
--style, -s       Reference video to extract style from (required)
--text, -t        Text overlay to add (optional)
--output, -o     Output file (default: style_transfer_output.mp4)
--seconds, -d     Duration for AI generation (default: 8)
```

## Process

1. **Analyze Reference** - Extract key frames, detect text overlay style, transitions
2. **Generate/Prepare Content** - Use Sora for AI generation or process input video
3. **Extract Style** - Identify:
   - Text position (center banner, bottom caption, etc.)
   - Text styling (font, color, background)
   - Aspect ratio
   - Editing patterns
4. **Apply Style** - Overlay text, match style from reference
5. **Output** - Final composited video

## Style Elements Detected

- **Text Position**: center, top, bottom
- **Text Style**: banner (center black bar), caption (bottom), none
- **Aspect Ratio**: 9:16 (vertical), 16:9 (horizontal)
- **Transitions**: fade, cut, etc. (future enhancement)

## Example

```bash
# Apply style from viral_video.mp4 to new_content.mp4
node style-transfer.cjs \
  --content new_content.mp4 \
  --style viral_video.mp4 \
  --text "me rn 😂" \
  --output final.mp4
```

## Notes

- Sora generation takes 1-2 minutes
- Falls back to using content video directly if Sora fails
- Text overlay uses detected style from reference
- Emojis are downloaded from Twemoji CDN
