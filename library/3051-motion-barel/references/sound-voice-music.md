# Sound, voice and music

A production-proven chain (100 s ad, version 2 approved by the client), complemented by the sound library (`sound-library.md`) and the techniques in `cinema-techniques.md`. Tools are chosen by the user at step 5 (`generation-tools.md`).

## 1. The voice-over

**The desired voice**: the one described in the profile (`profile/README.md`: timbre, gender, voice name, rejected voices). Default: a calm, natural voice in the audience's language, without a strong foreign accent. Lessons learned in French: OpenAI "ash" (English accent, too light) sounds "too AI" in an ad; ElevenLabs via fal ("Brian" voice) gave the best result for a deep voice.

**Choosing** (if neither the profile nor step 5 names a voice): generate the same hook line (8 s) with 3 or 4 voices and have the user listen to them. Compare pitch with `scripts/hauteur_voix.py` (the lower the Hz, the deeper the voice), useful if the profile asks for a deep or a bright voice. If the user has asked the skill to carry on: use the voice named in the plan, no trials.

**Generating in blocks of ideas**: one request per block of 2 to 4 lines spoken in one breath (for example "Your money moves. Send. Receive. Withdraw. Pay."), never one request per short line: two lines generated separately break the intonation at the join (the first falls, the second restarts from scratch). Then cut each block at the natural pauses (`silencedetect`, threshold -35 dB, 0.18 s) into one file per shot in `assets/voice-raw/NN/`, without clipping word endings. To fix a single line, regenerate its whole block.

**Processing**: `python -I scripts/voix_traitement.py <project> [tempo]`: trims leading and trailing silence, low end +3.5 dB at 110 Hz, dip -1.5 dB at 320 Hz, presence +1.5 dB at 3.2 kHz, light compression (threshold -20 dB, 3:1), 0.45 s lead-in on the first shot and 0.15 s after, 0.35 s tail (1.4 s on the last), optional tempo (1.06 was enough; 1.35 on a slow voice stays intelligible but is noticeable). These settings are designed for a deep voice; `--sans-traitement` keeps the voice as it is.

**Checking**: `python -I scripts/verif_voix.py <files>` (Whisper): the transcript must give back the text. Misheard proper names (a brand name transcribed wrong) are flagged to the user.

**Listening to the joins**: for each passage from one line to the next, extract 2 s around the join from the mix (`ecoute-raccords/NN.wav`); compare the last second of the line with the first second of the next using `scripts/hauteur_voix.py`. A pitch gap above 15% or a level jump above 6 dB flags a join to listen to. Doubtful joins are presented at stop 2 (voice and music) or 3 (final video): the ear decides.

**Budget**: about 2.3 words per second. If the total duration exceeds the target by more than 8%, tighten the text rather than speeding up hard.

## 2. The music

In order of preference:
1. **Music supplied by the user** (rights to be confirmed).
2. **The skill's library** (`assets/music/`, compositions by Arthur Barel, a cue sheet per track, credit required): see `sound-library.md`. Copy only the chosen file into the project's `assets/` (an absolute path fails at render time with no message).
3. **Synthesized bed** from `scripts/fond_sonore.py`: 112 BPM, A minor (Am, F, C, G), pad alone on the hook, build-up and first kick on shot 2, impact and full groove on the reveal shot, arpeggio afterwards, thinned out over the proof points, final chord and 2.5 s fade. Royalty-free, understated.
4. **AI generation** (tool chosen at step 5), commercial license checked.

Sync the track's peak moment to the reveal (logo): `scripts/analyse_musique.py` for tempo and energy; `cinema-techniques.md` for the "drop" method.

## 3. Sound effects

- Whoosh 0.25 s before each restart or fast transition.
- Pop on each word that slams in or badge that arrives.
- Click on each interface action (sentence starts in interface shots).
- Ding on a confirmation (successful restart, file delivered).
- Beep on each number that changes (numbered features).
- `fond_sonore.py` places them on the sentence starts detected in each voice (`silencedetect`, threshold -35 dB, 0.18 s); the list of cues is set at the top of the script.
- Sources: synthesis (`fond_sonore.py`, `warm_sfx.py`) or your SFX library (path in the profile, catalog from `catalogue_sons.py`).

## 4. The mix

The music level depends on the breathing chosen in the plan (`spot-breathing.md`). The settings below are for non-airy mode; in the airy modes, the music stays about 12 dB under the voice during speech and comes back up to full level in the intro, the breaths and the ending (rises and dips of 0.3 to 0.5 s).

Client feedback on v1 of an ad: "the sound effects sometimes smother the voice-over". Rules since then:
- **Music setting**: about 9 dB under the voice at rest (`fond_sonore.py`), lowered a further 10 dB during speech, i.e. 19 to 20 dB under the voice while it speaks. Overall check (measured on v2: voice alone -20.0 LUFS, bed -32.2 LUFS): the bed's integrated loudness is about 12 dB under the voice's; this is an average that includes the ducking, it does not add to the 10 dB.
- **Automatic ducking** during speech: music a further -10 dB, sound effects lowered by 8 dB (relative to their level outside speech); voice envelope with 30 ms attack and 350 ms release. Floor to respect during speech: the bed (music and sound effects) at least 10 dB under the voice in momentary loudness (a skill benchmark; the WCAG accessibility criterion aims for 20 dB for speech over background).
- The whole bed (music + sound effects) is **premixed** into a single "host" file (`assets/bgm/fond.wav`, volume 1.0 in `audio_meta.json`, `sfx: []`). Voices stay as separate tracks: `audio.mjs sync-durations` derives shot durations from them.
- Listening check: the Whisper transcript of the final mix must give back the whole text.

## 5. Output levels

- Web, social, WhatsApp: **-16 LUFS integrated, true peak -1.5 dBTP** (`scripts/livraison.py`). This is a delivery choice of the skill: these services publish no loudness target (YouTube and Spotify normalize around -14 LUFS; those are normalization levels, not targets).
- Broadcast: **-23 LUFS, peak -1 dBTP** (EBU R128), unless the channel's tech spec says otherwise.
- Always measure the delivered file: `ffmpeg -i video.mp4 -af ebur128=peak=true -f null -`.
