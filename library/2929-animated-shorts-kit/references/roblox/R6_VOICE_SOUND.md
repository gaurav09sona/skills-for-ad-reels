# Voice, captions, lip sync, sound (Roblox)

## The voice trick
The voices in these shorts are not special voices. They are normal voices with the **pitch and the speed pushed up**
(we measured their voices around 200 Hz). After six tested combinations: **pitch ×1.36, speed ×1.25.**
So the base voice doesn't matter: your own voice works, a free AI voice works (ElevenLabs, any TTS).
```
bash code/src/engine/tools/voice_roblox.sh narrator.wav code/public/<id>/voice.wav        # pitch 1.36, speed 1.25
bash code/src/engine/tools/voice_roblox.sh narrator.wav out.wav 1.3 1.2                     # try your own numbers
```
Record / generate the narrator calm and clear, one take per sentence is fine. Do the trick AFTER the narration is final.

## Captions from the real voice
1. Word timings with Whisper (e.g. `pip install openai-whisper`, `whisper voice.wav --word_timestamps True --output_format json`)
   → words.json `[{"w": "In", "s": 0.0, "e": 0.13}, …]`.
2. Put `[shotname]` markers in your script before the first word of each shot.
3. `python3 code/src/engine/tools/timeline.py script.txt words.json code/public/<id>/voice.wav code/src/videos/<id>/timeline.ts`
Captions: 1 word at a time (or 1-3), bold white with a dark outline, centred low; key words can be yellow.

## Lip sync
`python3 code/src/engine/tools/mouth.py code/public/<id>/voice.wav code/src/videos/<id>/mouth.ts`
Then in set.tsx each character talks only during their own words: `talk: talkAt(t, MOM_WORDS)` (see 02_roblox_midnight).

## Sound
- The voice is king. A quiet bed under it (10-15 dB lower), never stopping.
- Narrated sound words ("Knock, knock, knock") + a few real hits (a boom on the twist).
- Avoid annoying sounds: bells, ticks, beeps, chirps, music boxes. Cinematic music made it worse for us; voice + light SFX worked.
- A story sound can be the hook (our truck jingle through a "speaker" filter).
- Master around −14 LUFS. AUDIO files go in `code/public/<id>/` and are set in set.tsx: `AUDIO = {voice: '<id>/voice.wav', bed: '<id>/bed.wav'}`.
