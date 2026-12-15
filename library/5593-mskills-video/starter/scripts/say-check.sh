#!/bin/sh
set -eu
if [ $# -lt 2 ]; then
  echo "usage: sh scripts/say-check.sh <brand term> <spoken form 1> [spoken form 2] ..."
  echo "env: WHISPER_MODEL (required: path to a whisper.cpp ggml model, e.g. ggml-large-v3-turbo-q8_0.bin), KOKORO_PY (python with kokoro, default python3), KOKORO_VOICE (default af_heart; its first letter is the Kokoro language code)"
  exit 2
fi
term="$1"; shift
py="${KOKORO_PY:-python3}"
voice="${KOKORO_VOICE:-af_heart}"
model="${WHISPER_MODEL:-}"
if [ ! -f "$model" ]; then
  echo "FAIL no whisper model at '${model:-WHISPER_MODEL unset}': set WHISPER_MODEL to a whisper.cpp ggml model file"
  exit 2
fi
dir="$(mktemp -d)"
trap 'rm -rf "$dir"' EXIT
engine=say
if "$py" -c "import kokoro, soundfile" 2>/dev/null; then engine=kokoro; fi
echo "term: $term  (tts: $engine, whisper: $(basename "$model"))"
i=0
for form in "$@"; do
  i=$((i + 1))
  line="Welcome to $form, live captions for your event."
  if [ "$engine" = kokoro ]; then
    "$py" -c "
import sys, numpy as np, soundfile as sf
from kokoro import KPipeline
audio = [a for _, _, a in KPipeline(lang_code=sys.argv[2][0], repo_id='hexgrad/Kokoro-82M')(sys.argv[1], voice=sys.argv[2])]
sf.write(sys.argv[3], np.concatenate(audio), 24000)
" "$line" "$voice" "$dir/$i.wav"
  else
    say -o "$dir/$i.aiff" "$line" && ffmpeg -loglevel error -y -i "$dir/$i.aiff" "$dir/$i.wav"
  fi
  ffmpeg -loglevel error -y -i "$dir/$i.wav" -ar 16000 -ac 1 "$dir/$i.16k.wav"
  if ! whisper-cli -m "$model" -f "$dir/$i.16k.wav" -l en -np -nt >"$dir/$i.txt" 2>"$dir/$i.err"; then
    cat "$dir/$i.err" >&2
    echo "FAIL whisper-cli could not transcribe \"$form\" (its error is above)"
    exit 1
  fi
  heard=$(tr -s ' \n' ' ' <"$dir/$i.txt" | sed 's/^ //')
  if [ -z "$heard" ]; then
    cat "$dir/$i.err" >&2
    echo "FAIL whisper-cli heard nothing for \"$form\""
    exit 1
  fi
  printf '%-22s -> %s\n' "\"$form\"" "$heard"
done
echo "pick the form heard as the words you want (e.g. \"you cast me\"); Whisper cannot spell an unknown brand, so this checks the sound, not the spelling"
