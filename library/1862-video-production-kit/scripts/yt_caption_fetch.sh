#!/usr/bin/env bash
# yt_caption_fetch.sh — fetch a YouTube video's auto-captions as SRT,
# preserving the upstream source for traceability.
#
# When archive footage on YouTube has no human-made captions but does have
# YouTube's auto-generated ones, those captions are the cheapest accurate
# transcription you can get of the narrator's words. Fetch them with this,
# then translate to your target language to produce the on-screen subtitle.
#
# Save the upstream .srt under assets/subtitles/_source/ so future-you can
# verify what the translation was based on.
#
# Usage:
#   yt_caption_fetch.sh YOUTUBE_URL OUTPUT_SRT [LANG]
#
# LANG: caption language code (default `en-orig`, YouTube's "original audio
#       language" auto-track). For human-uploaded captions try `en`. List
#       what's available for a video with:  yt-dlp --list-subs URL
#
# Examples:
#   yt_caption_fetch.sh "https://www.youtube.com/watch?v=ID" assets/subtitles/_source/source.srt
#   yt_caption_fetch.sh "https://...?v=ID" out.srt zh-Hans
#
# Requires: yt-dlp (install via brew install yt-dlp or pip install yt-dlp).

set -euo pipefail

usage() {
  sed -n '2,21p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 2 ]] || usage

URL="$1"
OUTPUT="$2"
LANG="${3:-en-orig}"

command -v yt-dlp >/dev/null 2>&1 || {
  echo "yt_caption_fetch: yt-dlp not installed. brew install yt-dlp" >&2
  exit 1
}

OUTDIR="$(dirname "$OUTPUT")"
STEM="$(basename "${OUTPUT%.*}")"
mkdir -p "$OUTDIR"

# yt-dlp writes to <template>.<lang>.<ext>; capture into a known location and
# then move to the requested OUTPUT path.
TMP_TEMPLATE="$OUTDIR/.${STEM}.yt"
yt-dlp --skip-download --write-auto-sub \
  --sub-lang "$LANG" --sub-format srt \
  -o "${TMP_TEMPLATE}.%(ext)s" "$URL" >&2

# yt-dlp writes the actual file to ${TMP_TEMPLATE}.${LANG}.srt
SRC="${TMP_TEMPLATE}.${LANG}.srt"
if [[ ! -f "$SRC" ]]; then
  echo "yt_caption_fetch: yt-dlp did not produce $SRC" >&2
  echo "  (this video may not have auto-captions in lang=$LANG; try yt-dlp --list-subs '$URL')" >&2
  exit 1
fi

mv "$SRC" "$OUTPUT"
echo "yt_caption_fetch: $OUTPUT" >&2
