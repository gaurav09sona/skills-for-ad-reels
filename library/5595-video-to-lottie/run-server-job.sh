#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 /www/wwwroot/video-to-lottie-jobs/<job-name>" >&2
  exit 2
fi

JOB_DIR="$1"
MANIFEST="$JOB_DIR/manifest.json"

if [ ! -f "$MANIFEST" ]; then
  echo "Missing manifest: $MANIFEST" >&2
  exit 2
fi

mkdir -p "$JOB_DIR/outputs"

docker run --rm \
  --network host \
  --env-file /www/wwwroot/spl-birefnet/.env \
  -v "$JOB_DIR:/work" \
  video-to-lottie:latest \
  --manifest /work/manifest.json \
  --output /work/outputs \
  --ffmpeg ffmpeg \
  --matting-endpoint http://127.0.0.1:7861/matte/batch \
  --matting-endpoint-type fastapi \
  --matting-token-env MATTING_API_TOKEN \
  --matting-batch-size 8 \
  --matting-timeout-sec 900 \
  --keep-work
