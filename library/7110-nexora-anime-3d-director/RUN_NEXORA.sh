#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
if [ "$#" -eq 0 ]; then echo 'Usage: ./RUN_NEXORA.sh "describe your animation"'; exit 2; fi
PY="$ROOT/.venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3)"
"$PY" scripts/create_and_produce.py --prompt "$*"
