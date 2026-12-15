#!/usr/bin/env bash
set -Eeuo pipefail

# Publish the current Skill source to GitHub and expose one stable latest ZIP.
# Usage: ./scripts/publish-github.sh [OWNER/REPOSITORY] [public|private]

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

REPO_INPUT="${1:-claude-ai-connector-skill}"
VISIBILITY="${2:-public}"
DESCRIPTION="Latest-first Claude Skill for anime-style 3D animation production, project intake, dialogue, lip-sync, choreography, camera, audio, and quality control."
ASSET="$ROOT_DIR/release-assets/NEXORA-Claude-Skill-latest.zip"
CHECKSUM="$ASSET.sha256"
RELEASE_NOTES="$ROOT_DIR/RELEASE_NOTES.md"
VERSION="$(tr -d '[:space:]' < "$ROOT_DIR/VERSION")"
TAG="v${VERSION}"
TITLE="NEXORA ${TAG} — Latest Claude Skill"

case "$VISIBILITY" in
  public) VISIBILITY_FLAG="--public" ;;
  private) VISIBILITY_FLAG="--private" ;;
  *) echo "ERROR: visibility must be 'public' or 'private'." >&2; exit 2 ;;
esac

for bin in git gh python3 sha256sum; do
  command -v "$bin" >/dev/null 2>&1 || {
    echo "ERROR: '$bin' is required but was not found in PATH." >&2
    exit 2
  }
done

[[ -f "$ROOT_DIR/SKILL.md" ]] || { echo "ERROR: SKILL.md missing from repository root." >&2; exit 2; }
[[ -f "$ASSET" ]] || { echo "ERROR: latest Skill ZIP missing: $ASSET" >&2; exit 2; }
[[ -f "$RELEASE_NOTES" ]] || { echo "ERROR: RELEASE_NOTES.md missing." >&2; exit 2; }

# Check that the release asset is an uploadable Claude Skill ZIP.
python3 - "$ASSET" <<'PY'
import sys, zipfile
p = sys.argv[1]
with zipfile.ZipFile(p) as z:
    names = set(z.namelist())
    if "SKILL.md" not in names:
        raise SystemExit("ERROR: release asset must contain SKILL.md at ZIP root")
print("Verified: latest asset contains root-level SKILL.md")
PY

# Authenticate before making any GitHub changes.
gh auth status >/dev/null
GH_LOGIN="$(gh api user --jq .login)"
GH_ID="$(gh api user --jq .id)"
if [[ "$REPO_INPUT" == */* ]]; then
  FULL_REPO="$REPO_INPUT"
else
  FULL_REPO="${GH_LOGIN}/${REPO_INPUT}"
fi

# Bind repository links in the README to the actual owner/repository.
python3 - "$ROOT_DIR/README.md" "$FULL_REPO" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
s = s.replace("__REPO_FULL__", sys.argv[2])
p.write_text(s, encoding="utf-8")
PY

# Set a local Git identity without changing global Git configuration.
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git init -b main
fi
git branch -M main
if [[ -z "$(git config user.name || true)" ]]; then
  git config user.name "${GIT_AUTHOR_NAME:-$GH_LOGIN}"
fi
if [[ -z "$(git config user.email || true)" ]]; then
  GH_EMAIL="$(gh api user --jq '.email // empty')"
  if [[ -z "$GH_EMAIL" ]]; then
    GH_EMAIL="${GH_ID}+${GH_LOGIN}@users.noreply.github.com"
  fi
  git config user.email "${GIT_AUTHOR_EMAIL:-$GH_EMAIL}"
fi

# Regenerate checksum at publish time and commit the complete latest source.
(
  cd "$ROOT_DIR"
  sha256sum "release-assets/NEXORA-Claude-Skill-latest.zip" > "release-assets/NEXORA-Claude-Skill-latest.zip.sha256"
)
git add -A
if ! git diff --cached --quiet; then
  git commit -m "Release NEXORA ${TAG}"
fi

# Create the remote if needed. Existing populated repositories are preserved;
# the push below is allowed only when their main history is an ancestor.
if ! gh repo view "$FULL_REPO" >/dev/null 2>&1; then
  gh repo create "$FULL_REPO" "$VISIBILITY_FLAG" --description "$DESCRIPTION"
fi

REMOTE_URL="https://github.com/${FULL_REPO}.git"
if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REMOTE_URL"
else
  git remote add origin "$REMOTE_URL"
fi

REMOTE_HEADS="$(git ls-remote --heads origin || true)"
if [[ -n "$REMOTE_HEADS" ]]; then
  git fetch origin
  if ! git show-ref --verify --quiet refs/remotes/origin/main; then
    echo "ERROR: GitHub repository has remote branches but no origin/main." >&2
    echo "To avoid overwriting an existing repository, publishing stopped." >&2
    exit 3
  fi
  if ! git merge-base --is-ancestor origin/main main; then
    echo "ERROR: remote main is not an ancestor of local main." >&2
    echo "The remote repository has separate/newer history; no force-push was attempted." >&2
    exit 3
  fi
fi

git push -u origin main

gh repo edit "$FULL_REPO" \
  --description "$DESCRIPTION" \
  --default-branch main \
  --add-topic claude \
  --add-topic claude-skill \
  --add-topic ai-agent \
  --add-topic animation \
  --add-topic anime \
  --add-topic 3d-animation \
  --add-topic lip-sync \
  --add-topic creative-tools

# Create the versioned release and explicitly mark it Latest. On rerun, replace
# the two intended assets only; do not remove unrelated release assets.
if gh release view "$TAG" --repo "$FULL_REPO" >/dev/null 2>&1; then
  gh release upload "$TAG" "$ASSET" "$CHECKSUM" --clobber --repo "$FULL_REPO"
  gh release edit "$TAG" --latest --notes-file "$RELEASE_NOTES" --repo "$FULL_REPO"
else
  gh release create "$TAG" "$ASSET" "$CHECKSUM" \
    --title "$TITLE" \
    --notes-file "$RELEASE_NOTES" \
    --latest \
    --repo "$FULL_REPO"
fi

cat <<OUT

PUBLISH COMPLETE
Repository: https://github.com/${FULL_REPO}
Latest release: https://github.com/${FULL_REPO}/releases/latest
Direct Skill download: https://github.com/${FULL_REPO}/releases/latest/download/NEXORA-Claude-Skill-latest.zip
Clone latest source: git clone https://github.com/${FULL_REPO}.git
Release tag: ${TAG}
OUT
