#!/usr/bin/env bash
# Create the recommended video-editing folder structure in a project.
# Only creates what is missing — never moves, renames or overwrites existing files.
# Usage: init_project.sh [folder=.]
set -euo pipefail
ROOT="${1:-.}"
mkdir -p "$ROOT" && cd "$ROOT"

created=()
mk() { for d in "$@"; do [ -d "$d" ] || { mkdir -p "$d"; created+=("$d/"); }; done; }
put() { [ -e "$1" ] || { cat > "$1"; created+=("$1"); }; }

mk sources assets/logos assets/fonts assets/music references work transcripts compositions exports

put brief.md <<'BRIEF'
# Brief

- Client / speaker:
- Platform(s): Instagram Reels / TikTok / YouTube Shorts
- Audience & goal:
- Language (captions):
- Number of clips wanted (or "recommend"):
- Topics / moments to prioritise:
- Must-avoid (claims, names, sections):
- Style references (files in references/ or links):
- Deadline:
BRIEF

put references/notes.md <<'NOTES'
# Reference notes

What to borrow from each reference (title style, pacing, captions, framing, sound):
NOTES

if [ ${#created[@]} -gt 0 ]; then
  echo "Created:"; printf '  %s\n' "${created[@]}"
else
  echo "Structure already in place — nothing created."
fi
echo "Drop raw footage in sources/, logos/fonts/music in assets/, style examples in references/."
