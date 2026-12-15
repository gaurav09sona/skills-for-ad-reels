#!/usr/bin/env bash
set -euo pipefail

EXAMPLE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "${EXAMPLE_DIR}/../../scripts/seedance-2-5-video-gen.sh" "$@"
