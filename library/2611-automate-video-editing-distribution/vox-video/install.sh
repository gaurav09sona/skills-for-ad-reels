#!/usr/bin/env bash

set -euo pipefail

repo_url=${VOX_VIDEO_SKILL_REPO_URL:-https://github.com/CutbackVideo/automate-video-editing-distribution.git}
repo_branch=${VOX_VIDEO_SKILL_REPO_BRANCH:-main}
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

target="$skills_root/vox-video"

if ! command -v git >/dev/null 2>&1; then
  echo "Missing required command: git" >&2
  exit 69
fi

if [[ -e "$target" || -L "$target" ]]; then
  echo "Refusing to overwrite an existing skill: $target" >&2
  exit 73
fi

download_dir=$(mktemp -d "${TMPDIR:-/tmp}/vox-video-skill-download.XXXXXX")
install_dir=""
cleanup() {
  rm -rf "$download_dir"
  if [[ -n "$install_dir" && -d "$install_dir" ]]; then
    rm -rf "$install_dir"
  fi
}
trap cleanup EXIT

git clone --quiet --depth 1 --branch "$repo_branch" "$repo_url" "$download_dir/repo"
source_dir="$download_dir/repo/vox-video"

for required in SKILL.md references remotion scripts; do
  if [[ ! -e "$source_dir/$required" ]]; then
    echo "Repository is missing vox-video/$required" >&2
    exit 65
  fi
done

mkdir -p "$skills_root"
install_dir=$(mktemp -d "$skills_root/.vox-video.XXXXXX")

cp "$source_dir/SKILL.md" "$install_dir/SKILL.md"
cp -R "$source_dir/references" "$install_dir/references"
cp -R "$source_dir/remotion" "$install_dir/remotion"
cp -R "$source_dir/scripts" "$install_dir/scripts"
if [[ -d "$source_dir/agents" ]]; then
  cp -R "$source_dir/agents" "$install_dir/agents"
fi
chmod +x "$install_dir/scripts/make-foley.sh"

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
