# Sound: music, effects, mixing, licences

## Music
- Free, commercially safe: Pixabay music (Pixabay Content Licence; keep the track's licence
  certificate, Content ID claims can still happen), Mixkit (commercial use, no attribution; read the
  licence page first). Incompetech needs a CC BY credit. Avoid NC/ND Creative Commons, Uppbeat free
  (individuals only), anything needing a login. Never a copyrighted song, not even a few seconds.
- Downloading from Pixabay: plain downloads return 403. Use Python `curl_cffi`, or open the track
  page in Playwright, take the `cdn.pixabay.com/download/audio/...mp3` link from the HTML and `curl`
  it with a browser user-agent and `-e https://pixabay.com/`.
- Measure before proposing: `.claude/skills/music-to-video/scripts/analyze-beatgrid.py` (librosa,
  free) → BPM, beats, downbeats, drops; save the JSON next to the MP3. Don't hand-roll beat detection.
- Ask the owner for a reference song early (any song, even a famous one, used only for measuring).
  Then measure the reference (tempo, key, rhythm density, energy curve) and score free candidates
  against it. Matching by genre label failed three times on the example video; measuring the reference worked better.
- MP3s stay out of git; list each in `SOURCES.md` with its page URL.

## Sound effects
- A free SFX library (19 clips, Pixabay licence, commercial, no attribution) ships with the
  HyperFrames skills: `.claude/skills/media-use/audio/assets/sfx/` with `manifest.json` and
  `CREDITS.md` (click, click-soft, key-press, typing, pop, ping, notification, error, whoosh,
  whoosh-short, whoosh-cinematic, glitch-1/2/3, impact-bass-1/2, riser, chime, sparkle). Copy the
  ones used into `assets/sfx/`.
- ~10–12 cues per 45 s, on the actions that matter (the click, the mistake, the reply, card slams,
  numbers landing, the logo). Volume 0.35–0.5 under music at 0.8–0.95. Attack within one frame of
  the picture.
- Keep deliberate silences silent (example: nothing between 19.5 and 20.0 s).

## Mixing in HyperFrames
- Every `<audio>` needs an `id` or the render is silent.
- Timing is static attributes (`data-start`, `data-media-start`, `data-duration`, `data-volume`,
  `data-automation` for fades). Keep them in `settings.js` and write them with
  `node tools/sync-audio.mjs`.
- Fade the music out a hair before the end (example: 42 → 44.7 s of 45).
- HyperFrames has no audio-bitrate flag (its AAC came out ~194k). `video-delivery` re-encodes
  only the audio to AAC 320k with the picture copied untouched.
- Check levels numerically: per-0.25 s RMS printout around cuts, drops and the fade.
