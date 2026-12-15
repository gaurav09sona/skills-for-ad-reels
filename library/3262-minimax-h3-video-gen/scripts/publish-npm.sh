#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STAGING="$(mktemp -d "${TMPDIR:-/tmp}/evolink-minimax-h3-npm.XXXXXX")"
PUBLISH_LOG="$(mktemp "${TMPDIR:-/tmp}/evolink-minimax-h3-publish.XXXXXX")"
trap 'rm -rf "$STAGING"; rm -f "$PUBLISH_LOG"' EXIT
DRY_RUN=false
if [ "${1:-}" = "--dry-run" ]; then
  DRY_RUN=true
elif [ "$#" -gt 0 ]; then
  echo "usage: scripts/publish-npm.sh [--dry-run]" >&2
  exit 2
fi

rsync -a \
  --exclude .git \
  --exclude node_modules \
  --exclude reports \
  --exclude .codex \
  --exclude tools \
  --exclude skills \
  "$ROOT"/ "$STAGING"/

cp "$ROOT/README.npm.md" "$STAGING/README.md"
rm -f "$STAGING"/README.*.md "$STAGING/README.npm.md"

cd "$STAGING"

for env_file in "$ROOT/.env" "$ROOT/.env.local" "$HOME/.evolink/env" "$HOME/.config/evolink/env"; do
  if [ -f "$env_file" ]; then
    set -a
    # shellcheck disable=SC1090
    . "$env_file"
    set +a
  fi
done

if [ -z "${NPM_TOKEN:-}" ] && [ -n "${npm_token:-}" ]; then
  NPM_TOKEN="$npm_token"
fi
if [ -n "${NPM_TOKEN:-}" ] && [ -z "${NODE_AUTH_TOKEN:-}" ]; then
  NODE_AUTH_TOKEN="$NPM_TOKEN"
fi

npm pack --dry-run --json --ignore-scripts

if [ "$DRY_RUN" = true ]; then
  echo "publish_status=dry-run-only"
  exit 0
fi

set +e
if [ -n "${NODE_AUTH_TOKEN:-}" ]; then
  printf '//registry.npmjs.org/:_authToken=%s\n' "$NODE_AUTH_TOKEN" > .npmrc
  npm publish --access public 2>&1 | tee "$PUBLISH_LOG"
else
  npm publish --access public --auth-type=web 2>&1 | tee "$PUBLISH_LOG"
fi
publish_status=${PIPESTATUS[0]}
set -e

if grep -Eq 'EOTP|one-time password|--otp' "$PUBLISH_LOG"; then
  echo "publish_status=blocked"
  echo "publish_blocker=publish remediation blocked: npm requested an OTP; use browser/web authentication and do not request, collect, store, or pass an OTP"
  exit 23
fi
if [ "$publish_status" -ne 0 ] && grep -Eqi 'ENEEDAUTH|E401|E403|authentication|auth token|login' "$PUBLISH_LOG"; then
  echo "publish_status=blocked"
  echo "publish_blocker=publish remediation blocked: token auth failed or is missing; continue only through approved npm browser/web authentication"
  exit 23
fi

exit "$publish_status"
