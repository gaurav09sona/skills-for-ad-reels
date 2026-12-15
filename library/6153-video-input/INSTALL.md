# Install Video Input Skill

## Quick Install

```bash
# 1. Copy skill to Claude Code skills directory
mkdir -p ~/.claude/skills
cp -r video-input-skill ~/.claude/skills/video-input

# 2. Make the script executable
chmod +x ~/.claude/skills/video-input/scripts/analyze-video.sh

# 3. Install ffmpeg (required)
brew install ffmpeg

# 4. (Optional) Install whisper for audio transcription
brew install whisper-cpp
mkdir -p ~/.cache/whisper
curl -L 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin' \
  -o ~/.cache/whisper/ggml-base.bin

# 5. Restart Claude Code — skill auto-loads
```

## Usage

In Claude Code, say things like:
- "Analyze this video: ~/Downloads/reel.mp4"
- "What's in this video? ./demo.mov"
- "Watch this and tell me what tools they're using: /path/to/file.mp4"

## Cost

Zero. Everything runs locally using ffmpeg and whisper.cpp.
