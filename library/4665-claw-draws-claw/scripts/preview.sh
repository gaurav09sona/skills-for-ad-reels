#!/bin/bash
# Opens the preview HTML in the default browser.
# The preview directory must contain both preview.html and sketch.js.
# Usage: preview.sh <gallery-run-dir>

RUN_DIR="${1:?Usage: preview.sh <gallery-run-dir>}"

if [ ! -f "$RUN_DIR/preview.html" ]; then
  echo "ERROR: $RUN_DIR/preview.html not found" >&2
  exit 1
fi

if [ ! -f "$RUN_DIR/sketch.js" ]; then
  echo "ERROR: $RUN_DIR/sketch.js not found" >&2
  exit 1
fi

# preview.html must be served over HTTP for ES module imports to work
echo "Starting local server for preview..."
cd "$RUN_DIR"
python3 -m http.server 8432 &
SERVER_PID=$!
sleep 1
open "http://localhost:8432/preview.html"
echo "Preview running at http://localhost:8432/preview.html (PID: $SERVER_PID)"
echo "Press Ctrl+C to stop the server."
wait $SERVER_PID
