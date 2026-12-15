#!/usr/bin/env bash
# Replace duplicate files in compositions/*/assets/ with hard links to one shared copy.
# Compares by content (md5) against the campaign assets/, work/ and other compositions.
# Dry-run by default; pass --apply to make changes. Never deletes content: every
# duplicate becomes a hard link to an identical file, so renders are unchanged.
# Usage: dedupe_assets.sh [campaign-root=.] [--apply]
set -euo pipefail

ROOT="."; APPLY=0
for a in "$@"; do
  case "$a" in
    --apply) APPLY=1 ;;
    -h|--help) sed -n '2,6p' "$0"; exit 0 ;;
    *) ROOT="$a" ;;
  esac
done
cd "$ROOT"
[ -d compositions ] || { echo "No compositions/ in $(pwd)"; exit 1; }

# Canonical copies are preferred in this order: assets/, work/, then compositions.
list() {
  { find assets work -type f -size +0 2>/dev/null || true
    find compositions -path '*/node_modules' -prune -o -type f -path 'compositions/*/assets/*' -size +0 -print 2>/dev/null || true
  } | while IFS= read -r f; do printf '%s\t%s\n' "$(md5sum "$f" | cut -d' ' -f1)" "$f"; done
}

declare -A canon
saved=0; count=0
while IFS=$'\t' read -r hash file; do
  if [ -z "${canon[$hash]:-}" ]; then canon[$hash]="$file"; continue; fi
  src="${canon[$hash]}"
  case "$file" in compositions/*/assets/*) ;; *) continue ;; esac   # only rewrite composition copies
  [ "$(stat -c %i "$src")" = "$(stat -c %i "$file")" ] && continue    # already linked
  size=$(stat -c %s "$file")
  count=$((count + 1)); saved=$((saved + size))
  if [ "$APPLY" = 1 ]; then
    tmp="$file.dedupe-tmp"
    if ln "$src" "$tmp" 2>/dev/null; then mv -f "$tmp" "$file"; echo "linked  $file -> $src"
    else rm -f "$tmp"; echo "skipped $file (different filesystem?)"; count=$((count - 1)); saved=$((saved - size)); fi
  else
    echo "dup     $file == $src"
  fi
done < <(list)

mb=$((saved / 1024 / 1024))
if [ "$APPLY" = 1 ]; then echo "Linked $count file(s), freed ~${mb} MB."
else echo "$count duplicate(s), ~${mb} MB reclaimable. Re-run with --apply to hard-link them."; fi
