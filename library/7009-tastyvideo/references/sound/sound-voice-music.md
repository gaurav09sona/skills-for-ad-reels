# Sound: voice, music, effects, mix

Sound is half the film. Commands and flags: [../../scripts/README.md](../../scripts/README.md). Run Python tools with the
skill's venv: `scripts/.venv/bin/python`, or `scripts/.venv/Scripts/python.exe` with Windows Python (written `PY` below), from `scripts/`.

```
timeline (spec.json + the page's window.EV)
   ├─ voice:  TTS per line ─► speech-to-text check ─► word timings (words.json)
   ├─ music:  score from the cue map on the beat grid (synthesis / plucked strings / samples) ─► stems
   ├─ foley:  procedural effects at event times (sfx.py)
   └─ subs:   cues.json ─► .srt + captions burned into the page
mix (compress voice, duck music, balance) ─► render/mux.sh: two-pass loudnorm -14 LUFS, true peak -1.2 dB ─► film.mp4
```

## 1. Voice

- **The user's recording or named voice wins.** Otherwise TTS:
  - **Kokoro (offline):** `PY tts/tts.py lines.json voices/`. Many English voices (`af_*`/`am_*` American,
    `bf_*`/`bm_*` British; an unknown name prints the list). Cast the narrator for this film. Chinese offline works
    (`"lang": "cmn"`, `zf_*`/`zm_*`) but sounds plain. Needs `sh scripts/setup.sh voice` (downloads the model).
  - **edge-tts (online neural voices):** `PY tts/tts_edge.py lines.json voices/ --voice en-US-AndrewNeural`;
    best for Chinese, Japanese and most other languages. Same output layout. Needs a network connection.
    edge-tts sometimes cuts a line off mid-sentence without an error, or fails with "No audio was received". Compare
    the WordBoundary count (or the ASR check) with the text, and regenerate until it covers at least 90 % of the
    words (`scripts/picturebook/tools/tts/tts_book.py` retries up to 5×). For a child character use
    `en-US-AnaNeural`, a real child voice, at its natural pitch rather than an adult voice pitched up
    ([pen-watercolor-picturebook §7](../styles/pen-watercolor-picturebook.md)).
- `lines.json` = `[{id, text, voice?, speed?/rate?, say?, asr?}]`. Spell numbers out in what is spoken (`say`) and
  write digits in the subtitle text.
- **Check every line:** `PY tts/asr_check.py lines.json voices/` transcribes each WAV with faster-whisper and compares
  it with the script (English word by word; CJK by character similarity >= 0.92). Regenerate until it exits 0. If a
  correct line keeps "failing" on a name or number, listen, then put what Whisper writes in the line's `asr` field.
  It also writes `words.json` (word timestamps) for placing cuts, actions and subtitles.
- **Before mixing:** TTS has a high peak-to-average ratio. Compress the voice first (`sfx.compress`), then balance by
  RMS: voice about 10 dB above the music bed.
- **Character voices** (a villain, a whisper, a giant): `PY tts/voice_fx.py lines.json raw/ out/ --preset villain`
  processes the TTS lines (pitch and formants down, growl, rasp, a lower doubled voice, a room). Start from the
  deepest voice (Kokoro `am_onyx`), check the processed files with `asr_check.py --model small.en`, and back the
  effect off before rewriting lines: stacking every layer at full strength erased the consonants. Lines Kokoro cannot
  say clearly ("see?") get rewritten; misread phrases get a different `say` with the on-screen text kept
  ([styles/dark-motivational](../styles/dark-motivational.md) section 5).

## 2. Music on a beat grid

- Pick tempo and grid in the cue map **before** animating: shot lengths are whole beats/eighths; every cut, hit and
  key action lands on a grid point. Changing the pace later = change the beat counts in one place.
- A simple, strong recipe: a three-note motif that changes instrument per section and follows a four-chord loop; hard
  entries between sections (no crossfades); accelerate by shortening sections, not by raising the tempo; let the
  ending breathe. Ending sound sequence that works: stop -> hang -> hit -> reaction -> button.
- Sources, from lightest to heaviest:
  - **Synthesis** with numpy (pads, plucks, chip tunes, drones, pulses): no download. See the toy score in
    [../../templates/example-film/mix.py](../../templates/example-film/mix.py).
  - **Plucked and folk strings** (guitar-like, guqin, pipa, shamisen, banjo, kalimba, music box):
    `audio/pluck.py`, physical modelling with bends and vibrato (`sh scripts/setup.sh music` for numba).
  - **Sampled instruments:** `audio/sampler.py` plays CC0 / CC BY libraries (VSCO 2 CE, VCSL, FreePats, Karoryfer,
    Salamander Grand Piano). The libraries are not bundled: see scripts/README.md. Score as events
    `(t, inst, pitch, dur, vel, pan)`; long notes extend seamlessly; round-robins avoid the machine-gun effect.
    `sampler.credits(names)` writes the CREDITS lines.
- **Balance the low end.** Synthetic scores get bass-heavy: keep 20-120 Hz around -3 dB relative to the rest, skip
  pad notes below MIDI 48, give the bass 2nd/3rd harmonics so it speaks on phone speakers.
- **A strong beat** (motivational, montage, trailer): `audio/beats.py` has a kit (a 56 Hz kick with a 180 Hz knock
  that phone speakers play, clap, clap+snare backbeat, toms, hats, taiko, crash), grooves (`soft`, `dark`, `drive`,
  `peak`, `pound`) with fills, and `pump()`: the score ducks a few dB under every groove kick, which is what makes a
  beat feel strong. Bring the beat in early (a quiet dark groove) rather than only at the climax.
- **Dense drums vs the normaliser:** a loudness range over 11 LU makes `mux.sh`'s second pass go dynamic and overshoot
  the true peak (+3 dBTP seen). Run `beats.glue()` and `beats.master()` (or your own) so `mix.wav` already measures
  about -14 LUFS, LRA <= 10, true peak <= -1.5 dB (`ffmpeg -i mix.wav -af ebur128=peak=true -f null -`).
- If you analyse a reference track, treat any "listening" model output as a hint only; verify BPM, motif length and
  hit times with onset detection.

## 3. Foley and the mix

- `audio/sfx.py` synthesises effects procedurally: `click`, `clack`, `crash`, `whoosh`, `creak`, `thump`, `step`,
  `ding`, `pop`, `rumble`, `heartbeat`, noise beds (`noise`, `brown` + filters `lp`/`hp`/`bp`), plus `compress`,
  `limit`, `add(buf, sound, at, gain, pan)`. Drive it from the page's `window.EV` (exported by
  `node render/events.mjs <project>` to `events.json`) so every sound sits exactly on its frame.
- Every row of the sound design table must be audible in the mix: ambience under everything, foley for every
  visible action, music ducked under voice and key foley, the planned silences really silent.
- **Sync and level rules:**
  - A hit's sound lands **1 frame after** its picture (an event at frame n peaks at frame n+1), never before.
  - Start synthesized tones in cosine phase with a short attack (about 0.5 ms), so the first peak sits on the frame
    and does not click. Remove DC from the final mix (subtract each channel's mean).
  - Hits sit **3-6 dB over the bed** around them: less is buried, much more jumps out.
  - Most of the energy belongs in the **phone band (200 Hz-6 kHz)**; a mix with half its energy under 60 Hz is
    silent on a phone.
  - AAC raises true peaks by up to about 1 dB. If the final MP4 measures above -1 dBTP, limit the WAV to about
    -2.2 dBTP and mux again.
- **Check on the decoded MP4, not the WAV:** `PY render/audio_qa.py film.mp4 <project>/events.json` reports, per
  event, the sync offset (ms and frames) and hit-over-bed dB, plus phone-band share, sub-60 Hz share, DC, loudness
  and true peak. Use `--types` to choose which event types count as hits.
- **Master:** `sh render/mux.sh video.mp4 mix.wav out.mp4 24 [grain]` muxes, runs a two-pass loudnorm to -14 LUFS
  with a true-peak limit, optionally adds film grain in ffmpeg (0 for flat vector looks) and prints the measured
  loudness. It refuses missing or broken audio and never leaves a partial file.

## 4. Subtitles

- Keep cues in `cues.json` (`[{t0, t1, text}]`) generated from the same timeline as the on-screen captions;
  `PY render/srt.py cues.json <name>.srt`.
- Burn styled captions into the page itself (the caption design is part of the look) inside the safe zone; graphics
  stay out of the subtitle band (check with `tools/subzone_gate.py` on a no-subtitle render).
- Timing: >= 1.8 s each and >= spoken line + 0.6 s.
