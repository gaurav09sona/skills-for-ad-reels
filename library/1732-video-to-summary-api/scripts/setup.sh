#!/usr/bin/env bash
set -euo pipefail

# Create config directory
config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/video-to-summary-api"
mkdir -p "$config_dir"

check_dependencies() {
  local missing=0
  
  # Check Python
  if ! command -v python3 >/dev/null 2>&1 && ! command -v python >/dev/null 2>&1; then
    echo "missing: Python 3" >&2
    missing=1
  else
    if command -v python3 >/dev/null 2>&1; then
      echo "ok: Python 3 ($(command -v python3))"
    else
      echo "ok: Python 3 ($(command -v python))"
    fi
  fi

  # Check for ffmpeg in Shutter Encoder or PATH
  local ffmpeg_found=0
  local ffprobe_found=0
  
  # Check Shutter Encoder
  case "$(uname -s)" in
    Darwin)
      if [ -f "/Applications/Shutter Encoder.app/Contents/app/Library/ffmpeg" ]; then
        echo "ok: ffmpeg (Shutter Encoder)"
        ffmpeg_found=1
      fi
      if [ -f "/Applications/Shutter Encoder.app/Contents/app/Library/ffprobe" ]; then
        echo "ok: ffprobe (Shutter Encoder)"
        ffprobe_found=1
      fi
      ;;
    Linux)
      for dir in /opt/ShutterEncoder /usr/local/ShutterEncoder /usr/ShutterEncoder "$HOME/.local/ShutterEncoder"; do
        if [ -f "$dir/ffmpeg" ]; then
          echo "ok: ffmpeg (Shutter Encoder at $dir)"
          ffmpeg_found=1
        fi
        if [ -f "$dir/ffprobe" ]; then
          echo "ok: ffprobe (Shutter Encoder at $dir)"
          ffprobe_found=1
        fi
      done
      ;;
    MINGW*|MSYS*|CYGWIN*|Windows_NT)
      # Windows
      for dir in \
        "$PROGRAMFILES/Shutter Encoder" \
        "$PROGRAMFILES(x86)/Shutter Encoder" \
        "$APPDATA/Shutter Encoder" \
        "$LOCALAPPDATA/Shutter Encoder"; do
        if [ -f "$dir/ffmpeg.exe" ] || [ -f "$dir/ffmpeg/ffmpeg.exe" ]; then
          echo "ok: ffmpeg (Shutter Encoder)"
          ffmpeg_found=1
        fi
        if [ -f "$dir/ffprobe.exe" ] || [ -f "$dir/ffmpeg/ffprobe.exe" ]; then
          echo "ok: ffprobe (Shutter Encoder)"
          ffprobe_found=1
        fi
      done
      ;;
  esac
  
  # Check PATH
  if [ "$ffmpeg_found" -eq 0 ]; then
    if command -v ffmpeg >/dev/null 2>&1; then
      echo "ok: ffmpeg ($(command -v ffmpeg))"
      ffmpeg_found=1
    else
      echo "missing: ffmpeg (install Shutter Encoder: https://www.shutterencoder.com/)" >&2
      missing=1
    fi
  fi
  
  if [ "$ffprobe_found" -eq 0 ]; then
    if command -v ffprobe >/dev/null 2>&1; then
      echo "ok: ffprobe ($(command -v ffprobe))"
      ffprobe_found=1
    else
      echo "missing: ffprobe (install Shutter Encoder: https://www.shutterencoder.com/)" >&2
      missing=1
    fi
  fi

  # Check Python packages
  if python3 -c 'import openai, requests' >/dev/null 2>&1; then
    echo "ok: openai + requests"
  else
    echo "missing: Python packages (openai, requests)" >&2
    echo "  install with: pip install openai requests" >&2
    missing=1
  fi
  
  # Check yt-dlp (either in PATH or as Python module)
  if command -v yt-dlp >/dev/null 2>&1; then
    echo "ok: yt-dlp ($(command -v yt-dlp))"
  elif python3 -m yt_dlp --version >/dev/null 2>&1; then
    echo "ok: yt-dlp (Python module)"
  else
    echo "missing: yt-dlp" >&2
    echo "  install with: pip install yt-dlp" >&2
    missing=1
  fi

  # Check API key
  if [[ -z "${OPENAI_API_KEY:-}" ]]; then
    echo "warning: OPENAI_API_KEY not set. Set it in $config_dir/config.sh or as environment variable." >&2
  else
    echo "ok: OPENAI_API_KEY configured"
  fi

  return "$missing"
}

# Check only mode
if [[ "${1:-}" == "--check" ]]; then
  check_dependencies
  exit $?
fi

echo "Installing Python packages..."
python3 -m pip install --upgrade pip
python3 -m pip install --upgrade openai requests yt-dlp

# Create example config if not exists
config_file="$config_dir/config.sh"
if [[ ! -f "$config_file" ]]; then
  cat > "$config_file" <<'EOF'
#!/usr/bin/env bash
# OpenAI API key (required)
export OPENAI_API_KEY="sk-..."

# Optional: Use compatible API endpoint
# export OPENAI_BASE_URL="https://api.groq.com/openai/v1"

# Optional: Default model
export WHISPER_MODEL="whisper-1"

# Optional: Request timeout in seconds
export REQUEST_TIMEOUT=600
EOF
  echo "Created config file: $config_file"
  echo "Please edit it and set your OPENAI_API_KEY"
fi

echo "Setup complete!"
echo ""
echo "If you don't have ffmpeg/ffprobe in PATH, install Shutter Encoder:"
echo "  macOS:   https://www.shutterencoder.com/"
echo "  Windows: https://www.shutterencoder.com/"
echo "  Linux:   https://www.shutterencoder.com/"
echo ""
check_dependencies