#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPT="${ROOT}/scripts/seedance-2-5-video-gen.sh"

"$SCRIPT" "A paper airplane crosses a studio" --mode text --duration 5 --dry-run >/dev/null
"$SCRIPT" "Subtle premium push-in" --mode image --image-url "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=1200" --dry-run >/dev/null
"$SCRIPT" "Extend @video1 with @audio1" --mode reference --video-url "https://storage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4" --audio-url "https://samplelib.com/lib/preview/mp3/sample-3s.mp3" --duration 8 --dry-run >/dev/null

expect_failure() {
  if "$@" >/dev/null 2>&1; then
    printf 'Expected failure but command passed: %s\n' "$*" >&2
    exit 1
  fi
}

expect_failure "$SCRIPT" "Missing image" --mode image --dry-run
expect_failure "$SCRIPT" "Missing media" --mode reference --dry-run
expect_failure "$SCRIPT" "Unsupported media" --mode text --image-url "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=1200" --dry-run
expect_failure "$SCRIPT" "Bad duration" --mode text --duration 3 --dry-run
expect_failure "$SCRIPT" "Bad callback" --mode text --callback-url http://127.0.0.1/callback --dry-run
expect_failure "$SCRIPT" "Bad extension" --mode image --image-url "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=1200" --web-search true --dry-run

printf 'dry_run_tests=passed\n'
