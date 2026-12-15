#!/usr/bin/env bash
# Video to Summary API Configuration
# Add this to your shell profile (~/.zshrc or ~/.bash_profile)

# MacPorts paths
export PATH="/opt/local/bin:/opt/local/sbin:$PATH"

# Python user binaries (for yt-dlp)
export PATH="$HOME/Library/Python/3.12/bin:$PATH"

# Check if tools are available
echo "Checking dependencies..."
for tool in python3 ffmpeg ffprobe yt-dlp; do
  if command -v "$tool" >/dev/null 2>&1; then
    echo "  ✓ $tool: $(command -v $tool)"
  else
    echo "  ✗ $tool: not found"
  fi
done

# Check Python packages
echo ""
echo "Checking Python packages..."
python3 -c "
try:
    import openai, requests, yt_dlp
    print('  ✓ openai')
    print('  ✓ requests')
    print('  ✓ yt_dlp')
except ImportError as e:
    print(f'  ✗ Missing: {e}')
" 2>&1 | sed 's/^/  /'

echo ""
echo "To install ffmpeg with MacPorts, run:"
echo "  sudo port install ffmpeg"
echo ""
echo "API Configuration:"
echo "  Create ~/.config/video-to-summary-api/config.sh with:"
echo '  export OPENAI_API_KEY="your-key-here"'
echo '  export OPENAI_BASE_URL="https://api.groq.com/openai/v1"'
echo '  export WHISPER_MODEL="whisper-large-v3"'