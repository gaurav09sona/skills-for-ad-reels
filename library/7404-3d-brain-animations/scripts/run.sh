#!/usr/bin/env bash
# Locate the installed Blender (any version) and dispatch.
#   run.sh setup [atlas]           ensure deps/add-on/atlas (idempotent, fast when ready)
#   run.sh find  <atlas> <keyword> list mesh-backed region acronyms matching keyword
#   run.sh render <spec.json>      render a still (.png) or animation (.mp4) from a spec
set -uo pipefail
CMD="${1:-setup}"; shift || true
APP="${BLENDERBRAIN_APP:-/Applications/Blender.app}"
BLENDER="$APP/Contents/MacOS/Blender"
if [ ! -x "$BLENDER" ]; then echo "ERROR: Blender not found at $APP (set BLENDERBRAIN_APP to override)"; exit 1; fi
RESDIR=$(ls -d "$APP"/Contents/Resources/*/ 2>/dev/null | grep -E '/[0-9]+\.[0-9]+/?$' | sort -V | tail -1)
VER=$(basename "$RESDIR")
BPY=$(ls "$RESDIR"python/bin/python3* 2>/dev/null | head -1)
MODULES="$HOME/Library/Application Support/Blender/$VER/scripts/modules"
mkdir -p "$MODULES"
HERE="$(cd "$(dirname "$0")" && pwd)"

case "$CMD" in
  setup)
    PYTHONPATH="$MODULES" BB_BLENDER="$BLENDER" BB_MODULES="$MODULES" BB_VER="$VER" "$BPY" "$HERE/setup.py" "$@" ;;
  find)
    PYTHONPATH="$MODULES" BB_BLENDER="$BLENDER" BB_MODULES="$MODULES" BB_VER="$VER" "$BPY" "$HERE/setup.py" --find "$@" ;;
  render)
    [ -f "${1:-}" ] || { echo "ERROR: spec json not found: ${1:-<none>}"; exit 1; }
    # filter Blender's startup/render chatter; surface only the result + errors
    "$BLENDER" --background --python "$HERE/render.py" -- "$1" 2>&1 \
      | grep -E "RESULT |^skip |ERROR|Traceback|Error:" || true ;;
  *)
    echo "usage: run.sh [setup [atlas] | find <atlas> <keyword> | render <spec.json>]"; exit 1 ;;
esac
