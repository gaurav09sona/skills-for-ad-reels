#!/usr/bin/env bash
# tts_korean.sh — ElevenLabs Korean TTS (Brian voice)
#
# Usage: tts_korean.sh "한국어 텍스트" output.mp3 [stability=0.4] [similarity=0.8] [style=0.45]
#
# Requires: ELEVENLABS_API_KEY env var
# Optional: VOICE_ID env var (default Brian Korean Seoul: r2b2z8wPmZeh7CQksHSs)
#
# Rate limit: ElevenLabs allows 3 concurrent requests max. Run in batches of 3
# or sequentially when generating many segments.

set -euo pipefail

TEXT="${1:?text required}"
OUT="${2:?output mp3 path required}"
STAB="${3:-0.4}"
SIM="${4:-0.8}"
STYLE="${5:-0.45}"

if [[ -z "${ELEVENLABS_API_KEY:-}" ]]; then
  echo "ERROR: ELEVENLABS_API_KEY env var not set" >&2
  echo "  export ELEVENLABS_API_KEY=sk_..." >&2
  exit 1
fi

VOICE="${VOICE_ID:-r2b2z8wPmZeh7CQksHSs}"
URL="https://api.elevenlabs.io/v1/text-to-speech/${VOICE}?output_format=mp3_44100_128"

# Build JSON body with python for safe escaping
BODY=$(python3 -c "
import json, sys
print(json.dumps({
  'text': sys.argv[1],
  'model_id': 'eleven_multilingual_v2',
  'voice_settings': {
    'stability': float(sys.argv[2]),
    'similarity_boost': float(sys.argv[3]),
    'style': float(sys.argv[4]),
    'use_speaker_boost': True
  }
}, ensure_ascii=False))
" "$TEXT" "$STAB" "$SIM" "$STYLE")

mkdir -p "$(dirname "$OUT")"

HTTP=$(curl -s -w '%{http_code}' -o "$OUT" -X POST "$URL" \
  -H "xi-api-key: ${ELEVENLABS_API_KEY}" \
  -H "Content-Type: application/json" \
  -d "$BODY")

if [[ "$HTTP" != "200" ]]; then
  echo "ERROR: ElevenLabs returned HTTP $HTTP" >&2
  head -c 400 "$OUT" >&2
  echo "" >&2
  exit 1
fi

# Validate the file is actually an mp3 (not a JSON error)
FIRST_BYTES=$(head -c 4 "$OUT" | od -An -c | tr -d ' \n')
if [[ "$FIRST_BYTES" == *"{"* ]]; then
  echo "ERROR: ElevenLabs returned JSON instead of audio (likely rate limited)" >&2
  head -c 400 "$OUT" >&2
  echo "" >&2
  exit 1
fi

DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$OUT")
echo "OK: $OUT (${DUR}s)"
