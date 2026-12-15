# Cel anime 80s: render steps

## 0. Requirements (once)

Node.js >= 22, ffmpeg on the PATH. Chrome is downloaded by HyperFrames on first use. Everything runs via `npx -y hyperframes@0.8.96 <cmd>`. Internet is needed the first time (npm, Chrome, gsap from jsDelivr); afterwards nothing is uploaded.

## 1. Set up

Work in the kit folder (or a copy). Copy the template to the project root:

```sh
cp templates/index.html templates/film.js .
```

Edit `film.js`: register shots with `shot(t0, t1, draw, cam)` so they tile 0..DUR; set `DUR` and `data-duration` in `index.html` to the same number. Helpers: `farPlate/midPlate/roadPlate(scroll)`, `signs()`, `rain()`, `ripples()`, `courierRide()`, `courierEyes()`, `fitText()`, `flash()`, `glitch()`, `sub()`. Edit `SIGNS` in `sets/city.js` for your sign words (generic words, short).

## 2. Look before you render

```sh
npx -y hyperframes@0.8.96 lint .          # must be 0 errors
npx -y hyperframes@0.8.96 snapshot . --at 1,3,5,8 --no-end -o snapshots
```

Open the PNGs and `snapshots/contact-sheet.jpg`, check against `RUBRIC.md`, and plan at least 2 rounds. (A "--describe" note about a missing description service is harmless.)

## 3. Render

```sh
nice -n 19 npx -y hyperframes@0.8.96 render . -o out.mp4 --quality standard --workers 2
ffprobe -v error -show_entries format=duration -of csv=p=0 out.mp4
ffmpeg -loglevel error -y -i out.mp4 -vf "fps=1/2,scale=480:-1,tile=4x3" -frames:v 1 sheet.jpg
```

1920 x 1080, 30 fps. The bloom and tape passes are heavy: expect 2-6 s of wall time per film second with `--workers 2`; `--quality draft` for a quick motion check; `--workers 1` if a worker is killed.

## 4. Motion check (do not skip)

```sh
ffmpeg -i out.mp4 -vf "freezedetect=n=-35dB:d=0.6" -an -f null - 2>&1 | grep -E "freeze_(start|duration)"
```

**Run it and fix every hit before delivering** (no visible element static > 1.2 s). The engine already slides plates, flickers signs, drifts rain and ribbons, so a hit means you froze something: a constant `cam()`, a shot with no plate scroll, a held card. Fix: give the camera a push or sway, scroll a plate, add rain or a light sweep.

## 5. Sound (optional; silent is valid)

Voice with Kokoro (CPU, free): `python3 -m venv ~/.kokoro && ~/.kokoro/bin/pip install kokoro-onnx soundfile; export HYPERFRAMES_PYTHON=~/.kokoro/bin/python; npx -y hyperframes@0.8.96 tts script.txt -o audio/voice.wav -v am_michael`. Rain + hum bed with ffmpeg only:

```sh
ffmpeg -y -f lavfi -i "anoisesrc=d=10:c=pink:a=0.25,highpass=f=1500,lowpass=f=7000" -f lavfi -i "sine=f=70:d=10,volume=0.2" -filter_complex "[0][1]amix=inputs=2,loudnorm=I=-20" audio/bed.wav
```

Add a clip inside the root element of `index.html`: `<audio id="mix" class="clip" data-start="0" data-duration="10" data-track-index="0" src="audio/bed.wav" data-volume="1"></audio>`. Music: only tracks you hold a licence for.

## Troubleshooting

- Blank frames: `npx -y hyperframes@0.8.96 validate .` shows console errors.
- Serif text: the `fonts/` folder is missing next to `index.html`.
- Frames differ between renders: something uses `Math.random`/`Date`.
- Too bright / pink bloom: lower the alphas in `engine/post.js` (bloom) or darken the offending plate.

## Vertical film (1080 x 1920, Shorts / Reels / TikTok)

Compose it for 9:16 (see the Vertical section of `STYLE.md`); never render the 16:9 film into a tall frame.

```sh
cp templates/vertical.html index.html
cp templates/film-v.js film.js
npx -y hyperframes@0.8.96 lint .          # must be 0 errors
npx -y hyperframes@0.8.96 snapshot . --at 0.5,2.8,4,5.2,6.5,7.8 --no-end -o snapshots
nice -n 19 npx -y hyperframes@0.8.96 render . -o out.mp4 --quality standard --workers 2
ffprobe -v error -show_entries stream=width,height -of csv=p=0 out.mp4        # must print 1080,1920
ffmpeg -i out.mp4 -vf "freezedetect=n=-35dB:d=0.6" -an -f null - 2>&1 | grep -E "freeze_(start|duration)"
bash tools/vcheck.sh out.mp4                  # must print "vcheck: pass": holds, same-picture seconds, hook, layout (labels, hero size, edges) with times
```

Edit `film.js` (the sample is 34 s; set `DUR` and `data-duration` to the same number). Look at the PNGs: text and faces inside x 90-940, y 250-1470, no black band at the bottom (check the camera limits), fix every freezedetect hit.


## Story film (9:16, 30-60 s, STORY.md)

```sh
cp templates/story.html index.html
cp templates/story-v.js film.js            # edit SHOT_LIST; data-duration = the sum of the dur values
node tools/layout-check.mjs .              # must print nothing
node tools/story-audio.mjs .               # audio/mix.wav: city-pop pad + rain + one effect per cut/act cue (add --voice audio/voice.wav)
# put the <audio ... src="audio/mix.wav"> line it prints inside #root in index.html
bash tools/render.sh                       # layout check, render, vcheck: "every check passed"
ffmpeg -i out.mp4 -vf fps=1,scale=180:320,tile=9x4 -frames:v 1 sheet.jpg
```

Voice: Kokoro (section 5) or your own recording / ElevenLabs file as `audio/voice.wav`; word timings from
`npx -y hyperframes@0.8.96 transcribe audio/voice.wav --json` (or Whisper, or the ElevenLabs alignment) go into `words.js` as
`const WORDS = [{ word, start, end }]`; `storyFilm(SHOT_LIST, { words: WORDS })` then lights each word as it is spoken.
