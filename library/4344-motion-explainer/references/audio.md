# Audio: effects, music, narration, captions, loudness

## Sound effects (on by default)

`tools/make-sfx.mjs` builds a small kit with ffmpeg on your own machine, from sine waves and filtered noise, so there
is nothing to license (it is yours: CC0). `new-project.mjs` runs it once; `node tools/make-sfx.mjs --force` rebuilds.

| file | where the build uses it |
|---|---|
| `whoosh` | 0.26s before every whip; word exits; accel and decel beat cuts |
| `swell` | 0.5s before a push |
| `impact` | cuts, iris landings, the first beat cut, the stat landing, the lockup |
| `thud` | slams in the problem half, the whip-word landing |
| `pop` | drops and squashes, chips, the CTA button, highlights, morph steps |
| `click` | taps and cursor clicks |
| `tick` | labels decoding, beat cuts, the pressure hits before a strike |
| `riser` | 1.25s into the strike, before a stat lands |
| `crash` | the X crash |
| `glitch` | under a truchet |
| `sparkle` | the versus win, the lockup |
| `boom` | the dive into a full stop |

Levels are set per use in `build.mjs` (`ctx.sfx(name, time, volume)`). `"audio": { "sfxVolume": 0.6 }` scales them
all; `"sfx": false` turns them off; `"sfx": false` on one scene mutes that scene. To use your own sounds, drop WAV files
with the same names into `assets/sfx/` (short, royalty-free, with their licence noted: Freesound's CC0 filter,
Pixabay sound effects and Mixkit are common sources; check each licence).

## Music (optional)

1. Use a track you have the rights to use on social and in ads. Check the licence of every track, even "free" ones:
   YouTube Audio Library (free for YouTube; some tracks need attribution), Pixabay Music, Uppbeat (free tier with a
   credit), Mixkit, Free Music Archive and Incompetech (Creative Commons: read which one; CC BY needs a credit, NC
   rules out ads). For organic Reels and TikTok the safest route is often to add a song inside the app after upload.
2. Put the MP3 (or WAV / M4A) in `assets/music/` and set `"audio": { "music": "assets/music/track.mp3" }`.
   Optional: `"musicStart": 12.5` starts the file 12.5s in (at its chorus), `"musicVolume": 0.85` (0.35 under
   narration).
3. `node build.mjs` (adds the track to the page), then `npm run hf -- beats .` (writes `beats/assets/music/<file>.json`),
   then `node build.mjs` again: the build reads the beat times, works out the tempo and the first downbeat, and puts
   every scene start on a beat. The report says `bpm (beats/...)`.
4. A track shorter than the film leaves silence at the end: pick a longer one. The build fades the music out over the
   last 1.6s (`data-fade-out`).

Tempo far from 120 changes the film's length: at 100 BPM 60 beats last 36s. The build prints the END; add or remove
beats to hit the length.

## Narration (optional): a local voice and word timing

The film can be narrated with no account and nothing uploaded: `npx hyperframes tts` runs Kokoro-82M (an open-weight
voice model under Apache 2.0) on your computer and `npx hyperframes transcribe` runs whisper.cpp for word timings.

Setup, once:

```bash
python3 -m venv ~/.venvs/kokoro
~/.venvs/kokoro/bin/pip install kokoro-onnx soundfile
export HYPERFRAMES_PYTHON=~/.venvs/kokoro/bin/python          # add it to your shell profile
# Windows: python -m venv %USERPROFILE%\.venvs\kokoro, then %USERPROFILE%\.venvs\kokoro\Scripts\pip install kokoro-onnx soundfile,
#          set HYPERFRAMES_PYTHON=%USERPROFILE%\.venvs\kokoro\Scripts\python.exe
```

Keep that venv path short: espeak-ng (inside kokoro-onnx) cannot read its data from a path longer than about 140
characters, and fails with `Error processing file '.../phontab'`. `node <skill>/scripts/check-setup.mjs --narration`
checks all of this. whisper.cpp: on macOS `npx hyperframes transcribe` installs it with Homebrew itself; elsewhere it
builds it from source when git and cmake are present. The first run downloads the voice model (about 350 MB) and the
transcription model (about 500 MB); after that both work offline.

Then:

1. Give each scene a `"say"` line, from the site's words, short and plain (one sentence a scene).
2. Set `"audio": { "narration": { "voice": "af_heart", "speed": 1 } }` and `"captions": true`.
   Voices: `af_heart`, `af_nova`, `af_sky`, `am_adam`, `am_michael` (American), `bf_emma`, `bf_isabella`, `bm_george`
   (British), `ef_dora` (Spanish), `ff_siwis` (French), `jf_alpha` (Japanese), `zf_xiaobei` (Mandarin). One narrator
   per film: write the voice in scenes.json and never switch mid-film.
3. `node tools/narrate.mjs` writes `assets/vo/s01.wav` and `s01.json` (word times, with your script's spelling) per
   scene, skipping lines already made. Listen to them.
4. `node build.mjs`: each scene stretches to fit its line (in whole beats), the voice starts 0.12s after the scene's
   downbeat, headline words land on their spoken onsets, and captions show word by word (the spoken word lit in the
   accent) in the caption band. The music drops to 0.35 under narration unless you set `musicVolume`.

To use your own recordings instead: put `s01.wav`, `s02.wav`... in `assets/vo/` and run
`npm run hf -- transcribe assets/vo/s01.wav --dir .tmp --json`, then copy `.tmp/transcript.json` to `assets/vo/s01.json`.

## Loudness

Drafts come out quieter than the mix (and are not normalised): a loudness WARN from `qa_scan.sh` on a draft is
expected. Master the final:

```bash
bash tools/loudness.sh renders/film-raw.mp4 renders/film.mp4 renders/film-share.mp4          # -14 LUFS, -1.5 dBTP
bash tools/loudness.sh renders/film-raw.mp4 renders/film.mp4 renders/film-share.mp4 -16      # effects only: gentler
LUFS_TARGET=-16 bash tools/qa_scan.sh renders/film.mp4 qa/final clock.json                  # then QA against the same target
```

-14 LUFS integrated with the true peak at or under -1.5 dBTP suits Reels, TikTok, Shorts and YouTube. The script uses
one fixed gain (no pumping), falls back to a gain into a limiter when the peak would clip, and measures the result.
The share copy is re-encoded only when the master is over 30 MB (`SHARE_MAX_MIB`).
