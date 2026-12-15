#!/usr/bin/env bash
set -euo pipefail

# The repository script implements the complete create -> poll -> final URL flow.
# Its create request sends:
# X-EvoLink-Source, X-EvoLink-Skill, X-EvoLink-Package,
# X-EvoLink-Campaign, and X-EvoLink-Touchpoint.
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

exec "$REPO_ROOT/scripts/minimax-h3-video-gen.sh" \
  "A cinematic macro shot of a green glass frog breathing on a rain-covered leaf" \
  --mode text \
  --duration 5 \
  --quality 2k \
  --aspect-ratio 16:9 \
  --touchpoint first_run \
  "$@"
