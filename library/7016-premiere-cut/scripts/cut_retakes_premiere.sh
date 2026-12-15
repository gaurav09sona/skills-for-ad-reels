#!/usr/bin/env bash
# Silence removal + abandoned-take removal -> one Premiere timeline.
#
#   ./cut_retakes_premiere.sh <video> <utts.json> <takes.json> [margin] [threshold]
#
# The take ranges are handed to auto-editor as explicit --cut-out segments, so
# both kinds of cut are resolved in a single pass and the timeline ripples once.
# Writes <name>_final.xml next to the source, plus <name>_cuts.json describing
# every take cut for review.

set -euo pipefail

src="${1:?usage: cut_retakes_premiere.sh <video> <utts.json> <takes.json> [margin] [threshold]}"
utts="${2:?missing utts.json}"
takes="${3:?missing takes.json}"
margin="${4:-0.05s}"
threshold="${5:-4%}"

dir=$(cd "$(dirname "$src")" && pwd)
base=$(basename "${src%.*}")
# outputs go to $EDIT_OUT when set (your editing workspace), else next to the source
outdir="${EDIT_OUT:-$dir}"; mkdir -p "$outdir"
raw="$outdir/${base}_final.raw.xml"
out="$outdir/${base}_final.xml"
cuts="$outdir/${base}_cuts.json"

# Turn deleted utterance indices into merged time ranges.
python3 - "$utts" "$takes" "$cuts" <<'PY'
import json, sys
utts = {u["i"]: u for u in json.load(open(sys.argv[1]))}
groups = json.load(open(sys.argv[2])).get("groups", [])

PAD = 0.05
spans = []
for g in groups:
    idxs = sorted(i for i in g.get("delete", []) if i in utts)
    if not idxs:
        continue
    # split into consecutive runs so a group with a gap doesn't swallow the middle
    run = [idxs[0]]
    for i in idxs[1:]:
        if i == run[-1] + 1:
            run.append(i)
        else:
            spans.append((run, g)); run = [i]
    spans.append((run, g))

ranges = []
for run, g in spans:
    a = max(0.0, utts[run[0]]["start"] - PAD)
    b = utts[run[-1]]["end"] + PAD
    ranges.append({
        "start": round(a, 3), "end": round(b, 3),
        "text": " ".join(utts[i]["text"] for i in run),
        "reason": g.get("reason", ""),
        "kept": " ".join(utts[i]["text"] for i in g.get("keep", []) if i in utts),
    })

ranges.sort(key=lambda r: r["start"])
merged = []
for r in ranges:
    if merged and r["start"] <= merged[-1]["end"]:
        merged[-1]["end"] = max(merged[-1]["end"], r["end"])
        merged[-1]["text"] += " / " + r["text"]
    else:
        merged.append(dict(r))

json.dump(merged, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
removed = sum(r["end"] - r["start"] for r in merged)
print(f"{len(merged)} take cuts, {removed:.1f}s of retakes removed")
PY

# Build the --cut-out argument list. No mapfile here: macOS ships bash 3.2,
# where mapfile does not exist and the array would silently come out empty —
# which looks exactly like "this clip had no retakes".
# Each range needs its OWN --cut-out. auto-editor's variadic parse takes only the
# first value and reads the rest as input filenames ("Input file doesn't exist").
CUTARGS=()
while IFS= read -r line; do
  [ -n "$line" ] && CUTARGS+=(--cut-out "$line")
done < <(python3 -c "
import json
for r in json.load(open('$cuts')):
    print(f\"{r['start']}sec,{r['end']}sec\")
")

read -r cw ch rot < <(
  ffprobe -v error -select_streams v:0 \
    -show_entries stream=width,height:stream_side_data=rotation \
    -of default=nw=1:nk=1 "$src" | paste -sd' ' -
)
rot=${rot:-0}
case "${rot#-}" in
  90|270) res="${ch},${cw}" ;;
  *)      res="${cw},${ch}" ;;
esac

echo "cutting $base (margin $margin, threshold $threshold, $((${#CUTARGS[@]}/2)) take cuts) -> ${res/,/x}"

if [ "${#CUTARGS[@]}" -gt 0 ]; then
  auto-editor "$src" -e "audio:stream=0,threshold=$threshold" -m "$margin" \
    --smooth 0.1s,0.1s -res "$res" "${CUTARGS[@]}" \
    --export premiere -o "$raw" --progress none
else
  auto-editor "$src" -e "audio:stream=0,threshold=$threshold" -m "$margin" \
    --smooth 0.1s,0.1s -res "$res" \
    --export premiere -o "$raw" --progress none
fi

python3 - "$raw" "$out" "$base" <<'PY'
import sys, xml.etree.ElementTree as ET
src, dst, base = sys.argv[1], sys.argv[2], sys.argv[3]
tree = ET.parse(src); root = tree.getroot()
seq = root.find(".//sequence")
audio = seq.find("media/audio")
tracks = audio.findall("track")
for extra in tracks[1:]:
    audio.remove(extra)
name = seq.find("name")
if name is not None:
    name.text = f"{base} final"
vclips = sum(len(t.findall("clipitem")) for t in seq.findall("media/video/track"))
tb = int(seq.findtext(".//rate/timebase"))
print(f"kept 1 of {len(tracks)} audio tracks | {vclips} clips | "
      f"{int(seq.findtext('duration'))/tb/60:.2f} min")
tree.write(dst, encoding="UTF-8", xml_declaration=True)
PY

rm -f "$raw"
echo "-> $out"
