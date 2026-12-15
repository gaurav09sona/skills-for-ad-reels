#!/usr/bin/env bash
# melt_env.sh — source this to expose the MLT/melt toolchain bundled inside Kdenlive.app.
#   source ~/.claude/skills/edit-kdenlive/melt_env.sh
# Then use "$MELT" to validate / preview-render generated .kdenlive files headlessly, e.g.
#   "$MELT" "Reel 02.kdenlive" -consumer xml >/tmp/rt.xml          # round-trip (must load clean)
#   "$MELT" "Reel 02.kdenlive" out=60 -consumer avformat:/tmp/f.png   # render a frame to eyeball
# No system MLT/ffmpeg is required — everything comes from the Kdenlive bundle.

KDENLIVE_APP="${KDENLIVE_APP:-/Applications/kdenlive.app}"
export DYLD_FALLBACK_LIBRARY_PATH="$KDENLIVE_APP/Contents/Frameworks:$KDENLIVE_APP/Contents/PlugIns/mlt${DYLD_FALLBACK_LIBRARY_PATH:+:$DYLD_FALLBACK_LIBRARY_PATH}"
export MLT_REPOSITORY="$KDENLIVE_APP/Contents/Resources/mlt"
export MLT_DATA="$KDENLIVE_APP/Contents/Resources/mlt"
export MLT_PROFILES_PATH="$KDENLIVE_APP/Contents/Resources/mlt/profiles"
export MELT="$KDENLIVE_APP/Contents/MacOS/melt"
export MELT_FFMPEG="$KDENLIVE_APP/Contents/MacOS/ffmpeg"
export MELT_FFPROBE="$KDENLIVE_APP/Contents/MacOS/ffprobe"
