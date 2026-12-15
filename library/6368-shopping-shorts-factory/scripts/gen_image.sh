#!/usr/bin/env bash
# gen_image.sh — Higgsfield Nano Banana Pro image generation (9:16 vertical)
#
# Usage: gen_image.sh "prompt text"
#        Prints the job UUID on stdout (so callers can collect IDs for parallel jobs).
#
# Cost: ~2 credits per image at 9:16

set -euo pipefail

PROMPT="${1:?prompt required}"
ASPECT="${2:-9:16}"

# CLI prints JSON array like ["uuid"] when --json
RAW=$(higgsfield generate create nano_banana_2 --json \
  --prompt "$PROMPT" \
  --aspect_ratio "$ASPECT" 2>&1)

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
