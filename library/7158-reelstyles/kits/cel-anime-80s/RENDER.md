# Cel anime 80s: render steps

_Plugin edition: files named under engine/, characters/, sets/, tools/ and fonts/ are not included, and shell checks such as render.sh and vcheck.sh do not exist here.
Write the helper you need, write out the starter files from TEMPLATES.md, render with the shared RENDER.md steps and check stills with REVIEW.md._

## 0. Requirements (once)

Node.js >= 22, ffmpeg on the PATH. Chrome is downloaded by HyperFrames on first use. Everything runs via `npx -y hyperframes@0.8.96 <cmd>`. Internet is needed the first time (npm, Chrome, gsap from jsDelivr); afterwards nothing is uploaded.

## 1. Set up

Work in the kit folder (or a copy). Copy the template to the project root:

Write `vertical.html` as `index.html` and `film-v.js` as `film.js` from `TEMPLATES.md` (9:16).

Edit `film.js`: register shots with `shot(t0, t1, draw, cam)` so they tile 0..DUR; set `DUR` and `data-duration` in `index.html` to the same number. Helpers:
`farPlate/midPlate/roadPlate(scroll)`, `signs()`, `rain()`, `ripples()`, `courierRide()`, `courierEyes()`, `fitText()`, `flash()`, `glitch()`, `sub()`. Edit `SIGNS` in `sets/city.js` for your sign words (generic words, short).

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

**Run it and fix every hit before delivering** (no visible element static > 1.2 s). The engine already slides plates, flickers signs, drifts rain and ribbons, so a hit means you froze something: a constant `cam()`, a shot with no plate scroll, a held card.
Fix: give the camera a push or sway, scroll a plate, add rain or a light sweep.

## 5. Sound (optional; silent is valid)

Voice: the user's own recording saved as `audio/voice.wav` (see the shared `RENDER.md`). Rain + hum bed with ffmpeg only:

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
# index.html and film.js: the 9:16 starters from TEMPLATES.md
npx -y hyperframes@0.8.96 lint .          # must be 0 errors
npx -y hyperframes@0.8.96 snapshot . --at 0.5,2.8,4,5.2,6.5,7.8 --no-end -o snapshots
nice -n 19 npx -y hyperframes@0.8.96 render . -o out.mp4 --quality standard --workers 2
ffprobe -v error -show_entries stream=width,height -of csv=p=0 out.mp4        # must print 1080,1920
ffmpeg -i out.mp4 -vf "freezedetect=n=-35dB:d=0.6" -an -f null - 2>&1 | grep -E "freeze_(start|duration)"
bash tools/vcheck.sh out.mp4                  # must print "vcheck: pass": holds, same-picture seconds, hook, layout (labels, hero size, edges) with times
```

Edit `film.js` (the sample is 34 s; set `DUR` and `data-duration` to the same number). Look at the PNGs: text and faces inside x 90-940, y 250-1470, no black band at the bottom (check the camera limits), fix every freezedetect hit.



