#!/usr/bin/env bash
# LOCKED: remotionskill → videoskill.ideatr.dev ONLY
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
DOMAIN="videoskill.ideatr.dev"
PROJECT="videoskill"

vercel link --yes --project "$PROJECT"
DEPLOY_URL=$(vercel --prod --yes 2>&1 | rg -o "https://${PROJECT}-[a-z0-9-]+\\.vercel\\.app" | tail -1)
if [[ -z "${DEPLOY_URL}" ]]; then
  echo "Deploy failed — could not parse deployment URL" >&2
  exit 1
fi
vercel alias set "$DEPLOY_URL" "$DOMAIN"
echo "Live: https://${DOMAIN}"
