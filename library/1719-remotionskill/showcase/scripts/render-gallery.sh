#!/usr/bin/env bash
# Render full gallery — showcase-worthy bar
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="../website/gallery"
TMP="${TMPDIR:-/tmp}/remotionskill-gallery"
mkdir -p "$OUT" "$TMP"

render() {
  local comp="$1" file="$2"
  local tmp="$TMP/$file"
  echo "▶ Rendering $comp → $file"
  npx remotion render "$comp" "$tmp" --timeout=300000
  mv -f "$tmp" "$OUT/$file"
}

render LaunchTrailer launch-trailer.mp4
render LiveKitFilm livekit.mp4
render RorkFilm rork.mp4
render AnaraFilm anara.mp4
render SyncLabsFilm sync-labs.mp4
render YCCohortFilm yc-summer-2027.mp4
render OuraFilm oura.mp4
render BlanketXAFilm blanketxa.mp4

echo "✓ Gallery rendered to $OUT"
ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 "$OUT/launch-trailer.mp4" | head -1
