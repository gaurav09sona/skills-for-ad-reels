#!/usr/bin/env bash
# wait_higgsfield.sh — Poll a Higgsfield job until completed, then print result_url
#
# Usage: wait_higgsfield.sh <job_id> [timeout=8m] [interval=4s]

set -euo pipefail

ID="${1:?job_id required}"
TIMEOUT="${2:-8m}"
INTERVAL="${3:-4s}"

RAW=$(higgsfield generate wait "$ID" --timeout "$TIMEOUT" --interval "$INTERVAL" --quiet --json 2>&1)

URL=$(echo "$RAW" | python3 -c "
import json, sys
try:
  d = json.load(sys.stdin)
  # Two possible shapes: top-level result_url, or generation.results.rawUrl
  url = d.get('result_url')
  if not url:
    gen = d.get('generation', {})
    res = gen.get('results') or d.get('results')
    if isinstance(res, dict):
      url = res.get('rawUrl') or res.get('raw_url')
    elif isinstance(res, list) and res:
      url = res[0].get('rawUrl') or res[0].get('raw_url')
  if url:
    print(url)
  else:
    print('NO_URL', d, file=sys.stderr)
    sys.exit(1)
except Exception as e:
  print('PARSE_ERR', e, file=sys.stderr)
  sys.exit(1)
")

echo "$URL"
