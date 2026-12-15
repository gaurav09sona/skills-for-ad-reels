#!/bin/sh
# Start a new explainer: kit/new.sh <name>  →  projects/<name>/
set -e
[ -n "$1" ] || { echo "usage: kit/new.sh <name>"; exit 1; }
root="$(cd "$(dirname "$0")/.." && pwd)"
dest="$root/projects/$1"
[ -e "$dest" ] && { echo "projects/$1 already exists"; exit 1; }
mkdir -p "$root/projects"
cp -R "$root/kit/template" "$dest"
title="$(echo "$1" | tr '-' ' ')"
sed -i '' "s/<title>Untitled Explainer<\/title>/<title>$title<\/title>/" "$dest/index.html"
"$root/../stories/.venv/bin/python" "$root/kit/storyboard.py" "$dest" >/dev/null
echo "created projects/$1"
echo "  1. story.md       audience, takeaway, arc, scene list"
echo "  2. storyboard.md  per scene: VO (all its narration) + NOTES (looks, moves, transitions)"
echo "  3. scenes/*.js    build from the storyboard (kit/mo check while roughing, voice once approved)"
