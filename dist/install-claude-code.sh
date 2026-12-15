#!/usr/bin/env bash
# Installs every skill from gaurav09sona/skills-for-ad-reels into your personal Claude Code skills folder,
# so they are available in every project and every Claude Code session on this machine.
set -euo pipefail
TMP="$(mktemp -d)"
git clone --depth 1 https://github.com/gaurav09sona/skills-for-ad-reels "$TMP/repo"
mkdir -p "$HOME/.claude/skills"
cp -R "$TMP/repo/skills/." "$HOME/.claude/skills/"
rm -rf "$TMP"
echo "Done. $(ls "$HOME/.claude/skills" | wc -l) skill folders now in $HOME/.claude/skills. Restart Claude Code."
