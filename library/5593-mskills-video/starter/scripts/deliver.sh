#!/bin/sh
# usage: sh scripts/deliver.sh out/raw.mp4 out/final.mp4 [--loop] [-- <check-storyboard args>]  — masters, runs check-mp4, edge-check, check-storyboard (with the args after --), arc-check, duck-check and the audio gates (--loop skips check-storyboard and arc-check), and writes the final only when every FAIL is waived in REVIEW.md
set -u
raw=$1; final=$2; shift 2; loop=""
if [ "${1:-}" = "--loop" ]; then loop=--loop; shift; fi
if [ "$#" -gt 0 ]; then
  [ "$1" = "--" ] || { echo "usage: sh scripts/deliver.sh out/raw.mp4 out/final.mp4 [--loop] [-- <check-storyboard args>]" >&2; exit 2; }
  shift
fi
for arg in "$@"; do
  case "$arg" in --json|--json=*) echo "deliver.sh: --json makes check-storyboard print data and run no checks; give deliver only check-storyboard's check args (--board, --pace, --one-take)" >&2; exit 2 ;; esac
done
here="$(cd "$(dirname "$0")" && pwd)"
tmp="${final%.mp4}.candidate.mp4"
mastered=$(sh "$here/master.sh" "$raw" "$tmp" 2>&1); rc=$?
printf '%s\n' "$mastered"
case "$rc" in 0|3) ;; *) exit 1 ;; esac
log="${final%.mp4}.checks.txt"
check() {
  name=$1; shift
  out=$("$@" 2>&1); rc=$?
  printf '%s\n' "$out"
  if [ "$rc" -ne 0 ] && ! printf '%s\n' "$out" | grep -q '^FAIL'; then echo "FAIL $name exited $rc without a verdict"; fi
  return 0
}
storyboard() { if command -v bun >/dev/null; then bun "$here/check-storyboard.ts" "$@"; else npx --yes tsx "$here/check-storyboard.ts" "$@" </dev/null; fi; }
{ printf '%s\n' "$mastered"
  check check-mp4 sh "$here/check-mp4.sh" "$tmp" $loop
  check edge-check sh "$here/edge-check.sh" "$tmp"
  board=""
  if [ -n "$loop" ]; then
    echo "skipped check-storyboard and arc-check: a loop has no arc, turn or end card (families/loop.md)"
  elif [ -f "$here/../src/storyboard.ts" ]; then
    board=$(check check-storyboard storyboard "$@"); printf '%s\n' "$board"
    printf '%s\n' "$board" | grep -qE '^(ok$|FAIL)' || echo "FAIL check-storyboard printed no verdict (ok or FAIL)"
  else
    echo "FAIL no src/storyboard.ts: deliver runs scripts/check-storyboard.ts on the film's plan"
  fi
  if [ -z "$loop" ] && [ -f out/music.wav ]; then
    window=$(printf '%s\n' "$board" | sed -n 's/^turn window \([0-9.]*\) \([0-9.]*\).*/\1 \2/p' | head -1)
    if [ -n "$window" ]; then check arc-check sh "$here/arc-check.sh" out/music.wav $window
    else echo "FAIL arc-check could not run: check-storyboard printed no turn window (mark the turn scene with turn: true)"; fi
  fi
  [ -f out/vo.wav ] && [ -f out/music.wav ] && check duck-check sh "$here/duck-check.sh" out/vo.wav out/music.wav
  [ -z "$loop" ] && [ ! -f out/vo.wav ] && echo "WARN no out/vo.wav stem: render the vo and music stems so duck-check runs"
  if [ -f out/vo.wav ] && [ ! -f out/music.wav ]; then
    if [ -n "$loop" ]; then echo "WARN no out/music.wav stem: render it so duck-check runs"
    else echo "WARN no out/music.wav stem: render it so duck-check and arc-check run"; fi
  fi
  if [ -z "$loop" ]; then
    if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$tmp" | grep -q .; then
      ffmpeg -nostats -i "$tmp" -af volumedetect -vn -f null - 2>&1 | awk '/max_volume/{seen=1; if ($5 < -40) print "FAIL the audio is silent (max " $5 " dB): no VO or music reached the mix"} END{if (!seen) print "FAIL could not measure the audio level"}'
    else
      echo "FAIL no audio track"
    fi
  fi
} > "$log" 2>&1
unwaived=0
waived() {
  [ -f REVIEW.md ] && key="$1" awk 'sub(/^WAIVE: */, "") { sub(/^FAIL /, ""); head = ENVIRON["key"] " — "; n = length(head)
    if (substr($0, 1, n) == head && substr($0, n + 1) ~ /[^[:space:]]/) found = 1 } END { exit !found }' REVIEW.md
}
grep '^FAIL' "$log" | while IFS= read -r line; do
  if waived "${line#FAIL }"; then echo "waived: $line"; else echo "BLOCKED: $line"; fi
done | tee "$log.verdict"
if grep -q '^BLOCKED' "$log.verdict"; then
  echo "not delivered: fix it, or add 'WAIVE: <the FAIL text> — <reason>' to REVIEW.md. Candidate kept at $tmp, checks in $log"
  exit 1
fi
mv "$tmp" "$final" && echo "delivered $final"
