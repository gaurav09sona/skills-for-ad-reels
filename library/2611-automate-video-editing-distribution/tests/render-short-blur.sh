#!/usr/bin/env bash

set -euo pipefail

skill_dir=$(cd "$(dirname "$0")/.." && pwd)
test_dir=$(mktemp -d "${TMPDIR:-/tmp}/render-short-blur-test.XXXXXX")
test_dir=$(node -e 'process.stdout.write(require("fs").realpathSync(process.argv[1]))' "$test_dir")
trap 'rm -rf "$test_dir"' EXIT
job_dir="$test_dir/job"
mkdir -p "$job_dir"

ffmpeg -hide_banner -loglevel error \
  -f lavfi -i "testsrc2=size=640x360:rate=30:duration=1" \
  -f lavfi -i "sine=frequency=440:sample_rate=48000:duration=1" \
  -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac \
  "$test_dir/source.mp4"

printf '%s\n' \
  '[Script Info]' \
  'ScriptType: v4.00+' \
  'PlayResX: 1080' \
  'PlayResY: 1920' \
  '' \
  '[V4+ Styles]' \
  'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding' \
  'Style: Default,Arial,96,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,6,0,2,60,60,290,1' \
  '' \
  '[Events]' \
  'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text' \
  'Dialogue: 0,0:00:00.00,0:00:01.00,Default,,0,0,0,,Blur test' \
  >"$test_dir/captions.ass"

unsafe_tmp_dir="$test_dir/tmp:with-colon"
mkdir -p "$unsafe_tmp_dir"

symlink_target="$test_dir/symlink-target.mp4"
symlink_output="$job_dir/dangling-output.mp4"
ln -s "$symlink_target" "$symlink_output"
if TMPDIR="$unsafe_tmp_dir" "$skill_dir/scripts/render-short.sh" \
  "$test_dir/source.mp4" \
  "$test_dir/captions.ass" \
  "$job_dir" \
  "$symlink_output" \
  >/dev/null 2>&1; then
  echo "Expected a dangling output symlink to be rejected." >&2
  exit 1
fi
if [[ -e "$symlink_target" ]]; then
  echo "Renderer followed a dangling output symlink." >&2
  exit 1
fi

outside_dir="$test_dir/outside"
mkdir -p "$outside_dir"
ln -s "$outside_dir" "$job_dir/rendered"
if TMPDIR="$unsafe_tmp_dir" "$skill_dir/scripts/render-short.sh" \
  "$test_dir/source.mp4" \
  "$test_dir/captions.ass" \
  "$job_dir" \
  "$job_dir/rendered/short-01-final.mp4" \
  >/dev/null 2>&1; then
  echo "Expected a symlinked output parent to be rejected." >&2
  exit 1
fi
if [[ -e "$outside_dir/short-01-final.mp4" ]]; then
  echo "Renderer escaped the canonical job directory through a parent symlink." >&2
  exit 1
fi

output_path="$job_dir/output\"quoted.mp4"
render_json=$(TMPDIR="$unsafe_tmp_dir" "$skill_dir/scripts/render-short.sh" \
  "$test_dir/source.mp4" \
  "$test_dir/captions.ass" \
  "$job_dir" \
  "$output_path")
node -e '
const value = JSON.parse(process.argv[1]);
if (value.output !== process.argv[2]) process.exit(1);
' "$render_json" "$output_path"

read -r red green blue < <(
  ffmpeg -hide_banner -loglevel error \
    -ss 0.5 -i "$output_path" \
    -vf 'crop=1:1:40:100,format=rgb24' \
    -frames:v 1 -f rawvideo - | od -An -tu1 -N3
)

if (( red + green + blue <= 30 )); then
  echo "Expected a blurred duplicate background; sampled RGB was ${red},${green},${blue}." >&2
  exit 1
fi

read -r transition_red transition_green transition_blue < <(
  ffmpeg -hide_banner -loglevel error \
    -ss 0.5 -i "$output_path" \
    -vf 'crop=2:2:540:100,scale=1:1:flags=neighbor,format=rgb24' \
    -frames:v 1 -f rawvideo - | od -An -tu1 -N3
)

transition_max=$(( transition_red > transition_green ? transition_red : transition_green ))
transition_max=$(( transition_max > transition_blue ? transition_max : transition_blue ))
transition_min=$(( transition_red < transition_green ? transition_red : transition_green ))
transition_min=$(( transition_min < transition_blue ? transition_min : transition_blue ))

if (( transition_min < 40 || transition_max - transition_min > 60 )); then
  echo "Expected a blurred color transition; sampled RGB was ${transition_red},${transition_green},${transition_blue}." >&2
  exit 1
fi

printf 'blurred background RGB=%s,%s,%s transition=%s,%s,%s\n' \
  "$red" "$green" "$blue" "$transition_red" "$transition_green" "$transition_blue"
