#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STAGING="$(mktemp -d "${TMPDIR:-/tmp}/evolink-seedance-2-5-npm-publish.XXXXXX")"

rsync -a \
  --exclude .git \
  --exclude .env \
  --exclude '.env.*' \
  --exclude node_modules \
  --exclude reports \
  --exclude .codex \
  --exclude .learnings \
  --exclude __pycache__ \
  --exclude '*.pyc' \
  --exclude 'README.*.md' \
  "$ROOT"/ "$STAGING"/

cp "$ROOT/README.npm.md" "$STAGING/README.md"

cd "$STAGING"
cleanup_auth_file() {
  if [ -f .npmrc ]; then
    : > .npmrc
  fi
}
trap cleanup_auth_file EXIT

for env_file in "$ROOT/.env" "$ROOT/.env.local" "$HOME/.evolink/env" "$HOME/.config/evolink/env"; do
  if [ -f "$env_file" ]; then
    set -a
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
PUBLISH_LOG="$(mktemp)"
set +e
if [ -n "${NODE_AUTH_TOKEN:-}" ]; then
  printf '//registry.npmjs.org/:_authToken=%s
' "$NODE_AUTH_TOKEN" > .npmrc
  npm publish --access public 2>&1 | tee "$PUBLISH_LOG"
else
  npm publish --access public --auth-type=web 2>&1 | tee "$PUBLISH_LOG"
fi
publish_status=${PIPESTATUS[0]}
set -e
if grep -Eq 'EOTP|one-time password|--otp' "$PUBLISH_LOG"; then
  echo "publish_status=blocked"
  echo "publish_blocker=publish remediation blocked: npm authentication requires browser/web approval; do not request OTP"
  exit 23
fi
if [ "$publish_status" -ne 0 ] && grep -Eqi 'ENEEDAUTH|E401|E403|authentication|auth token|login' "$PUBLISH_LOG"; then
  echo "publish_status=blocked"
  echo "publish_blocker=publish remediation blocked: NPM_TOKEN/npm_token failed or is missing; request owner approval for npm browser/web authentication"
  exit 23
fi
exit "$publish_status"
