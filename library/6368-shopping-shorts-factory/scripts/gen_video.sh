#!/usr/bin/env bash
# gen_video.sh — Higgsfield Kling 3.0 i2v video generation (9:16 vertical)
#
# Usage: gen_video.sh "prompt text" <duration_seconds> <start_image_id>
#        Prints the job UUID on stdout.
#
# Cost: ~1.75 credits per second
# Duration range: 3–15 seconds (Kling 3.0 limit)

set -euo pipefail

PROMPT="${1:?prompt required}"
DURATION="${2:?duration in seconds required (3-15)}"
START_IMAGE="${3:?start_image_id required}"
ASPECT="${4:-9:16}"

if (( DURATION < 3 || DURATION > 15 )); then
  echo "ERROR: duration must be 3..15, got $DURATION" >&2
  exit 1
fi

RAW=$(higgsfield generate create kling3_0 --json \
  --prompt "$PROMPT" \
  --duration "$DURATION" \
  --aspect_ratio "$ASPECT" \
  --start-image "$START_IMAGE" 2>&1)

ID=$(echo "$RAW" | python3 -c "
import json, sys
try:
  d = json.load(sys.stdin)
  if isinstance(d, list) and d:
    print(d[0])
  else:
    print('ERR', d, file=sys.stderr)
    sys.exit(1)
except Exception as e:
  print('PARSE_ERR', e, file=sys.stderr)
  sys.exit(1)
")

echo "$ID"
