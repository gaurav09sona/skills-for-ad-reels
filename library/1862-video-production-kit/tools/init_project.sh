#!/usr/bin/env bash
set -euo pipefail

# init_project.sh — bootstrap a new video project against the video-production-kit
#
# Usage:
#   bash tools/init_project.sh <project-name> <scope> [<title>]
#
# Arguments:
#   <project-name>  Directory name for the new project (e.g. hump-airlift-1942)
#   <scope>         Deepest non-singular layer: clip | chapter | episode
#   <title>         Human-readable title (optional; defaults to <project-name>)
#
# Scope mapping (see references/workflow.md §1):
#   clip     — single clip (2–3 min) OR multiple clips under root (10–20 min short doc)
#   chapter  — 1–2 hr standalone documentary (chapters under root, no episode layer)
#   episode  — multi-episode series (episodes under root)

usage() {
  cat <<EOF
Usage: $0 <project-name> <scope> [<title>]

Arguments:
  <project-name>  Directory name for the new project (e.g. hump-airlift-1942).
  <scope>         clip | chapter | episode  (deepest non-singular layer).
  <title>         Human-readable title (optional; defaults to <project-name>).

Scopes (see references/workflow.md §1):
  clip     — single clip (2–3 min) OR multi-clip short doc (10–20 min).
  chapter  — 1–2 hr standalone documentary (chapters under root, no episode layer).
  episode  — multi-episode series (episodes under root).

Flags:
  -h, --help  Print this help and exit.
EOF
}

# Handle -h / --help before strict arg checks.
case "${1:-}" in
  -h|--help) usage; exit 0 ;;
esac

if [ $# -lt 2 ]; then
  usage >&2
  exit 1
fi

PROJECT_NAME="$1"
SCOPE="$2"
TITLE="${3:-$PROJECT_NAME}"

case "$SCOPE" in
  clip|chapter|episode) ;;
  *)
    echo "Error: invalid scope '$SCOPE'. Use clip, chapter, or episode." >&2
    usage >&2
    exit 1
    ;;
esac

# Resolve kit path from this script's location: tools/init_project.sh → ../
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KIT_PATH="$(cd "$SCRIPT_DIR/.." && pwd)"
TEMPLATES="$SCRIPT_DIR/templates"

# Validate project dir doesn't exist (idempotency: bail rather than overwrite)
if [ -e "$PROJECT_NAME" ]; then
  echo "Error: '$PROJECT_NAME' already exists. Choose a different name or remove the existing path." >&2
  exit 1
fi

# Scope-derived strings
case "$SCOPE" in
  clip)
    SCOPE_DESC="Single clip or short multi-clip project (up to ~20 min)"
    EXAMPLE_PATH="clip01-example"
    ;;
  chapter)
    SCOPE_DESC="Standalone documentary (1–2 hours)"
    EXAMPLE_PATH="chapter01-example/clip01-example"
    ;;
  episode)
    SCOPE_DESC="Multi-episode series"
    EXAMPLE_PATH="episode01-example/chapter01-example/clip01-example"
    ;;
esac

echo "Initializing project: $PROJECT_NAME"
echo "  Scope:  $SCOPE  ($SCOPE_DESC)"
echo "  Title:  $TITLE"
echo "  Kit:    $KIT_PATH"
echo ""

# Helper: copy template through sed substitution
substitute() {
  local src="$1"
  local dst="$2"
  sed \
    -e "s|__PROJECT_NAME__|$PROJECT_NAME|g" \
    -e "s|__TITLE__|$TITLE|g" \
    -e "s|__SCOPE_DESCRIPTION__|$SCOPE_DESC|g" \
    -e "s|__KIT_PATH__|$KIT_PATH|g" \
    -e "s|__EXAMPLE_PATH__|$EXAMPLE_PATH|g" \
    -e "s|__CLIP_TITLE__|Example clip|g" \
    -e "s|__CHAPTER_TITLE__|Example chapter|g" \
    -e "s|__EPISODE_TITLE__|Example episode|g" \
    "$src" > "$dst"
}

# Helpers: build the leaf clip, chapter wrapper, episode wrapper
create_clip() {
  local dir="$1"
  mkdir -p "$dir/assets/images" "$dir/assets/narration" "$dir/assets/music" "$dir/assets/video"
  mkdir -p "$dir/tmp/cues" "$dir/stage/cues" "$dir/output"
  substitute "$TEMPLATES/script.md.template" "$dir/script.md"
  substitute "$TEMPLATES/build_clip.sh.template" "$dir/build_clip.sh"
  chmod +x "$dir/build_clip.sh"
  substitute "$TEMPLATES/sources.md.template" "$dir/sources.md"
  touch "$dir/bibliography.txt"
  cp "$TEMPLATES/assets/placeholder.jpg" "$dir/assets/images/"
  cp "$TEMPLATES/assets/placeholder_narration.mp3" "$dir/assets/narration/"
  # Source-credit ledger `assets/credits.tsv` is NOT seeded here — it is a DERIVED
  # artifact, regenerated from sources.md's ```tsv block by credits_sync.sh in
  # build_clip.sh preflight (and git-ignored). Author credits in sources.md; the
  # build FAILS on any on-screen still with no line there (source_credit.sh).
}

create_chapter() {
  local dir="$1"
  # No narration/ at chapter level by convention (workflow.md §2: narration is per-clip).
  mkdir -p "$dir/assets/images" "$dir/assets/music" "$dir/assets/video" "$dir/output"
  substitute "$TEMPLATES/outline_chapter.md.template" "$dir/outline.md"
  substitute "$TEMPLATES/build_chapter.sh.template" "$dir/build_chapter.sh"
  chmod +x "$dir/build_chapter.sh"
  create_clip "$dir/clip01-example"
}

create_episode() {
  local dir="$1"
  mkdir -p "$dir/output"
  substitute "$TEMPLATES/outline_episode.md.template" "$dir/outline.md"
  substitute "$TEMPLATES/build_episode.sh.template" "$dir/build_episode.sh"
  chmod +x "$dir/build_episode.sh"
  create_chapter "$dir/chapter01-example"
}

# Create project root
mkdir -p "$PROJECT_NAME"
cd "$PROJECT_NAME"

# Series-level files at root
substitute "$TEMPLATES/CLAUDE.md.template" "CLAUDE.md"
substitute "$TEMPLATES/README.md.template" "README.md"
substitute "$TEMPLATES/outline_series.md.template" "outline.md"
substitute "$TEMPLATES/gitignore.template" ".gitignore"

# Kit symlink so the project is self-aware of which skill it uses
mkdir -p ".claude/skills"
ln -s "$KIT_PATH" ".claude/skills/video-production-kit"

# Build the scope-appropriate nested tree
case "$SCOPE" in
  clip)    create_clip "clip01-example" ;;
  chapter) create_chapter "chapter01-example" ;;
  episode) create_episode "episode01-example" ;;
esac

# Git init + first commit
if command -v git >/dev/null 2>&1; then
  git init -q
  git add -A
  if git diff --cached --quiet; then
    : # nothing to commit (shouldn't happen)
  else
    git commit -q -m "feat: initialize $PROJECT_NAME ($SCOPE-scope) via video-production-kit init_project.sh" || \
      echo "Note: git commit skipped (configure user.name/user.email or commit manually)" >&2
  fi
else
  echo "Note: git not found; skipping git init" >&2
fi

# Next-step guidance
cat <<EOF

Created project: $PROJECT_NAME/
  Scope:    $SCOPE  ($SCOPE_DESC)
  Example:  $EXAMPLE_PATH/

Next steps — the same checklist (with markdown checkboxes you can tick off) is at:
  $PROJECT_NAME/README.md

Quick start:

  1. Test the example clip end-to-end:
       cd $PROJECT_NAME/$EXAMPLE_PATH
       bash build_clip.sh
       open output/clip.mp4

EOF

case "$SCOPE" in
  chapter)
    cat <<EOF
  2. Build the chapter once the example clip works:
       cd $PROJECT_NAME/chapter01-example
       bash build_chapter.sh
       open output/chapter.mp4

EOF
    ;;
  episode)
    cat <<EOF
  2. Build the chapter and episode once the example clip works:
       cd $PROJECT_NAME/episode01-example/chapter01-example
       bash build_chapter.sh
       cd ..
       bash build_episode.sh
       open output/episode.mp4

EOF
    ;;
esac

cat <<EOF
  3. Author your project:
       - Edit $PROJECT_NAME/outline.md (project-level overview)
EOF

case "$SCOPE" in
  chapter|episode)
    echo "       - Edit chapter outline at $PROJECT_NAME/[...]/chapter01-example/outline.md"
    echo "       - Rename chapter01-example/ to chapter01-<your-slug>/ once you have a real chapter"
    ;;
esac

case "$SCOPE" in
  episode)
    echo "       - Add more episodes by duplicating episode01-example/ as episode02-<slug>/, etc."
    ;;
esac

cat <<EOF
       - Replace clip01-example/ with real clip folders; one per cue-format script.md
       - Source assets into the appropriate assets/ folders

  4. Kit references:
       - .claude/skills/video-production-kit/references/workflow.md  — full pipeline
       - .claude/skills/video-production-kit/references/cue-format.md — script.md vocabulary
       - .claude/skills/video-production-kit/SKILL.md                 — recipe catalog

EOF
