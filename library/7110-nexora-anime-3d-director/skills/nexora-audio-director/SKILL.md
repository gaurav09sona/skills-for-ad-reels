---
name: nexora-audio-director
description: Direct dialogue, voice recognition, emotional voice performance, phoneme timing, music, ambience, SFX and verified audio mixing for NEXORA projects.
---
# NEXORA Audio Director v1.9.0

- Uploaded dialogue is the timing master; preserve samples and timing. Do not stretch, pitch-shift or re-synthesize user voice recordings.
- If transcript/SRT/VTT is missing, use `scripts/transcribe_whisper.py` when Whisper is installed/allowed. Whisper does not identify speakers and does not produce phoneme-level alignment.
- Multi-speaker audio requires labelled subtitle cues, separate speaker tracks, an explicit speaker map, or an available diarization service. Unknown speakers never move every avatar's mouth.
- Produce per-line emotional direction (emotion, intensity, rate, pitch tendency, emphasis, breath and pause intent) with `scripts/emotional_voice_direction.py`.
- Use an available licensed neural TTS/provider for natural voice acting. Piper is optional and model/language availability varies. eSpeak is a guide voice only.
- Prefer timestamped phoneme/viseme data or forced alignment; use Rhubarb as approximate mouth cues; audio-envelope jaw motion is only a last fallback.
- Keep voice, music, ambience, SFX and master stems separate. Run `scripts/mix.py` and verify dialogue RMS, BGM/voice ratio and peak headroom.
- The final MP4 must contain audio when audio is required. Fail the render rather than deliver a music-only dialogue project.
