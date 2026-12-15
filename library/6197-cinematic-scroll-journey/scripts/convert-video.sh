#!/usr/bin/env bash
# ==============================================================================
# 🎬 All-Intra Zero-Lag Video Converter & Thumbnail Extractor
# Part of the cinematic-scroll-journey AI Agent Skill
# ==============================================================================
# Usage: ./convert-video.sh <input-video> [output-dir]
# Example: ./convert-video.sh my_footage.mp4 ../public/video/

set -e

INPUT_FILE="$1"
OUTPUT_DIR="${2:-./public/video}"
OUTPUT_VIDEO="${OUTPUT_DIR}/scrub.mp4"
OUTPUT_THUMB="${OUTPUT_DIR}/poster.jpg"

echo "======================================================================"
echo "🎥 Cinematic Scroll Journey — Zero-Lag Video Encoder"
echo "======================================================================"

if [ -z "$INPUT_FILE" ] || [ ! -f "$INPUT_FILE" ]; then
  echo "❌ ERROR: Valid input video file required."
  echo "Usage: $0 <input_video_file.mp4> [output_directory]"
  exit 1
fi

# Verify FFmpeg installation
if ! command -v ffmpeg &> /dev/null; then
  echo "❌ ERROR: FFmpeg is not installed or not in PATH."
  echo "Please install via 'brew install ffmpeg' or 'apt-get install ffmpeg'."
  exit 1
fi

mkdir -p "$OUTPUT_DIR"

echo "⏳ [1/2] Encoding '$INPUT_FILE' to All-Intra MP4 (keyint=1) for zero-lag timeline scrubbing..."
ffmpeg -y -i "$INPUT_FILE" \
  -vcodec libx264 \
  -x264-params "keyint=1:scenecut=0:bframes=0" \
  -crf 18 \
  -preset slow \
  -pix_fmt yuv420p \
  -movflags +faststart \
  -an \
  "$OUTPUT_VIDEO"

echo "⏳ [2/2] Extracting high-resolution initial frame poster thumbnail..."
ffmpeg -y -i "$OUTPUT_VIDEO" -ss 00:00:00 -frames:v 1 -q:v 2 "$OUTPUT_THUMB"

ORIG_SIZE=$(du -h "$INPUT_FILE" | cut -f1)
NEW_SIZE=$(du -h "$OUTPUT_VIDEO" | cut -f1)

echo "======================================================================"
echo "✅ SUCCESS! All-Intra media transformation complete."
echo "----------------------------------------------------------------------"
echo "📂 Output Video   : $OUTPUT_VIDEO ($NEW_SIZE | All-Intra I-frames only)"
echo "🖼️  Poster Thumbnail: $OUTPUT_THUMB (Zero-second freeze frame)"
echo "----------------------------------------------------------------------"
echo "💡 Your assets are now primed for instantaneous HTML5 ScrollTrigger video scrubbing!"
echo "======================================================================"
