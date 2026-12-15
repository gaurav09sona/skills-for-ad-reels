#!/usr/bin/env bash
set -euo pipefail

# Import one or more processed videos into Apple Photos (syncs to iCloud Photos automatically).
# Usage:
#   import_photos.sh [--album "Album Name"] <file1.mov> [file2.mov ...]

ALBUM=""
FILES=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --album)
      ALBUM="$2"
      shift 2
      ;;
    -h|--help)
      echo "Usage: $0 [--album \"Album Name\"] <file1.mov> [file2.mov ...]"
      exit 0
      ;;
    *)
      FILES+=("$1")
      shift
      ;;
  esac
done

if [[ ${#FILES[@]} -eq 0 ]]; then
  echo "Error: at least one video file is required." >&2
  exit 1
fi

for f in "${FILES[@]}"; do
  if [[ ! -f "$f" ]]; then
    echo "Error: file not found: $f" >&2
    exit 1
  fi
done

# Resolve absolute paths
ABS_FILES=()
for f in "${FILES[@]}"; do
  ABS_FILES+=("$(cd "$(dirname "$f")" && pwd)/$(basename "$f")")
done

osascript - "$ALBUM" "${ABS_FILES[@]}" << 'APPLESCRIPT'
on run argv
    set albumName to item 1 of argv
    set fileList to {}
    repeat with i from 2 to count of argv
        set end of fileList to POSIX file (item i of argv)
    end repeat

    tell application "Photos"
        activate
        if albumName is not "" then
            if exists album albumName then
                set targetAlbum to album albumName
            else
                set targetAlbum to make new album named albumName
            end if
            import fileList into targetAlbum skip check duplicates yes
        else
            import fileList skip check duplicates yes
        end if
    end tell
    if albumName is not "" then
        return "Imported " & (count of fileList) & " item(s) into album: " & albumName
    else
        return "Imported " & (count of fileList) & " item(s)"
    end if
end run
APPLESCRIPT

# Non-fatal post-import check: if macOS Photos paused iCloud upload for "Optimizing System Performance" / battery,
# click "现在同步 / Sync Now" -> "继续 / Continue" automatically so upload begins immediately.
osascript << 'RESUME_APPLESCRIPT' >/dev/null 2>&1 || true
delay 1.5
tell application "System Events"
    if not (exists process "Photos") then return
    tell process "Photos"
        if (count of windows) is 0 then return
        try
            set g to group 1 of scroll area 1 of splitter group 1 of window 1
            repeat with el in (UI elements of g)
                repeat with subEl in (UI elements of el)
                    if (role of subEl) is "AXLink" then
                        set lt to (title of subEl) as text
                        if lt is "现在同步" or lt is "Sync Now" or lt is "恢复" or lt is "Resume" then
                            perform action "AXPress" of subEl
                            delay 1.0
                            if (count of sheets of window 1) > 0 then
                                repeat with b in (buttons of sheet 1 of window 1)
                                    set bt to title of b
                                    if bt is "继续" or bt is "现在同步" or bt is "Continue" or bt is "Sync Now" or bt is "Resume" then
                                        perform action "AXPress" of b
                                        return
                                    end if
                                end repeat
                            end if
                            return
                        end if
                    end if
                end repeat
            end repeat
        end try
    end tell
end tell
RESUME_APPLESCRIPT
