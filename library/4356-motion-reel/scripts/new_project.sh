#!/bin/bash
# Set up a reel project: folders, the source video, the Remotion template (installed), the review player.
# usage: bash new_project.sh VIDEO.mp4 PROJECT_DIR
set -euo pipefail
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
VIDEO="$1"; P="$2"
mkdir -p "$P"/{source,cut,refs,storyboard,render}
[ -e "$P/source/$(basename "$VIDEO")" ] || cp "$VIDEO" "$P/source/"
if [ ! -d "$P/remotion" ]; then
  cp -R "$SKILL/template" "$P/remotion"
  (cd "$P/remotion" && npm install --no-audit --no-fund --loglevel=error)
fi
cp "$SKILL/player/review.html" "$P/review.html"
[ -f "$P/storyboard/index.json" ] || echo '[]' > "$P/storyboard/index.json"
[ -f "$P/render/index.json" ] || echo '[]' > "$P/render/index.json"
echo "Project ready: $P"
