#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

bash -n \
  scripts/minimax-h3-video-gen.sh \
  scripts/publish-npm.sh \
  examples/curl/complete-flow.sh
node --check bin/cli.js
node --check examples/javascript/complete-flow.mjs
python3 -m py_compile examples/python/complete_flow.py

scripts/minimax-h3-video-gen.sh \
  "A paper boat crossing a moonlit puddle" \
  --mode text \
  --duration 5 \
  --quality 2k \
  --aspect-ratio 16:9 \
  --dry-run >/dev/null

scripts/minimax-h3-video-gen.sh \
  "The first frame comes alive" \
  --mode image \
  --image-start https://input.invalid/start.jpg \
  --duration 5 \
  --quality 2k \
  --aspect-ratio adaptive \
  --dry-run >/dev/null

scripts/minimax-h3-video-gen.sh \
  "Preserve the subject and motion" \
  --mode reference \
  --image-url https://input.invalid/reference.jpg \
  --video-url https://input.invalid/motion.mp4 \
  --audio-url https://input.invalid/voice.mp3 \
  --duration 5 \
  --quality 2k \
  --aspect-ratio 16:9 \
  --dry-run >/dev/null

invalid_log="$(mktemp "${TMPDIR:-/tmp}/minimax-h3-invalid.XXXXXX")"
trap 'rm -f "$invalid_log"' EXIT
if scripts/minimax-h3-video-gen.sh \
  "Audio alone must fail" \
  --mode reference \
  --audio-url https://input.invalid/voice.mp3 \
  --dry-run >"$invalid_log" 2>&1; then
  echo "expected audio-only reference validation to fail" >&2
  exit 1
fi
grep -q "audio-only is unsupported" "$invalid_log"

echo "verify-release: PASS"
