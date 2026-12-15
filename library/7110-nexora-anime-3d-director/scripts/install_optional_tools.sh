#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
TARGET="${1:-help}"
PYTHON="${PYTHON:-python3}"
case "$TARGET" in
  whisper)
    "$PYTHON" -m pip install --upgrade -r requirements-whisper.txt
    echo 'Whisper installed. The selected model downloads on first transcription; choose tiny/base/small/medium/large/turbo.'
    ;;
  mocap)
    "$PYTHON" -m pip install --upgrade -r requirements-mocap.txt
    python scripts/download_pose_model.py
    echo 'MediaPipe Pose Landmarker and Full .task model are ready.'
    ;;
  all)
    "$PYTHON" -m pip install --upgrade -r requirements-whisper.txt -r requirements-mocap.txt
    echo 'Optional Python tools installed. Whisper weights and MediaPipe task model are separate model assets.'
    ;;
  help|--help|-h)
    echo 'Usage: bash scripts/install_optional_tools.sh whisper|mocap|all'
    ;;
  *) echo "Unknown optional tool group: $TARGET" >&2; exit 2 ;;
esac
