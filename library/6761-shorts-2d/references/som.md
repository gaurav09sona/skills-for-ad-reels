# Sound

## Voice (`scripts/voice.py`)
- Free neural TTS through `edge-tts` (`pt-BR-AntonioNeural`, `pt-BR-FranciscaNeural`, ... `edge-tts --list-voices`).
  For a more expressive voice, record your own or use a paid TTS and save it as `episode/voice/voice.wav` (48 kHz); then
  you need word timings from a speech-to-text tool with word timestamps (e.g. faster-whisper) in the same JSON format.
- Each line is generated alone, its own silences are trimmed, and lines are joined with 0.3 s gaps (`--gap`).
- Speed: `--rate +18%` gives ~3.4 words/s for pt-BR Antonio. Target 3.4-3.6 words/s.

## Music and effects (`episode/cues.json` -> `audio/mix.py`)
Times are word anchors `"line:word"` (word may be negative, -1 = last word of the line) or `"end"`.

```json
{
  "music": [{ "from": "0:0", "to": "3:8", "kind": "leve" }, { "from": "3:8", "to": "end", "kind": "tensao" }],
  "sfx": [{ "at": "0:-1", "kind": "brilho" }, { "at": "2:0", "kind": "whoosh" }]
}
```

- Music kinds: `leve` (light pizzicato + glockenspiel), `alegre`, `tensao` (low pad + pulse), `misterio` (music box over a pad).
- Effect kinds: `brilho` (sparkle chimes), `magia` (shimmer), `whoosh`, `passos`, `tensao` (low hit + cymbal), `estalo`, `pop`, `boing`.
- New sounds: add a branch to `sfx()` using the synths in `instruments.py` and `sfx_gen.py`.

## Levels
- Voice untouched, in front.
- Music about 14 dB under the voice and high-passed at 120 Hz (a muddy low end is the most common problem).
- Effects short and bright, about 9 dB under the voice on average, landing on the key word.
- Master: -14 LUFS integrated, true peak under -1 dBTP (`mix.py` does it).
