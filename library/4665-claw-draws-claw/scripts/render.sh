#!/bin/bash
# Renders the final claw-draws-claw mp4 video.
# Copies sketch.js into the Remotion template, injects vision sentences, renders.
# Usage: render.sh <timestamp> <data-dir>
#
# <data-dir> is where gallery/ and novelty-log.json live (e.g. $HOME/.claw-draws-claw)
# The skill directory (scripts, assets) is derived from this script's own location.

TIMESTAMP="${1:?Usage: render.sh <timestamp> <data-dir>}"
DATA_DIR="${2:?Usage: render.sh <timestamp> <data-dir>}"

# Skill root is the parent of this script's directory
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"

TEMPLATE_DIR="$SKILL_DIR/assets/remotion-template"
GALLERY_DIR="$DATA_DIR/gallery/$TIMESTAMP"
SKETCH="$GALLERY_DIR/sketch.js"
VISION="$GALLERY_DIR/vision.json"
OUTPUT="$GALLERY_DIR/claw-draws-claw.mp4"

# Validate inputs
if [ ! -f "$SKETCH" ]; then
  echo "ERROR: sketch.js not found at $SKETCH" >&2
  exit 1
fi

if [ ! -f "$VISION" ]; then
  echo "ERROR: vision.json not found at $VISION" >&2
  exit 1
fi

# Ensure Remotion deps are installed
bash "$SKILL_DIR/scripts/ensure-remotion.sh" "$TEMPLATE_DIR"

# Copy sketch into Remotion public dir
cp "$SKETCH" "$TEMPLATE_DIR/public/sketch.js"
echo "Copied sketch.js to Remotion template."

# Build props JSON from vision.json
PROPS=$(node -e "
  const fs = require('fs');
  const v = JSON.parse(fs.readFileSync('$VISION', 'utf8'));
  const date = (v.timestamp || '$TIMESTAMP').slice(0, 10);
  console.log(JSON.stringify({
    visionSentence1: v.visionSentences[0],
    visionSentence2: v.visionSentences[1],
    artistName: v.artistName || 'AI artist',
    date: date
  }));
")

if [ $? -ne 0 ]; then
  echo "ERROR: Failed to parse vision.json" >&2
  exit 1
fi

echo "Rendering video..."
echo "  Props: $PROPS"
echo "  Output: $OUTPUT"

cd "$TEMPLATE_DIR"
npx remotion render src/index.ts ClawDrawsClaw "$OUTPUT" --props="$PROPS" --gl=angle --concurrency=1

if [ $? -ne 0 ]; then
  echo "ERROR: Remotion render failed" >&2
  exit 1
fi

echo ""
echo "Done! Video saved to: $OUTPUT"
