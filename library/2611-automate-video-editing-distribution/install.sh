#!/usr/bin/env bash

set -euo pipefail

repo_url=${SELECTS_SKILL_REPO_URL:-https://github.com/CutbackVideo/automate-video-editing-distribution.git}
repo_branch=${SELECTS_SKILL_REPO_BRANCH:-main}
install_target=${1:---codex}

if [[ $# -gt 1 ]]; then
  echo "Usage: install.sh [--codex|--claude]" >&2
  exit 64
fi

case "$install_target" in
  --codex)
    skills_root="${CODEX_HOME:-$HOME/.codex}/skills"
    ;;
  --claude)
    skills_root="$HOME/.claude/skills"
    ;;
  *)
    echo "Usage: install.sh [--codex|--claude]" >&2
    exit 64
    ;;
esac

target="$skills_root/automate-video-editing-distribution"

if ! command -v git >/dev/null 2>&1; then
  echo "Missing required command: git" >&2
  exit 69
fi

if [[ -e "$target" || -L "$target" ]]; then
  echo "Refusing to overwrite an existing skill: $target" >&2
  exit 73
fi

download_dir=$(mktemp -d "${TMPDIR:-/tmp}/selects-skill-download.XXXXXX")
install_dir=""
cleanup() {
  rm -rf "$download_dir"
  if [[ -n "$install_dir" && -d "$install_dir" ]]; then
    rm -rf "$install_dir"
  fi
}
trap cleanup EXIT

git clone --quiet --depth 1 --branch "$repo_branch" "$repo_url" "$download_dir/repo"
mkdir -p "$skills_root"
install_dir=$(mktemp -d "$skills_root/.automate-video-editing-distribution.XXXXXX")

cp "$download_dir/repo/SKILL.md" "$install_dir/SKILL.md"
cp -R "$download_dir/repo/agents" "$install_dir/agents"
cp -R "$download_dir/repo/references" "$install_dir/references"
cp -R "$download_dir/repo/scripts" "$install_dir/scripts"
cp -R "$download_dir/repo/tests" "$install_dir/tests"
chmod +x "$install_dir/scripts/render-short.sh" "$install_dir/scripts/words-to-ass.mjs"

if [[ -e "$target" || -L "$target" ]]; then
  echo "Refusing to overwrite an existing skill: $target" >&2
  exit 73
fi
mv -n "$install_dir" "$target"
if [[ -d "$install_dir" ]]; then
  echo "Installation target appeared concurrently; nothing was overwritten: $target" >&2
  exit 73
fi
install_dir=""
printf 'Installed %s\n' "$target"
