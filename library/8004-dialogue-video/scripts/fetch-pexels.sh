#!/usr/bin/env bash
# Fetch a Pexels video for the given query, cache locally, print absolute path.
# Usage: PEXELS_API_KEY=xxx bash fetch-pexels.sh "tesla car" /path/to/output.mp4
set -e
QUERY="${1:?missing query}"
OUT="${2:?missing output path}"

[ -z "$PEXELS_API_KEY" ] && { echo "PEXELS_API_KEY not set"; exit 1; }

CACHE_DIR="${HOME}/.cache/dialogue-video/pexels"
mkdir -p "$CACHE_DIR"

# Cache key: hash of query
KEY=$(echo -n "$QUERY" | shasum | cut -c1-12)
CACHED="$CACHE_DIR/$KEY.mp4"

if [ -f "$CACHED" ] && [ -s "$CACHED" ]; then
  cp "$CACHED" "$OUT"
  echo "$OUT"
  exit 0
fi

# Search Pexels (landscape, HD)
RESPONSE=$(curl -sS -H "Authorization: $PEXELS_API_KEY" \
  "https://api.pexels.com/videos/search?query=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$QUERY")&per_page=5&orientation=landscape&size=medium")

# Pick first video's HD file (or fallback SD)
URL=$(python3 -c "
import json, sys
d = json.loads(sys.stdin.read())
for v in d.get('videos', []):
    files = sorted(v.get('video_files', []), key=lambda f: f.get('width', 0), reverse=True)
    for f in files:
        if f.get('width', 0) <= 1280 and f.get('link'):
            print(f['link']); exit(0)
    if files: print(files[0]['link']); exit(0)
" <<< "$RESPONSE")

if [ -z "$URL" ]; then
  echo "No Pexels result for: $QUERY" >&2
  exit 2
fi

curl -sSL -o "$CACHED" "$URL"
cp "$CACHED" "$OUT"
echo "$OUT"
