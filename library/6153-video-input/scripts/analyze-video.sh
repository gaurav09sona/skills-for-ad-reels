#!/bin/bash
# Video Analysis Script — Local, free, no paid APIs
# Usage: analyze-video.sh <video-path> [fps-override] [whisper-model]
#
# Automatically chooses extraction rate based on video duration:
#   <60s   → 0.5 fps (1 frame every 2s — ideal for reels/shorts)
#   60-300s → 0.25 fps (1 frame every 4s)
#   >300s  → scene detection (only extracts when the visual content changes)
#
# Override with second argument if needed.

set -euo pipefail

VIDEO_PATH="${1:-}"
FPS_OVERRIDE="${2:-}"
WHISPER_MODEL="${3:-base}"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'
print_step() { echo -e "${BLUE}[step]${NC} $1"; }
print_ok()   { echo -e "${GREEN}  +${NC} $1"; }
print_warn() { echo -e "${YELLOW}  !${NC} $1"; }
print_err()  { echo -e "${RED}  x${NC} $1"; }

if [[ -z "$VIDEO_PATH" ]]; then
    print_err "Usage: $0 <video-path> [fps-override] [whisper-model]"
    exit 1
fi

if [[ ! -f "$VIDEO_PATH" ]]; then
    print_err "File not found: $VIDEO_PATH"
    exit 1
fi

command -v ffmpeg  &>/dev/null || { print_err "ffmpeg required — brew install ffmpeg"; exit 1; }
command -v ffprobe &>/dev/null || { print_err "ffprobe required (comes with ffmpeg)"; exit 1; }

# --- Whisper detection ---
WHISPER_CMD=""
for cmd in whisper-cli whisper whisper.cpp; do
    if command -v "$cmd" &>/dev/null; then WHISPER_CMD="$cmd"; break; fi
done

# --- Working directory ---
WORK_DIR="${CLAUDE_PROJECT_DIR:-.}/.video-input"
mkdir -p "${WORK_DIR}/frames"

VIDEO_NAME=$(basename "$VIDEO_PATH")

# --- Metadata ---
print_step "Reading video metadata..."
DURATION=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$VIDEO_PATH")
DURATION_INT=${DURATION%.*}
RESOLUTION=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$VIDEO_PATH")
DURATION_FMT=$(printf '%02d:%02d' $((DURATION_INT/60)) $((DURATION_INT%60)))
print_ok "Duration: ${DURATION_FMT} | Resolution: ${RESOLUTION}"

# --- Choose extraction strategy ---
if [[ -n "$FPS_OVERRIDE" ]]; then
    FPS="$FPS_OVERRIDE"
    STRATEGY="fixed-fps"
    print_ok "Using override fps: ${FPS}"
elif (( DURATION_INT <= 60 )); then
    FPS="0.5"
    STRATEGY="short-video"
    print_ok "Short video detected — extracting at 0.5 fps (1 frame every 2s)"
elif (( DURATION_INT <= 300 )); then
    FPS="0.25"
    STRATEGY="medium-video"
    print_ok "Medium video detected — extracting at 0.25 fps (1 frame every 4s)"
else
    FPS=""
    STRATEGY="scene-detect"
    print_ok "Long video detected — using scene detection"
fi

# --- Frame extraction ---
print_step "Extracting frames..."
if [[ "$STRATEGY" == "scene-detect" ]]; then
    ffmpeg -i "$VIDEO_PATH" \
        -vf "select='gt(scene,0.3)',fps=1" \
        -vsync vfr -q:v 2 \
        "${WORK_DIR}/frames/frame_%04d.jpg" \
        -hide_banner -loglevel error
else
    ffmpeg -i "$VIDEO_PATH" \
        -vf "fps=${FPS}" -q:v 2 \
        "${WORK_DIR}/frames/frame_%04d.jpg" \
        -hide_banner -loglevel error
fi

FRAME_COUNT=$(find "${WORK_DIR}/frames" -name "frame_*.jpg" | wc -l | tr -d ' ')
print_ok "Extracted ${FRAME_COUNT} frames"

# --- Audio extraction ---
HAS_AUDIO=$(ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 "$VIDEO_PATH" 2>/dev/null | head -1)
TRANSCRIPTION_DONE=false

if [[ -n "$HAS_AUDIO" ]]; then
    print_step "Extracting audio..."
    ffmpeg -i "$VIDEO_PATH" -ar 16000 -ac 1 -c:a pcm_s16le "${WORK_DIR}/audio.wav" -hide_banner -loglevel error -y
    print_ok "Audio extracted"

    # --- Transcription ---
    if [[ -n "$WHISPER_CMD" ]]; then
        WHISPER_MODEL_DIR="${WHISPER_MODEL_DIR:-$HOME/.cache/whisper}"
        MODEL_FILE="${WHISPER_MODEL_DIR}/ggml-${WHISPER_MODEL}.bin"
        if [[ -f "$MODEL_FILE" ]]; then
            print_step "Transcribing with ${WHISPER_CMD}..."
            $WHISPER_CMD -m "$MODEL_FILE" -f "${WORK_DIR}/audio.wav" -osrt -of "${WORK_DIR}/transcription" 2>/dev/null
            TRANSCRIPTION_DONE=true
            print_ok "Transcription saved to transcription.srt"
        else
            print_warn "Whisper model not found at ${MODEL_FILE}"
            print_warn "Download: curl -L 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-${WHISPER_MODEL}.bin' -o '${MODEL_FILE}'"
        fi
    else
        print_warn "Whisper not installed — skipping transcription (brew install whisper-cpp)"
    fi
else
    print_warn "No audio stream detected"
fi

# --- Metadata JSON ---
cat > "${WORK_DIR}/metadata.json" << EOF
{
  "file": "$VIDEO_NAME",
  "duration": "$DURATION_FMT",
  "duration_seconds": $DURATION_INT,
  "resolution": "$RESOLUTION",
  "strategy": "$STRATEGY",
  "fps": "${FPS:-scene-detect}",
  "frame_count": $FRAME_COUNT,
  "has_audio": $([ -n "$HAS_AUDIO" ] && echo true || echo false),
  "has_transcription": $TRANSCRIPTION_DONE,
  "analyzed": "$(date -Iseconds)"
}
EOF

# --- Analysis stub ---
cat > "${WORK_DIR}/analysis.md" << EOF
# Video Analysis: ${VIDEO_NAME%.*}

**Analyzed**: $(date '+%B %d, %Y %H:%M')
**Duration**: ${DURATION_FMT} | **Resolution**: ${RESOLUTION}
**Frames extracted**: ${FRAME_COUNT} (${STRATEGY})
$([ "$TRANSCRIPTION_DONE" = true ] && echo "**Transcription**: available")

## Extracted Content

_Use Claude's vision to analyze each frame and fill in this section._

## Key Takeaways

_Summarize tools, commands, URLs, and workflows found._

## Next Steps

_What the user can do with this information._
EOF

# --- Summary ---
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
print_ok "Done — ${FRAME_COUNT} frames ready for visual analysis"
echo "   ${WORK_DIR}/"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
