# Sound: voice, SFX cue sheet, music

Sound is half the film and the cheapest way to make a picture feel expensive. This file is the director's
routine. The example film's full mix is a single ffmpeg graph you can read: `examples/agnayya-claymation-reel/audio/mix.sh`.

## 1. Voice chain
1. Source: the user's own recording, any TTS (the example film used ElevenLabs stock voices), or a voice clone
   of the user only, with their consent. Never clone anyone else.
2. Read back every line with speech-to-text (Whisper or the TTS vendor's own). Re-generate wrong lines one by one.
3. Clean a real recording: noise removal (e.g. DeepFilterNet), then high-pass 80 Hz, gentle compression, de-ess if
   sharp. Synthetic voices usually need only a level match.
4. Tighten gaps (`timing.md`), then lock. The voice track's word times become the clock.

## 2. SFX cue sheet (`templates/cues.csv`)
Write the sheet before mixing: `time, dur, layer, what, file, gain_db, note`.
- **Every visible action has a sound**, in the material of the style: paper for paper-cut, wood knock for woodcut,
  clay squish and soft steps for clay, ink for ink. A UI film gets clicks and soft ticks.
- **Three layers**: ambience (room, street, rain; continuous, -30 to -24 dB under), foley (tied to actions), music.
- **Transitions**: whoosh peaks on the cut, riser ends on the cut, hit lands on the first frame of the new shot. A
  sub drop under a hit is felt less on a phone speaker than on headphones: do not rely on bass alone, layer a mid click.
- **Two real silences**, before the turn and before the punch. Make them room tone at about -40 dB, never digital
  silence: on a phone a dead-zero gap reads as a dropout. The first sound after a silence matters most.
- **J and L cuts** at least twice: next scene's sound early, or the last scene's sound over the cut.
- **Restraint**: one meme sound per reel at most; never the same whoosh twice in a row.

Where sounds come from: licensed libraries (CC0, Mixkit, Freesound CC0/CC BY with credit), a sound-effect
generator (the example film's ambience, foley, steps, spear tap and veena were generated with ElevenLabs), or the
LTX-2.5 render of the shot itself (`shot-recipes.md` recipe 2). Shortlist, ask once before downloading, and keep a
licence line for every file in `CREDITS.txt`.

**Measure every generated file before mixing.** In the example film two ambience beds came back near -60 dB and the
music had a 12 s near-silent intro; the critic caught the dead bed. `ffmpeg -i f.mp3 -af volumedetect -f null -` per
file, and skip a music intro with `-ss`.

## 3. Music: the routine
**Step 1 - what kind of release is it?**
| Release | Music allowed |
|---|---|
| Own page, organic | a licensed track baked in, **or** a trending song added in the platform's app by the user (deliver `_clean`) |
| Client ad, boosted post, paid | commercial use, no share-alike only (`--ad`): CC0 / public domain / site licences that allow ads. No trending songs |
| YouTube long form | pack tracks with their credit lines in the description |

**Step 2 - write the music brief** in the plan: mood words, BPM band, where it must stop (the punch), where it
must lift (the turn), length.

**Step 3 - pick from your licensed pack with a controlled random choice**
```
python -I scripts/director.py music --pack <your_music_folder> --mood funny,light --secs 45 --bpm 95-130 --top 5
   --ad            only tracks cleared for client ads / boosted posts (ad: yes)
   --ad-credit     also CC BY tracks where the credit line can be shown
   --seed 7        same seed = same pick; change it for a fresh one   --exclude track_a (already used)
   --json          machine-readable result
```
The pack folder (or `FILM_MUSIC_PACK`) holds one sub-folder per track and three files:
- `scan.json`: `{"<folder>": {"wav": "...", "dur": 154.2, "bpm": 96.0, "first_beat": 0.42, "drops": [[31.5, 7.2], ...]}}`.
  Our sister repo [2bft-video-editor](https://github.com/2boysfromtown/2bft-video-editor) has `music_scan.py`
  (in `quest-lab-editor/engine/tools/`) that writes exactly this from a folder of mp3s.
- `moods.json`: your mood tags and ad licence per track (`templates/music-moods.example.json` shows the format).
- `README.md`: a table `| folder | track | source | licence | credit |` for the credit lines.

It scores every track on mood overlap, BPM band, length and licence, keeps the best fits, and picks one of them at
random, weighted by score, so reels do not all get the same bed. It prints the wav path, BPM, first beat, the
strongest drops and the exact credit line. Mood tags are judgments from titles and genres, so name the pick in the
delivery note and let the user swap it.

**Step 4 - trending songs** (fresh every time, never from an old list): shortlist 3 that suit the mood with a
reason each; the user chooses and adds it in the Instagram or YouTube app. Build the cut to that song's BPM and the
in-app clip length, and deliver `_clean` (voice + SFX, no song) plus a review copy for their ears only.

**Step 5 - fit it**
- Start the track so a drop or change lands on the turn; cut the tail on a downbeat or let it ring under the
  sign-off. Loop on bar lines only.
- Duck 8-12 dB under voice (sidechain or keyframes, 80-150 ms attack, 300-500 ms release); stop dead for the
  punch; bring it back on the next downbeat. The example film stops the veena before the guard's line and brings
  back one pluck after the silence.
- Carve 2-4 kHz out of the music by 2-3 dB where the voice lives.

## 4. Mix and loudness
- Voice peaks around -6 dBFS, music bed -20 to -16 LUFS under voice, SFX hits just under the voice.
- Master to **-14 LUFS integrated, -1 dBTP** (`loudnorm=I=-14:TP=-1:LRA=9`, two-pass when possible).
- Then verify over the **full length**: `director.py qc` lists every stretch quieter than -45 dB for more than
  0.7 s. A planned silence is fine; a silent laugh tail is a bug.

## 5. Credits
Every track except CC0 / public-domain ones needs its credit line in the caption or description.
`director.py music` prints it; copy it into the project's `CREDITS.txt`.
