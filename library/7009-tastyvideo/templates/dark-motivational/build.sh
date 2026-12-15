#!/bin/sh
# One-command build of the dark-motivational starter: events -> the shadow's voice -> score + beat + foley + voice + mix
# -> subtitles -> frames -> encode -> mux (-14 LUFS) -> poster + thumbnail.
# Run from anywhere in Git Bash / WSL / macOS / Linux:  sh build.sh
# Needs the skill's tools: `sh scripts/setup.sh core` and `sh scripts/setup.sh voice` (Kokoro + Whisper) once.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
TV=${TV:-$(cd "$HERE/../../scripts" && pwd)}      # the skill's scripts/ folder (set TV when the project lives elsewhere)
PY=${PY:-$TV/.venv/bin/python}; [ -x "$PY" ] || PY="$TV/.venv/Scripts/python.exe"
NAME=${NAME:-film}
export TV PYTHONIOENCODING=utf-8
cd "$TV"
node render/events.mjs "$HERE"
"$PY" "$HERE/voice.py"
"$PY" tts/asr_check.py "$HERE/voice/lines.json" "$HERE/voice/vill" --lang en --model small.en || echo "build.sh: some voice lines failed the speech check (see above): fix them before delivery"
"$PY" "$HERE/sound.py"
"$PY" "$HERE/cues.py"
"$PY" render/srt.py "$HERE/cues.json" "$HERE/$NAME.srt"
node render/video.mjs "$HERE" --fps 24 --workers 4 --out "$HERE/out/video.mp4"
sh render/mux.sh "$HERE/out/video.mp4" "$HERE/mix.wav" "$HERE/$NAME.mp4" 24 0
node render/still.mjs "$HERE" 16.5 --out "$HERE/out" --prefix poster_
ffmpeg -y -loglevel error -i "$HERE/out/poster_16.5.jpg" -q:v 2 "$HERE/poster.jpg"
node render/still.mjs "$HERE" 1 --q thumb=1 --out "$HERE/out" --prefix thumb_
ffmpeg -y -loglevel error -i "$HERE/out/thumb_1.jpg" -vf scale=1280:720 -q:v 2 "$HERE/thumbnail.jpg"
echo "built $NAME.mp4"
