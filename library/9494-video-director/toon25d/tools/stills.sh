#!/usr/bin/env bash
export TOON25D_ENGINE="${TOON25D_ENGINE:-$(cd "$(dirname "$0")/../engine" && pwd)}"
# Many frames at once, three renders in parallel: stills.sh <film-id> <out-dir> <scale> <seconds...>
# Writes <out-dir>/t<seconds>.png for each time (frame = seconds x 60).
set -uo pipefail
id="$1"; dir="$2"; scale="$3"; shift 3
mkdir -p "$dir"
for s in "$@"; do
  f=$(python -c "print(round($s*60))")
  bash "$(dirname "$0")/still.sh" "$id" "$f" "$dir/t$s.png" "$scale" &
  while [ "$(jobs -r | wc -l)" -ge 3 ]; do wait -n; done
done
wait
