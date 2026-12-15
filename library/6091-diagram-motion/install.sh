#!/bin/sh
# Install diagram-motion: build the `motion` binary, then link the skill.
#
# The only build dependency is Go. The only runtime dependencies are a
# Chromium-family browser and ffmpeg, and both are needed by `motion video`
# alone — `motion spot` and `motion canvas` are pure transforms.
set -e

REPO_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SKILL_NAME="diagram-motion"
BIN_DIR="${MOTION_BIN_DIR:-$HOME/.local/bin}"

# ---------------------------------------------------------------- build
if ! command -v go >/dev/null 2>&1; then
  echo "ERROR: Go is required to build motion."
  echo "  Install it from https://go.dev/dl/ (1.26 or newer), then re-run this script."
  exit 1
fi

echo "Building motion ..."
(cd "$REPO_DIR" && go build -o "$REPO_DIR/motion" ./cmd/motion)
echo "✓ built $REPO_DIR/motion"

mkdir -p "$BIN_DIR"
ln -sf "$REPO_DIR/motion" "$BIN_DIR/motion"
echo "✓ linked $BIN_DIR/motion -> $REPO_DIR/motion"

case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) echo "  NOTE: $BIN_DIR is not on your PATH; add it to use \`motion\` directly." ;;
esac

# ---------------------------------------------------------------- link skill
for BASE in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
  mkdir -p "$BASE"
  LINK="$BASE/$SKILL_NAME"
  rm -rf "$LINK"
  ln -s "$REPO_DIR" "$LINK"
  echo "✓ linked $LINK -> $REPO_DIR"
done

# ---------------------------------------------------------------- report deps
echo
echo "Runtime dependencies (both needed only by \`motion video\`):"
BROWSER=""
for B in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
         "/Applications/Chromium.app/Contents/MacOS/Chromium" \
         "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"; do
  [ -x "$B" ] && BROWSER="$B" && break
done
[ -z "$BROWSER" ] && BROWSER=$(command -v google-chrome chromium chromium-browser 2>/dev/null | head -1)
if [ -n "$BROWSER" ]; then
  echo "  ✓ browser  $BROWSER"
else
  echo "  ✗ browser  not found — needed for \`motion video\` frame capture."
  echo "             Install Chrome or Chromium, or set \$HDD_CHROMIUM."
fi
if command -v ffmpeg >/dev/null 2>&1; then
  echo "  ✓ ffmpeg   $(command -v ffmpeg)"
else
  echo "  ✗ ffmpeg   not found — needed to encode \`motion video\` output."
  echo "             brew install ffmpeg   /   apt install ffmpeg"
fi

echo
echo "Try:  motion --help"
