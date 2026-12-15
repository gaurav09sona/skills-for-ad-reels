#!/usr/bin/env bash
# qa_scan.sh <video> [out_dir] [clock.json]
#
# One decode pass over a finished render: blackdetect, freezedetect (holds over FREEZE_MIN seconds), silencedetect
# and an EBU R128 loudness summary, plus 2 fps frames that become labelled contact sheets (10 seconds a sheet).
# With a clock.json (build.mjs writes one) it also makes one strip per cut: 8 frames from 0.2s before each scene
# change to 0.27s after it, so you can see every transition land.
# Prints a verdict table and writes it to <out_dir>/qa.txt.
#
#   bash tools/qa_scan.sh renders/draft.mp4                  (out_dir defaults to qa/<video name>/)
#   bash tools/qa_scan.sh renders/final.mp4 qa/final clock.json
#
# Tunables (environment): LUFS_TARGET (-14), LUFS_TOL (1.0), TP_MAX (-1.0), FREEZE_MIN (1.2), BLACK_WARN (0.5),
#                         SILENCE_DB (-50), SILENCE_MIN (1.0)
# Verdicts: FAIL = broken (no video, mostly black, mostly frozen, all silent when it should have sound).
#           WARN = look at it (a black run, a hold, a silence, loudness off target). Exit code 1 only on a FAIL.
# Drafts are not loudness-normalised: a loudness WARN on a draft is expected; only the loudness.sh master counts.
# Needs: bash, ffmpeg, ffprobe, awk, node (Windows: run it in Git Bash or WSL).
set -uo pipefail

V="${1:?usage: qa_scan.sh <video> [out_dir] [clock.json]}"
[ -f "$V" ] || { echo "no such file: $V" >&2; exit 2; }
HERE="$(cd "$(dirname "$0")" && pwd)"
base="$(basename "${V%.*}")"
OUT="${2:-qa/${base}}"
CLOCK="${3:-}"
mkdir -p "$OUT"
FR="$OUT/.frames"; rm -rf "$FR"; mkdir -p "$FR"
rm -f "$OUT"/sheet_*.jpg "$OUT"/cuts_*.jpg

LUFS_TARGET="${LUFS_TARGET:--14}"; LUFS_TOL="${LUFS_TOL:-1.0}"; TP_MAX="${TP_MAX:--1.0}"
FREEZE_MIN="${FREEZE_MIN:-1.2}"; BLACK_WARN="${BLACK_WARN:-0.5}"; SILENCE_DB="${SILENCE_DB:--50}"; SILENCE_MIN="${SILENCE_MIN:-1.0}"

probe() { ffprobe -v error -select_streams "$1" -show_entries "stream=$2" -of csv=p=0 "$V" | head -1 | tr -d '\r'; }
W="$(probe v:0 width)"; H="$(probe v:0 height)"; FPS="$(probe v:0 r_frame_rate)"
VDUR="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V" | tr -d '\r')"
ADUR="$(probe a:0 duration)"
[ -n "$W" ] || { echo "FAIL: no video stream in $V" >&2; exit 1; }
if [ "$W" -ge "$H" ]; then TW=384; else TW=216; fi

VF="[0:v]split=2[v1][v2];[v1]blackdetect=d=0.1:pix_th=0.10:pic_th=0.995,freezedetect=n=-60dB:d=${FREEZE_MIN}[vd];[v2]fps=2:round=up,scale=${TW}:-2[vt]"
if [ -n "$ADUR" ]; then
  FC="${VF};[0:a]silencedetect=noise=${SILENCE_DB}dB:d=${SILENCE_MIN},ebur128=peak=true:framelog=quiet[ad]"
  MAPS=(-map "[vd]" -map "[ad]")
else
  FC="$VF"; MAPS=(-map "[vd]")
fi
ffmpeg -hide_banner -nostats -i "$V" -filter_complex "$FC" "${MAPS[@]}" -f null - -map "[vt]" -q:v 3 -y "$FR/f_%05d.jpg" 2> "$OUT/ffmpeg.log"
RC=$?

LOG="$OUT/ffmpeg.log"
ROWS="$OUT/.rows"; : > "$ROWS"
row() { printf '%s\t%s\t%s\n' "$1" "$2" "$3" >> "$ROWS"; }
[ "$RC" -eq 0 ] || row decode FAIL "ffmpeg exited $RC, see $LOG"

# spans of start/end pairs from the log, as "a b" lines (an open span runs to the end)
spans() { awk -v s="$1" -v e="$2" -v end="$VDUR" '
  { for (i = 1; i <= NF; i++) { f = $i; sub(/:$/, "", f);
      if (f == s || index($i, s ":") == 1) { v = (index($i, ":") < length($i)) ? substr($i, index($i, ":") + 1) : $(i + 1); open = v + 0; has = 1 }
      if ((f == e || index($i, e ":") == 1) && has) { v = (index($i, ":") < length($i)) ? substr($i, index($i, ":") + 1) : $(i + 1); printf "%.2f %.2f\n", open, v + 0; has = 0 } } }
  END { if (has) printf "%.2f %.2f\n", open, end }' "$LOG"; }
fmt() { awk '{ printf "%s%.2f-%.2f (%.2fs)", (NR > 1 ? ", " : ""), $1, $2, $2 - $1 } END { if (NR == 0) printf "" }'; }
sumspan() { awk '{ t += $2 - $1 } END { printf "%.2f", t + 0 }'; }

if [ -n "$ADUR" ]; then
  gap=$(awk -v a="$VDUR" -v b="$ADUR" 'BEGIN { d = a - b; if (d < 0) d = -d; printf "%.2f", d }')
  if awk -v g="$gap" 'BEGIN { exit !(g > 0.25) }'; then row streams WARN "video ${VDUR}s, audio ${ADUR}s (differ by ${gap}s)"; else row streams PASS "video ${VDUR}s, audio ${ADUR}s"; fi
else
  row streams WARN "video ${VDUR}s, NO AUDIO STREAM (fine only if the film is silent on purpose)"
fi

BLK="$(spans black_start black_end)"; BT=$(printf '%s\n' "$BLK" | grep . | sumspan)
LONGB="$(printf '%s\n' "$BLK" | grep . | awk -v m="$BLACK_WARN" '$2 - $1 >= m')"
if awk -v t="$BT" -v d="$VDUR" 'BEGIN { exit !(t >= 0.25 * d) }'; then row black FAIL "${BT}s of ${VDUR}s is black: a blank render? $(printf '%s\n' "$LONGB" | grep . | head -6 | fmt)"
elif [ -n "$LONGB" ]; then row black WARN "run(s) of ${BLACK_WARN}s or more, check each is intended: $(printf '%s\n' "$LONGB" | head -8 | fmt)"
else row black PASS "no black run of ${BLACK_WARN}s or more"; fi

FRZ="$(spans lavfi.freezedetect.freeze_start lavfi.freezedetect.freeze_end)"; FT=$(printf '%s\n' "$FRZ" | grep . | sumspan)
if awk -v t="$FT" -v d="$VDUR" 'BEGIN { exit !(t >= 0.5 * d) }'; then row freeze FAIL "${FT}s of ${VDUR}s frozen: a stuck render? $(printf '%s\n' "$FRZ" | grep . | head -6 | fmt)"
elif [ -n "$(printf '%s' "$FRZ" | tr -d '[:space:]')" ]; then row freeze WARN "hold(s) over ${FREEZE_MIN}s (a hold must be a designed rest): $(printf '%s\n' "$FRZ" | grep . | head -8 | fmt)"
else row freeze PASS "no hold over ${FREEZE_MIN}s"; fi

if [ -n "$ADUR" ]; then
  SIL="$(spans silence_start silence_end | awk -v e="$ADUR" '!($2 >= e - 0.05 && $2 - $1 < 2.0)')"; ST=$(printf '%s\n' "$SIL" | grep . | sumspan)
  if awk -v t="$ST" -v d="$ADUR" 'BEGIN { exit !(t >= 0.9 * d) }'; then row silence FAIL "${ST}s of ${ADUR}s under ${SILENCE_DB} dB: the audio is missing"
  elif [ -n "$(printf '%s' "$SIL" | tr -d '[:space:]')" ]; then row silence WARN "gap(s) under ${SILENCE_DB} dB for ${SILENCE_MIN}s+: $(printf '%s\n' "$SIL" | grep . | head -8 | fmt)"
  else row silence PASS "no gap under ${SILENCE_DB} dB for ${SILENCE_MIN}s or more"; fi
  SUMM="$(awk '/Summary:/{f=1} f' "$LOG")"
  I=$(printf '%s\n' "$SUMM" | awk '/^ *I:/{print $2; exit}'); LRA=$(printf '%s\n' "$SUMM" | awk '/^ *LRA:/{print $2; exit}'); TP=$(printf '%s\n' "$SUMM" | awk '/^ *Peak:/{print $2; exit}')
  if [ -n "$I" ]; then
    BAD=$(awk -v i="$I" -v t="$LUFS_TARGET" -v tol="$LUFS_TOL" -v tp="$TP" -v tm="$TP_MAX" 'BEGIN { d = i - t; s = "";
      if (d > tol || d < -tol) s = sprintf("%+.1f LU off target", d); if (tp != "" && tp + 0 > tm) s = s (s ? ", " : "") "true peak over " tm; print s }')
    if [ -n "$BAD" ]; then row loudness WARN "I ${I} LUFS (target ${LUFS_TARGET}), LRA ${LRA} LU, TP ${TP} dBTP; ${BAD}: run tools/loudness.sh on the final"
    else row loudness PASS "I ${I} LUFS (target ${LUFS_TARGET}), LRA ${LRA} LU, TP ${TP} dBTP"; fi
  else row loudness WARN "no loudness summary in the log"; fi
fi

# contact sheets: 20 frames (10 s at 2 fps) a sheet, labelled by Chrome (tools/sheets.mjs); unlabelled tiles if no Chrome
NF=$(ls "$FR" | wc -l | tr -d ' ')
if [ "$NF" -gt 0 ]; then
  if node "$HERE/sheets.mjs" "$FR" "$OUT" --fps 2 --per 20 --prefix sheet > "$OUT/.sheets.log" 2>&1; then
    row sheets INFO "$(ls "$OUT"/sheet_*.jpg | wc -l | tr -d ' ') labelled sheet(s), ${NF} frames at 2 fps, in $OUT"
  else
    if [ "$W" -ge "$H" ]; then TL=5x4; else TL=10x2; fi
    ffmpeg -hide_banner -loglevel error -y -framerate 2 -i "$FR/f_%05d.jpg" -vf "tile=${TL}:padding=4:color=white" -q:v 3 "$OUT/sheet_%03d.jpg"
    row sheets INFO "$(ls "$OUT"/sheet_*.jpg 2>/dev/null | wc -l | tr -d ' ') unlabelled sheet(s) (no Chrome for labels): tile k of sheet n is (n-1) x 10 + k x 0.5 seconds"
  fi
else row sheets FAIL "no frames extracted"; fi

# cut strips from clock.json: 8 frames around every scene change
if [ -n "$CLOCK" ] && [ -f "$CLOCK" ]; then
  CUTS=$(node -e 'const c=require(require("path").resolve(process.argv[1])); console.log(c.scenes.slice(1).map(s=>s.start+":"+s.n+":"+s.in).join(" "))' -- "$CLOCK")
  SD="$OUT/.cuts"; rm -rf "$SD"; mkdir -p "$SD"; : > "$SD/labels.txt"; k=0
  for c in $CUTS; do
    t="${c%%:*}"; rest="${c#*:}"; n="${rest%%:*}"; kind="${rest#*:}"
    for d in -0.2 -0.1 -0.033 0 0.033 0.1 0.17 0.27; do
      # frame-exact: the frame at or after t + d, sought a quarter frame early so rounding never skips it
      ts=$(awk -v t="$t" -v d="$d" -v r="$FPS" 'BEGIN { split(r, q, "/"); f = q[1] / (q[2] ? q[2] : 1); n = int((t + d) * f + 0.5); if (n < 0) n = 0; x = (n - 0.25) / f; if (x < 0) x = 0; printf "%.4f", x }')
      k=$((k + 1)); f=$(printf '%s/c_%05d.jpg' "$SD" "$k")
      ffmpeg -hide_banner -loglevel error -y -ss "$ts" -i "$V" -frames:v 1 -vf "scale=${TW}:-2" -q:v 3 "$f"
      printf '%s\n' "scene ${n} ${kind} ${d}s" >> "$SD/labels.txt"
    done
  done
  node -e 'const fs=require("fs");fs.writeFileSync(process.argv[2],JSON.stringify(fs.readFileSync(process.argv[1],"utf8").trim().split("\n")))' -- "$SD/labels.txt" "$SD/labels.json"
  if node "$HERE/sheets.mjs" "$SD" "$OUT" --per 24 --prefix cuts --labels "$SD/labels.json" > /dev/null 2>&1; then
    row cuts INFO "$(ls "$OUT"/cuts_*.jpg | wc -l | tr -d ' ') strip sheet(s): every scene change from -0.2s to +0.27s"
  else row cuts WARN "could not label the cut strips (no Chrome); frames are in $SD"; fi
  rm -f "$SD"/c_*.jpg 2>/dev/null
fi
rm -rf "$FR"

OVERALL=$(awk -F'\t' 'BEGIN { o = 0 } $2 == "WARN" && o < 1 { o = 1 } $2 == "FAIL" { o = 2 } END { print (o == 2 ? "FAIL" : o == 1 ? "WARN" : "PASS") }' "$ROWS")
{
  echo "QA  $(basename "$V")  (${W}x${H}, ${FPS} fps, ${VDUR}s)"
  printf '%-10s%-9s%s\n' check verdict detail
  awk -F'\t' '{ printf "%-10s%-9s%s\n", $1, $2, $3 }' "$ROWS"
  printf '%-10s%s\n' overall "$OVERALL"
} | tee "$OUT/qa.txt"
rm -f "$ROWS"
[ "$OVERALL" = "FAIL" ] && exit 1
exit 0
