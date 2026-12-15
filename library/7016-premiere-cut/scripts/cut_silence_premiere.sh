#!/usr/bin/env bash
# Cut silence out of a clip and hand Premiere a ready-made timeline (FCP7 XML).
#
#   ./cut_silence_premiere.sh <video> [margin] [threshold]
#
#   margin     padding left either side of speech. Smaller = tighter.
#              0.05s is tight, 0.1s natural, 0.2s is auto-editor's default. (default 0.05s)
#   threshold  how loud counts as speech. 4% is default; raise to 6-8% if
#              room tone is being kept, lower to 2-3% if quiet words get cut.
#
# Writes <name>_cut.xml next to the source. Import it in Premiere:
#   File > Import, pick the .xml, a new sequence appears with every gap gone.
#
# Notes baked in from the first real run:
#  - iPhone .mov files carry an apple_apac spatial-audio stream that auto-editor
#    cannot decode ("Error! Decoder not found"). -e audio:stream=0 pins it to the
#    normal stereo track and sidesteps that.
#  - auto-editor emits one timeline audio track per source audio track, so an
#    iPhone clip lands as 4. We strip everything past track 1.

set -euo pipefail

src="${1:?usage: cut_silence_premiere.sh <video> [margin] [threshold]}"
margin="${2:-0.05s}"
threshold="${3:-4%}"

[ -f "$src" ] || { echo "no such file: $src" >&2; exit 1; }
command -v auto-editor >/dev/null || { echo "auto-editor missing: brew install auto-editor" >&2; exit 1; }

dir=$(cd "$(dirname "$src")" && pwd)
base=$(basename "${src%.*}")
# outputs go to $EDIT_OUT when set (your editing workspace), else next to the source
outdir="${EDIT_OUT:-$dir}"; mkdir -p "$outdir"
raw="$outdir/${base}_cut.raw.xml"
out="$outdir/${base}_cut.xml"

# Phone clips are stored landscape with a rotation flag, and auto-editor reads the
# raw dimensions and ignores it — you get a 3840x2160 sequence for portrait footage
# and the picture arrives pillarboxed. Work out the DISPLAY size and pin it.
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
echo "source ${cw}x${ch} rotation ${rot} -> sequence ${res/,/x}"

echo "cutting $base  (margin $margin, threshold $threshold)"
auto-editor "$src" \
  -e "audio:stream=0,threshold=$threshold" \
  -m "$margin" \
  --smooth 0.1s,0.1s \
  -res "$res" \
  --export premiere \
  -o "$raw" \
  --progress none

python3 - "$raw" "$out" "$base" <<'PY'
import sys, xml.etree.ElementTree as ET
src, dst, base = sys.argv[1], sys.argv[2], sys.argv[3]
tree = ET.parse(src); root = tree.getroot()

# NB: <audio> also appears inside every <file> definition, so ".//audio" finds
# the wrong node. Go through the sequence.
seq = root.find(".//sequence")
if seq is None:
    sys.exit("no <sequence> in the exported xml")

audio = seq.find("media/audio")
if audio is None:
    sys.exit("no sequence audio in the exported xml")

tracks = audio.findall("track")
if not tracks:
    sys.exit("sequence has no audio tracks")
for extra in tracks[1:]:
    audio.remove(extra)

# every export is called "Auto-Editor Media Group", so a batch lands as N
# identically named sequences in the project panel. Name it after the clip.
name = seq.find("name")
if name is not None:
    name.text = f"{base} cut"

vclips = sum(len(t.findall("clipitem")) for t in seq.findall("media/video/track"))
aclips = sum(len(t.findall("clipitem")) for t in audio.findall("track"))
print(f"kept 1 of {len(tracks)} audio tracks | {vclips} video clips, {aclips} audio clips")
tree.write(dst, encoding="UTF-8", xml_declaration=True)
PY

rm -f "$raw"
echo "-> $out"
echo "   Premiere: File > Import, choose that .xml"
