# Audio and motion pipeline

The audio master is assembled from separate `voice_track.wav`, `music_track.wav` and `sfx_track.wav` files. Dialogue-required projects must have a non-silent source voice. Source options are a clean user-provided voiceover, configured natural TTS, or a licensed Piper model. eSpeak is diagnostic only.

The music/SFX mix defaults to approximately -6 dB relative to gated voice RMS. Uploaded narration is not time-stretched. With a transcript, timing tools derive approximate phrase and viseme cues; without one, mouth/jaw motion responds to voice amplitude and the designated speaker schedule. The text-to-viseme heuristic is not phoneme-level forced alignment.

The analyzer emits per-frame values for `activeSpeakers`, `mouthOpen`, `jawIntensity`, `bodySway`, `cameraShake`, `particleEmission`, `expressionIntensity` and `beatPulse`. The renderer uses speaker identity so a character's jaw is not animated while another character is talking.
