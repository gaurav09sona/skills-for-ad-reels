# NEXORA timestamped lip-sync input

For best lip-sync timing, provide a JSON file from the TTS service or a forced aligner. Prefer explicit viseme events. The engine accepts `events`, `visemes`, or `phonemes` arrays.

## Viseme events

```json
{
  "events": [
    {"startSeconds": 0.12, "endSeconds": 0.21, "viseme": "MBP", "characterId": "char-raka"},
    {"startSeconds": 0.21, "endSeconds": 0.34, "viseme": "AA", "characterId": "char-raka"}
  ]
}
```

Canonical visemes: `MBP`, `EE`, `EH`, `AA`, `OH`, `OO`, `FV`, `DENTAL`, `REST`. Character IDs are required for multi-speaker dialogue. If omitted, NEXORA tries to map the event to the active speaker window in `audio.voiceoverLines`.

## Phoneme events

```json
{
  "phonemes": [
    {"start": 0.12, "end": 0.21, "phoneme": "m", "characterId": "char-raka"},
    {"start": 0.21, "end": 0.34, "phoneme": "a", "characterId": "char-raka"}
  ]
}
```

NEXORA maps common phoneme classes to VRM mouth presets. This is a phoneme-to-viseme approximation; the source timestamps can be precise, but viseme shapes still depend on the avatar's supported expression presets and the quality of the source alignment.

## Multi-speaker transcript map

```json
{
  "voiceoverLines": [
    {"characterId":"char-raka", "text":"Siapa kamu?", "language":"id-ID", "startSeconds":0.35, "endSeconds":1.55},
    {"characterId":"char-guardian", "text":"Aku penjaga gerbang ini.", "language":"id-ID", "startSeconds":1.80, "endSeconds":3.60}
  ]
}
```

Use `--viseme-map path.json` alongside `--voiceover` and `--music-file`. Do not time-stretch the original dialogue recording.
