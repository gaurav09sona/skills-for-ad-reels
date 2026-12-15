#!/usr/bin/env bash
#
# organize.sh — sort a day's raw reel footage into numbered take folders.
#
# Pairs DJI drone clips with NINJAU main-camera clips by capture order:
#   01/ <- first DJI  + first NINJAU
#   02/ <- second DJI + second NINJAU
#   ...
# Ignores final*.mp4 and any other files (screen recordings, broll/, images, etc.).
#
# Usage:
#   organize.sh [DATE_DIR] [--dry-run]
#     DATE_DIR   path to the day's folder (default: today's under the reels root)
#     --dry-run  print the plan without moving anything
#
set -euo pipefail

# Machine-specific absolute paths live in local.env (gitignored; see local.env.example).
HERE="$(cd "$(dirname "$0")" && pwd)"
LOCAL_ENV="${LOCAL_ENV_FILE:-$HERE/local.env}"
[ -f "$LOCAL_ENV" ] && { set -a; . "$LOCAL_ENV"; set +a; }

ROOT="${REELS_ROOT:-${BOOST_DATA:-$HOME/boost_data}/reels}"
DRY_RUN=0
DATE_DIR=""

for arg in "$@"; do
  case "$arg" in
    --dry-run|-n) DRY_RUN=1 ;;
    *)            DATE_DIR="$arg" ;;
  esac
done

[[ -z "$DATE_DIR" ]] && DATE_DIR="$ROOT/$(date +%F)"

if [[ ! -d "$DATE_DIR" ]]; then
  echo "Error: date folder not found: $DATE_DIR" >&2
  exit 1
fi

shopt -s nullglob nocaseglob

# Raw originals only. DJI originals end in _D.MP4 (rendered derivatives are _D_1.mp4).
djis=()
for f in "$DATE_DIR"/DJI_*_D.MP4; do
  [[ "$(basename "$f")" == ._* ]] && continue   # skip AppleDouble sidecars
  djis+=("$f")
done

ninjas=()
for f in "$DATE_DIR"/NINJAU_*.MOV; do
  [[ "$(basename "$f")" == ._* ]] && continue
  ninjas+=("$f")
done

# Glob expansion is already lexically sorted (= capture order for these names).
n=${#djis[@]}

if [[ $n -eq 0 && ${#ninjas[@]} -eq 0 ]]; then
  echo "No raw DJI/NINJAU clips found in: $DATE_DIR"
  exit 0
fi

if [[ $n -ne ${#ninjas[@]} ]]; then
  echo "Count mismatch in $DATE_DIR:" >&2
  echo "  DJI    (${#djis[@]}): $(printf '%s ' "${djis[@]##*/}")" >&2
  echo "  NINJAU (${#ninjas[@]}): $(printf '%s ' "${ninjas[@]##*/}")" >&2
  echo "Pairing is ambiguous — resolve manually before running." >&2
  exit 1
fi

echo "Folder: $DATE_DIR"
[[ $DRY_RUN -eq 1 ]] && echo "(dry run — nothing will move)"
echo

for ((i = 0; i < n; i++)); do
  folder=$(printf "%02d" $((i + 1)))
  dest="$DATE_DIR/$folder"
  printf "[%s] <- %s  +  %s\n" "$folder" "$(basename "${djis[i]}")" "$(basename "${ninjas[i]}")"
  if [[ $DRY_RUN -eq 0 ]]; then
    mkdir -p "$dest"
    mv -n "${djis[i]}"   "$dest/"
    mv -n "${ninjas[i]}" "$dest/"
  fi
done

echo
echo "Done. final*.mp4 and other files were left in place."
