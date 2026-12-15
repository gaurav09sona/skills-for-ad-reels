#!/bin/sh
set -eu
measure() {
  total=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" 2>/dev/null) || total=""
  case "$total" in ""|*[!0-9.]*) return 1;; esac
  log=$(ffmpeg -nostats -i "$1" -af silencedetect=n=-40dB:d=0.25 -f null - 2>&1) || true
  lead=$(printf '%s\n' "$log" | awk '/silence_start: 0($|\.0)/{f=1} f&&/silence_end/{printf "%.3f", $5; exit}')
  lead=${lead:-0}
  tail_start=$(printf '%s\n' "$log" | awk -v t="$total" '/silence_start/{s=$5} /silence_end/{e=$5} END{if (s>e || e>=t-0.05) print s}')
  tail_start=${tail_start:-$total}
  speech=$(awk -v l="$lead" -v s="$tail_start" 'BEGIN{printf "%.2f", s-l}')
}
silent() { awk -v s="$speech" 'BEGIN { exit !(s <= 0) }'; }
if [ "${1:-}" = "--json" ]; then
  shift
  empty="nothing went to stdout, so the file it was redirected to (src/vo.json) is now empty: fix the takes and rerun sh scripts/vo-check.sh --json public/vo/*.wav > src/vo.json"
  json="{"; sep=""
  for f in "$@"; do
    measure "$f" || { echo "vo-check: no duration for $f (missing or unreadable take); $empty" >&2; exit 1; }
    id=$(basename "$f"); id=$(printf '%s' "${id%.[wW][aA][vV]}" | sed 's/[\\"]/\\&/g')
    case "$f" in *.wav) ;; *) echo "vo-check: WARN $f: the film loads public/vo/<scene id>.wav, so rename the take to end in .wav" >&2 ;; esac
    if silent; then
      echo "vo-check: WARN $f no speech found (silent or under -40 dB): its captions spread over the whole file; record the take again" >&2
      take="{\"seconds\": $total}"
    else
      take="{\"seconds\": $total, \"lead\": $lead, \"speech\": $speech}"
    fi
    json="$json$sep
  \"$id\": $take"
    sep=","
  done
  [ -n "$sep" ] || { echo "vo-check: no takes given; $empty" >&2; exit 1; }
  printf '%s\n}\n' "$json"
  exit 0
fi
for f in "$@"; do
  measure "$f" || { echo "FAIL no duration for $f (missing or unreadable take)"; exit 1; }
  if silent; then echo "WARN $f no speech found (silent or under -40 dB): record the take again"; continue; fi
  gaps=$(printf '%s\n' "$log" | awk -v l="$lead" -v s="$tail_start" '/silence_start/{a=$5} /silence_end/{if (a > l + 0.05 && $5 < s - 0.05 && $5 - a > 0.7) printf " %.1fs@%.1f", $5 - a, a}')
  [ -n "$gaps" ] && echo "WARN $f pause over 0.7 s inside the take:$gaps (split the sentence into its own file or rewrite)"
  txt="${f%.wav}.txt"; wps=""
  [ -f "$txt" ] && wps=$(awk -v s="$speech" '{n+=NF} END{if (s>0 && n>=8) printf "\t%.2f words/s", n/s; else if (s>0) printf "\t%d words: too short to judge words/s, listen instead", n}' "$txt")
  printf '%s\tfile %.2fs\tspeech %ss\tlead %ss%s\n' "$f" "$total" "$speech" "$lead" "$wps"
done
echo "words/s = words in the line / speech; over 2.9 rushed, under 2.1 slow: rewrite the line, never speed up the audio"
echo "write the durations the film plays: sh scripts/vo-check.sh --json public/vo/*.wav > src/vo.json"
