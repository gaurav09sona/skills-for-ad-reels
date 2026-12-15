#!/usr/bin/env bash
# source_credit.sh — burn an internet-sourced still's provenance credit into a
# clip, looked up by the image's filename. The credit TEXT lives in one place (a
# credits file), never hand-typed per cue — and if the image has no entry, THE
# BUILD FAILS. That non-negotiable failure is the whole point: an uncredited
# internet-sourced still cannot reach the screen.
#
# This is the enforcement half of the source-credit convention; the display half
# is caption_overlay.sh's `credit` position (a reserved very-bottom-left strip
# that never collides with names or footnotes). See references/cue-format.md →
# "Source credits".
#
# Usage:
#   source_credit.sh IN_VIDEO IMAGE OUT [CREDITS_FILE] [FONT_SIZE]
#
# IN_VIDEO:     the clip to overlay the credit onto.
# IMAGE:        path to the source still. Only its BASENAME is used — that is the
#               lookup key into CREDITS_FILE (the file itself need not exist; for
#               a composite like a split-screen, pass one panel as the key).
# OUT:          output mp4.
# CREDITS_FILE: TSV of `basename<TAB>credit text`, one asset per line; blank
#               lines and `#` comments ignored. Default: assets/credits.tsv
#               (relative to the current directory), or $SOURCE_CREDITS_FILE.
# FONT_SIZE:    credit font px. Default 22, or $SRC_FONT_SIZE.
#
# Exits 1 (fails the build) when IMAGE's basename has no line in CREDITS_FILE,
# when the line is malformed, or when CREDITS_FILE is missing.

set -euo pipefail

usage() { sed -n '2,30p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
[[ $# -ge 3 ]] || usage

IN="$1"
IMAGE="$2"
OUT="$3"
CREDITS_FILE="${4:-${SOURCE_CREDITS_FILE:-assets/credits.tsv}}"
FONT_SIZE="${5:-${SRC_FONT_SIZE:-22}}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

[[ -f "$IN" ]] || { echo "source_credit: input video not found: $IN" >&2; exit 1; }
[[ -f "$CREDITS_FILE" ]] || {
  echo "source_credit: credits file not found: $CREDITS_FILE" >&2
  echo "  create it as TSV lines: <image-basename><TAB><credit text>" >&2
  exit 1
}

base="$(basename "$IMAGE")"

# Exact (non-regex) match on the first tab-separated field; credit = the rest.
line="$(awk -F'\t' -v k="$base" '$1==k{print; exit}' "$CREDITS_FILE")"
if [[ -z "$line" ]]; then
  echo "source_credit: no credit for '$base' in $CREDITS_FILE" >&2
  printf '  add a line:  %s\\t来源：… · <license>[ · 摄影 <author> · CC BY-SA X.X]\n' "$base" >&2
  echo "  (an uncredited internet-sourced still must not reach the screen)" >&2
  exit 1
fi
if [[ "$line" != *$'\t'* ]]; then
  echo "source_credit: malformed line for '$base' in $CREDITS_FILE (need a TAB)" >&2
  exit 1
fi
credit="${line#*$'\t'}"

# Font by script: CJK credits (来源：… image provenance) render in Songti with no
# italic; Latin/English credits (Chicago-style document citations) render in a
# serif — Times New Roman — with *asterisk*-wrapped titles italicised. Overridable
# via SRC_LATIN_FONT / SRC_LATIN_ITALIC_FONT; both fall back gracefully if absent.
has_cjk="$(python3 -c 'import sys,re; print(1 if re.search(r"[㐀-鿿＀-￯]", sys.argv[1]) else 0)' "$credit" 2>/dev/null || echo 0)"
LATIN_FONT="${SRC_LATIN_FONT:-/System/Library/Fonts/Supplemental/Times New Roman.ttf}"
LATIN_ITALIC_FONT="${SRC_LATIN_ITALIC_FONT:-/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf}"

if [[ "$has_cjk" == "0" ]]; then
  [[ -f "$LATIN_FONT" ]] && export CAPTION_FONT="$LATIN_FONT"
  [[ -f "$LATIN_ITALIC_FONT" ]] && export CAPTION_ITALIC_FONT="$LATIN_ITALIC_FONT"
fi

exec "$SCRIPT_DIR/caption_overlay.sh" "$IN" "$credit" "$OUT" credit 0.5 "$FONT_SIZE"
