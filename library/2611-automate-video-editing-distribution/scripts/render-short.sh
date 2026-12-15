#!/usr/bin/env bash

set -euo pipefail

if [[ $# -ne 4 ]]; then
  echo "Usage: render-short.sh <landscape.mp4> <captions.ass> <job-directory> <short-vertical.mp4>" >&2
  exit 64
fi

input_video=$1
input_ass=$2
job_directory=$3
output_video=$4

for command_name in ffmpeg ffprobe node; do
  if ! command -v "$command_name" >/dev/null 2>&1; then
    echo "Missing required command: $command_name" >&2
    exit 69
  fi
done

if [[ ! -f "$input_video" ]]; then
  echo "Input video does not exist: $input_video" >&2
  exit 66
fi
if [[ ! -f "$input_ass" ]]; then
  echo "ASS captions do not exist: $input_ass" >&2
  exit 66
fi
if [[ ! -d "$job_directory" ]]; then
  echo "Job directory does not exist: $job_directory" >&2
  exit 73
fi
if [[ -L "$output_video" ]]; then
  echo "Refusing symlink output: $output_video" >&2
  exit 73
fi
if [[ -e "$output_video" ]]; then
  echo "Refusing to overwrite existing output: $output_video" >&2
  exit 73
fi
if [[ ! -d "$(dirname "$output_video")" ]]; then
  echo "Output directory does not exist: $(dirname "$output_video")" >&2
  exit 73
fi
if ! node -e '
const fs = require("fs");
const path = require("path");
const [jobDirectory, output] = process.argv.slice(1);
if (!path.isAbsolute(jobDirectory) || !path.isAbsolute(output)) process.exit(1);
const lexicalJobDirectory = path.resolve(jobDirectory);
const canonicalJobDirectory = fs.realpathSync(lexicalJobDirectory);
const lexicalOutput = path.resolve(output);
if (lexicalJobDirectory !== canonicalJobDirectory) process.exit(1);
if (path.dirname(lexicalOutput) !== canonicalJobDirectory) process.exit(1);
if (fs.realpathSync(path.dirname(lexicalOutput)) !== canonicalJobDirectory) process.exit(1);
' "$job_directory" "$output_video"; then
  echo "Output must be an absolute direct child of the canonical job directory; symlinked paths are refused." >&2
  exit 73
fi

input_audio_index=$(ffprobe -v error -select_streams a:0 -show_entries stream=index -of csv=p=0 "$input_video")
if [[ -z "$input_audio_index" ]]; then
  echo "Input video has no audio stream." >&2
  exit 65
fi

render_tmp_dir=$(mktemp -d /tmp/render-short.XXXXXX)
trap 'rm -rf "$render_tmp_dir"' EXIT
cp "$input_ass" "$render_tmp_dir/captions.ass"

video_filter="[0:v:0]split=2[background][foreground];\
[background]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,boxblur=luma_radius=30:luma_power=1:chroma_radius=15:chroma_power=1[blurred_background];\
[foreground]scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos[foreground_fit];\
[blurred_background][foreground_fit]overlay=(W-w)/2:(H-h)/2,setsar=1,subtitles=${render_tmp_dir}/captions.ass[video]"

ffmpeg -hide_banner -loglevel warning -n \
  -i "$input_video" \
  -filter_complex "$video_filter" \
  -map "[video]" -map 0:a:0 \
  -c:v libx264 -preset medium -crf 18 -profile:v high -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart \
  "$output_video"

width=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$output_video")
height=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$output_video")
video_codec=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$output_video")
audio_codec=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$output_video")
pixel_format=$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 "$output_video")
duration=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$output_video")

if [[ "$width" != "1080" || "$height" != "1920" ]]; then
  echo "Unexpected output dimensions: ${width}x${height}" >&2
  exit 65
fi
if [[ "$video_codec" != "h264" || "$audio_codec" != "aac" || "$pixel_format" != "yuv420p" ]]; then
  echo "Unexpected codecs: video=$video_codec audio=$audio_codec pixel_format=$pixel_format" >&2
  exit 65
fi

node -e '
const [output, width, height, videoCodec, audioCodec, pixelFormat, durationSeconds] = process.argv.slice(1);
process.stdout.write(`${JSON.stringify({
  output,
  width: Number(width),
  height: Number(height),
  videoCodec,
  audioCodec,
  pixelFormat,
  durationSeconds: Number(durationSeconds),
})}\n`);
' "$output_video" "$width" "$height" "$video_codec" "$audio_codec" "$pixel_format" "$duration"
