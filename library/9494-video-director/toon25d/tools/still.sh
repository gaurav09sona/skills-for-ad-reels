#!/usr/bin/env bash
export TOON25D_ENGINE="${TOON25D_ENGINE:-$(cd "$(dirname "$0")/../engine" && pwd)}"
# One frame of a film: still.sh <film-id> <frame> <out.png> [scale]
set -euo pipefail
here="${TOON25D_ENGINE:-$(cd "$(dirname "$0")/../engine" && pwd)}"
export REMOTION_TMP="${REMOTION_TMP:-$here/../.tmp}"; mkdir -p "$REMOTION_TMP"
mkdir -p "$(dirname "$3")"; out="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"  # the render runs inside the engine folder
cd "$here" && npx remotion still src/index.ts "$1" "$out" --frame="$2" --scale="${4:-1}" --gl=angle --log=error
