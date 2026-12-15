#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Load config if exists
config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/video-to-summary-api"
config_file="$config_dir/config.sh"
if [[ -f "$config_file" ]]; then
  # shellcheck source=/dev/null
  . "$config_file"
fi

# Check dependencies
check_dependencies() {
  local missing=0
  for tool in python3 ffmpeg ffprobe yt-dlp; do
    if ! command -v "$tool" >/dev/null 2>&1; then
      echo "missing: $tool" >&2
      missing=1
    else
      echo "ok: $tool ($(command -v "$tool"))"
    fi
  done

  # Check Python packages
  if ! python3 -c 'import openai, requests' >/dev/null 2>&1; then
    echo "missing: Python packages (openai, requests)" >&2
    echo "install with: pip install openai requests" >&2
    missing=1
  else
    echo "ok: openai + requests"
  fi

  # Check API key
  if [[ -z "${OPENAI_API_KEY:-}" ]]; then
    echo "warning: OPENAI_API_KEY not set. Set it in $config_file or as environment variable." >&2
  else
    echo "ok: OPENAI_API_KEY configured"
  fi

  return "$missing"
}

if [[ "${1:-}" == "--check" ]]; then
  check_dependencies
  exit $?
fi

exec python3 "$script_dir/video_to_transcript.py" "$@"