# Troubleshooting

Find the symptom, apply the fix, then re-run the check that caught it. The notes after the tables carry the history behind the problems that already bit once.

## Rendering and the browser

| Symptom | Cause | Fix |
|---|---|---|
| A random over-bright, over-saturated frame in a render | GPU compositing in headless Chrome (October 2026) | Keep `--disable-gpu --disable-gpu-compositing` in the launch args. The outlier guard re-shoots any sub-frame more than 4 levels off its siblings' median, up to 3 passes. Run `python qa.py flash all` before delivery, and re-render a bad range with `--from A --to B --keep-frames`. |
| chrome.exe processes still running after you stop a render | Stopping the task orphans the worker browsers | `python render.py cleanup`. It kills only processes whose command line contains `playwright_chromiumdev_profile`. Never kill every chrome.exe: your own Chrome runs on the same machine. |
| `ModuleNotFoundError: No module named 'playwright'` | The Python running the script has no Playwright installed (or it is hidden from that interpreter). | Run the engine script with the Python that has Playwright installed, from inside build/. |
| `Failed to load module script: ... MIME type of "text/plain"` | The Windows registry maps .js to text/plain, and a generic server passes that on | Load scenes only through the engine. server.py pins the MIME types, and render.py, qa.py and preview.py all use it. |
| CORS errors from `origin 'null'`, or the fetch of timeline.json failing | scene.html was opened from disk through file:// | Never open scene.html via file://. The user runs `python preview.py`. You use stills. |
| A render fails at boot with `net::ERR_NO_BUFFER_SPACE` on a font or image | The machine is saturated (several renders or test suites at once) and Windows ran out of socket buffers | Re-run it. Run one heavy render at a time. |
| render.py stops before the first frame | `boot()` rejected READY. stage.js logs the reason (a font that didn't load, a missing image, a bad timeline) with `console.error`, and render.py prints it. | Read the message, fix the source, run `python render.py check`. |
| `render.py check` stops on an error you didn't expect | Any console error or page error is fatal, including a 404 for an image | Images go in `boot({ images })` with paths relative to build/. |
| The user's preview looks different from your stills | preview.py runs in their browser with the GPU on and real-time playback that can skip frames. Renders turn off font hinting and LCD text, so type looks a touch thinner there. | Trust the renders. Send a draft when the difference matters. |
| A pre-skill scene won't render | Old scenes use `window.render(t)` or `renderFrame(t)` and their own query strings | Add a `legacy` block. See "Legacy scenes" below. |

## Fonts and text

| Symptom | Cause | Fix |
|---|---|---|
| `font not loaded: <spec>` | A brand.json URL points at a missing file, or the spec names a family the kit didn't register | Compare build/assets/brand.json with build/fonts/. Write specs with the kit's family names. |
| Text in the wrong face while `check` passes | A family typed by hand (`font-family: Raleway`) instead of `var(--f-display)` | Use the `--f-<role>` variables. See "Fonts" below. |
| One character in a different face | The kit font has no glyph for it, and the browser quietly borrowed one | Check the brand.md glyph notes (the ʻokina and kahakō vowels are missing from several kit fonts) and change the character or the word. |
| Line breaks or measured widths change between runs | Text measured at module load, before the fonts arrived | Measure inside draw, after `boot()`. |
| Blurry or soft text | `will-change` on a scaled element, fractional scale on small type, or text resting at a scale other than 1 | Remove `will-change`. Scale big type only, end every scale at exactly 1, and rest small text on whole pixels. |

## Layout and motion

| Symptom | Cause | Fix |
|---|---|---|
| `qa.py safezone` fails | A `data-key` element leaves the safe rect at the reported time | Recompose that format with `pick()`. Take `data-key` off pure decoration. |
| One format shows another format's layout | `pick()` has no key for this format and fell back to `default` | Add the format's key to the `pick()` table. |
| Motion blur smears across a hard cut | The cut is missing from `timeline.cuts` | Add its time. Sub-frames never blend across a listed cut. |
| A stutter at the loop seam | The last frame differs from the first in position or in velocity, or `loop` is false so the edge frames' blur clamps instead of wrapping | Set `loop: true`, drive looping values with `loopT`, check velocity with `springV`, then run `python qa.py loop`. |
| `unknown cue "<name>"` | A typo, or a cue missing from timeline.json | Add the cue to `timeline.cues`. Never hard-code its time in the scene. |
| `qa.py determinism` hashes differ | Something reads the clock, uses `Math.random`, carries state between frames, runs a CSS animation, or leaves canvas state (transform, `globalAlpha`) over from the last seek | Make seek(t) set everything absolutely. Take time-varying randomness from `hash1` or `noise1`, and reset the canvas at the top of every draw. |
| `render.py check` fails with "gsap lane: N animation(s) were created outside the paused root" | a `gsap.to/from` call outside `lane().tl` runs on the wall clock | add the tween to `L.tl` at a cue time; never call `gsap.to` directly in a scene |

## Lottie

references/lottie.md has the import, the lane and its rules.

| Symptom | Cause | Fix |
|---|---|---|
| `render.py check` fails with "lottie lane: expected frame F of <file>, the player shows G" | The player drew a different frame than the lane asked for. Scene code called a player method on the animation (`setSubframe(false)`, for one, rounds every fractional frame), or the file loads in Bodymovin segments, which clamp the frame to the part loaded so far | Leave the player alone: put the range in `lottie()`'s `segment` and the pace in `speed`, and let the lane park every frame. Then check the segment and fr (next row). |
| The wrong part of a Lottie plays, or it ends early or late | `segment` written in timeline frames or seconds, or the file's frame rate differs from the timeline's | `segment` is `[in, out)` in the file's own frames at the file's `fr`. docs/lottie_<name>.md gives its fps and frame count, and one pass lasts (out - in) / (fr * speed) seconds. |
| "lottie lane: N animation(s) are playing on the wall clock" (`render.py check`), or "Lottie animation(s) playing on the wall clock" (`qa.py lint`) | A `play()`, `goToAndPlay()`, `playSegments()` or `togglePause()` call, or `autoplay: true` | Remove it. The lane drives every frame from seek(t): set `at`, `speed`, `segment`, `loop` and `hold` instead. |
| `render.py check` fails with "registered outside lottie()", or with `have the class "lottie" or "bodymovin"` | `loadAnimation` in the scene, or an element with a class the player scans for and auto-plays | Mount every file with `await lottie(parent, src, opts)`, and rename the class. |
| `render.py check` fails with "lottie() is still loading: await it in setup" | A `lottie()` call without `await` | Make setup async and await every call. |
| A Lottie shows when it should be hidden, or hiding it does nothing | Its own box was hidden. The lane writes that box's visibility on every seek. | Hide a parent. |
| `capture.py lottie` stops: "couldn't find the animation file on that page" | The importer reads a LottieFiles page for its file link, best effort, and found none | Open the page, use Download > Lottie JSON or dotLottie, download the file, then pass the file and `--page <the LottieFiles page URL>`, so docs/sources.md logs the page and not only a path. |
| `capture.py lottie` rejects "expressions: N properties carry expression code (x)" | Expression code can call `wiggle()` or `random()`, which breaks determinism, and the light player doesn't run it | Find a version without expressions. Or re-run with `--allow-expressions`: those properties play their keyframes only, so read a still, and the piece must pass `qa.py determinism` with the Lottie on screen (`--t` inside its window). |
| `capture.py lottie` rejects 3D layers, text layers, an external image, an audio asset, a segmented export, an old Bodymovin format, an unreadable colour or a file over 15 MB | The importer rejects what the lane can't render deterministically from build/, and caps every file at 15 MB | Find another file. For an external image, use the `.lottie` with the image inside. |
| `capture.py lottie --map` fails: "unmapped", "not in the file", "unknown token" or "mapped to two tokens" | An explicit map must cover every colour in the file, once, with tokens from assets/brand.json | Start from the command at the end of docs/lottie_<name>.md, or from the `--map auto` suggestion, and fill in every colour. |
| `qa.py lint` WARNs on the `lint lottie` row: a file "is not logged", or "licence unknown in its newest docs/sources.md section" | Imported without `--licence`, or copied into assets/lottie/ by hand | Re-run the import with `--licence` as the page states it (the newest section counts), or fix the licence line in the newest capture section. A row in the Assets table alone doesn't clear it. Never copy a file into assets/lottie/ by hand. If the page states no licence, ask the user or pick another file. |

## Colour and encoding

| Symptom | Cause | Fix |
|---|---|---|
| Colours differ between QuickTime, Chrome and phones | Missing BT.709 tags, so each player guesses | Encode only through the engine and run `python qa.py spec`. A file re-encoded by another tool can lose the tags. |
| An editor's timeline flags the frame rate, or the clip stutters about every 33 s | A decimal `-r 29.97` in an ad-hoc ffmpeg command (ffmpeg reads it as 2997/100), or a 30.000 fps file in a 29.97 timeline | Let the engine encode, since it passes `common.fps_rational`. Render overlays at 29.97 (references/formats.md). |
| The VP9 WebM shows black, or ffprobe reports `yuv420p` | Normal. VP9 alpha rides in a side channel (ffprobe shows the tag `alpha_mode=1`), and ffmpeg's default VP9 decoder drops it. | Decode with `-c:v libvpx-vp9` placed before `-i` . Editors use the ProRes 4444 `.mov`. |

## Sound

| Symptom | Cause | Fix |
|---|---|---|
| Audio drifts against the picture | The track's tempo doesn't match the grid. At 120.25 BPM on a 120 grid the error reaches 31 ms by 15 s and 125 ms by 60 s. | Run `python beats.py analyze <track> --write` and set `stretch_to_bpm: true`. score.py writes exactly `round(dur*48000)` samples and finalize muxes with `-shortest`. |
| Every hit early or late by the same amount | `beat_offset` is wrong | `python beats.py analyze <track> --write`, or set `beat_offset` by hand. |
| The track plays at half or double speed | `measured_bpm` locked onto half or double time | Fix `grid.measured_bpm` and `bpm` by hand (references/sound.md). |
| `score.py build` writes nothing | `audio.mode` is `"none"` | Intended for captions-only pieces. Set a mode if the piece needs sound. |
| Loudness passes on score.wav but fails on the final | The AAC encode lifted the true peak past the 0.2 dB margin | Lower `audio.true_peak_db` to -1.5, rebuild the score and finalize again. |
| The voice is too loud or too quiet against the music | score.py's voice bus levels it 4 LU over the bed and ducks the music by `duck_db` | Adjust `audio.voiceover.gain_db` or `duck_db` and rebuild the score (references/sound.md, Mixing and ducking). Never mix the voice in by hand with ffmpeg. |
| `render.py check` FAILs on the voice (`qa.py all` shows the same in its `vo` row): a cue off its anchor, script.json changed, the voice file missing or not matching timeline.vo, the voice past dur, stale caption cards, `audio.mode` none, or score.wav older than the voice | The timeline and the voice disagree | Run the command the message names: `voice.py cues --write`, `voice.py clone --spend` (ask the user first) or `take <file>`, or `score.py build` (references/sound.md, Stale checks). |
| `voice.py take` stops: faster-whisper or its model is missing, or "the take does not match the script" | take works offline only. A take that matches too little of the script FAILs and changes nothing (thresholds: sound.md, The final). | Run the install or download command the message prints. For a FAIL, check it is the right file; if the speaker changed lines, edit script.json to what he said and run take again. |
| A vidIQ "WAV" fails in another tool | The file is MP3 data under a .wav name | The engine decodes it through ffmpeg. Convert it before handing it to anything else. |
| ElevenLabs fails: "no ElevenLabs key", or HTTP 401, 402 or 422 | No key saved (the message), a wrong or revoked key (401), no credits left or the plan's limit reached (402), or a prompt, length or option the API rejects (422) | No key: set the `ELEVENLABS_API_KEY` environment variable (or point `ELEVENLABS_CREDENTIALS` at a file holding `ELEVENLABS_API_KEY=...`), then run `python elevenlabs.py check`. 401: ask the user for a fresh key. 402: stop and tell the user the credits are out; never retry in a loop, and never top up or change the plan yourself. 422: read the detail in the error, shorten or rephrase the prompt, and check `--dur` (sfx takes 0.5-22 s). Never print the key. While ElevenLabs is down, fall back to vidIQ music (the user's yes first), then synth `punchy`, and flag it. The voice has no fallback service: ask the user for their take (`voice.py take`). |

## Talking-head footage

playbooks/talking-head.md has the lane.

| Symptom | Cause | Fix |
|---|---|---|
| "footage <name>: <file> changed since footage.py add" (`render.py check`, finalize) | The editor re-exported over the same path, so the size or the sha256 of its first 64 MB no longer matches what footage.py add recorded. The timecodes, the transcript and the overlay anchors may now be wrong. | `python footage.py add "<path>" --name <name>`, then `python footage.py inspect --name <name>`, then `python footage.py plan --write` and `plan-check`. Add keeps the free-space pick only when the file's first 64 MB are identical. |
| "timeline.json: vo.ref footage/<name>.words.json can't be read" | The transcript sidecar in build/footage/ is gone: the folder was copied without it, or it was deleted. timeline.json holds only the pointer. | `python footage.py inspect` (the transcript step writes it again). |
| `footage.py add` warns "has no timecode tag" | The export carries no start timecode, so timecodes count from 00:00:00;00 (00:00:00:00 off 29.97 and 59.94) at the export's first frame. | Fine when the editor's sequence starts at zero (Premiere's default). If it starts at 01:00:00;00, ask the user for an export that carries the timecode: the clip names and TIMING.md would otherwise sit an hour off. |
| plan-check FAILs "density N overlays in the minute from ...", "density N overlays in D s (R a minute)" or "<id> overlaps hold <id>" | Too many overlays in a rolling 60 s window (the limit is 7), or a drawn overlay sits on a line the plan holds clean. A clip under a minute is judged by its rate, so three overlays in a 20 s clip count as 9 a minute. | Cut or merge overlays, or move the drawn one off the hold, in `timeline.overlays`. Then `python footage.py plan --write` and `plan-check`. On a very short clip the rate can FAIL a plan that looks right on screen: raising `qa.overlays.max_per_min` in timeline.json is the escape, and it needs the user's okay first. |
| The composite has no sound | Either the export has no audio stream (footage.py add warned, and set `audio.mode` to `none`), or `audio.mode` is on but `audio/score.wav` was never built or is older than `audio/footage_<name>.wav` | No audio stream: ask for a re-export with audio, then `python footage.py add "<path>"` again. Stale or missing score: `python score.py build`. Either way, `python finalize.py --targets composite` after. |
| "an overlay clip has the wrong frame count" (`qa.py all` or finalize: "N frames != M for [in, out)") | The overlay moved or changed length after its clip was rendered, so the clip on disk is the old range | `python render.py overlays --only <id>`, then finalize again. Re-render after every move: the clip name carries the in timecode. |
| `qa.py text` FAILs on the captions over the footage ("contrast 1.4:1" on a caption word) | White caption words sit straight on a bright part of the picture: a wall, a window, a white shirt. A shadow never fixes it; the contrast has to come from a solid shape. | Check `captions.plate` is `true` in timeline.json (footage.py inspect sets it for every footage piece), then render again: the plate changes no card. If it still FAILs, move `captions.y` off the bright area. Never lower `qa.text.contrast_fail` without telling the user. |

## Speed, disk and setup

| Symptom | Cause | Fix |
|---|---|---|
| Slow renders | Captures scale with frames times `subframes`: 15 s at 30 fps with 8 sub-frames is 3,600 screenshots. Heavy CSS filters crawl in software rendering, and 4K costs about 4x. | Read `out/render_log.json`. Iterate on stills, sheets and drafts (half scale, one sub-frame). Re-render only the changed seconds with `--from A --to B --keep-frames`. |
| The disk fills with frames | `--keep-frames` runs left `out/frames_*` behind | finalize deletes frames unless told not to. Remove stale `out/frames_*` folders, since they regenerate. A pre-skill build left 2.2 GB in `build/_frames_*`. |
| new_project.py refuses to scaffold | The folder already holds a project | A new piece gets a new folder. To refresh an existing project's engine, run `new_project.py --update-engine --dir <project>`. It refreshes the scene.html shell and leaves scene.js, scene.css and timeline.json alone. |
| new_project.py rejects the brand | No kit exists under that name, and the error lists the kits that do | Build the kit from the intake capture (tokens.json plus fonts) first, or pick a listed kit. |
| A piece the user already approved FAILs `qa.py text`, `energy`, `sync` or `lint` after `--update-engine` to 0.2.0 | Engine 0.2.0 added these measured checks, and the approved piece never ran them | Classify each flag. Mark intended choices with `data-qa-ignore` or `data-qa-ok`, or list the moment in the timeline's `qa` settings (critique.md, QA settings and markers), and tell the user about every flag that is real. Never redesign an approved piece to pass. |

## Flash frames

Renders once produced a random over-bright, over-saturated frame, caused by GPU compositing in headless Chrome. The fix has two layers. Chrome renders in software (`--disable-gpu --disable-gpu-compositing` in every capture's launch args), and the renderer averages each frame from sub-frames, compares their mean levels and re-shoots any outlier. `qa.py flash` is the last net: it scans a finished video for single-frame luminance spikes. Never turn the GPU back on to speed up a render.

Not every flag is the GPU. Pull the frames around the flagged one (`ffmpeg -i out/video_<fmt>.mp4 -vf "select='between(n,F-3,F+3)',scale=360:-1,tile=7x1" -frames:v 1 out/flashcheck.png`) and Read them. If they show a real move, such as a large dark or saturated panel sweeping across the frame in three frames or fewer, the move is too fast. Give it a softer spring (snappy to default) and start it earlier so it still lands on its cue. Example: a website sheet dismissed on snappy swept its green hero across a phone mock-up in three frames (spike 7.6). On default it spread over seven frames and passed.

## Fonts

stage.js registers every kit font with the FontFace API under the kit's own family names and exposes them as `--f-<role>`: `--f-display`, `--f-body`, `--f-display_roman` and so on. Use the variables, and build canvas font strings from them too. A hand-typed family can match the wrong file, or a copy installed on the machine. The Raleway variable fonts are the trap: their internal family name is "Raleway Thin" (only the typographic family field says "Raleway"), so anything that resolves fonts by name can land on the Thin master.

`render.py check` fails when a font listed in `boot({ fonts })` doesn't load. A missing glyph fails nothing, because the browser quietly borrows it from another font. Some kit fonts (the example kit's Hanken Grotesk among them) have no ʻokina (U+02BB) and no kahakō vowels, so look at every word with unusual diacritics in a still.

## Legacy scenes

Scenes built before the skill don't follow the `seek(t)` contract. Never edit older project folders. Copy the scene into a new project and describe it with a `legacy` block in timeline.json:

| Scene type | `seek_fn` | `query` | Also |
|---|---|---|---|
| Older ad scene with a global `render` function | `render` | `aspect={fmt}&w={w}&h={h}` | `shutter_phase: "forward"`, 8 sub-frames, 30 fps. |
| Older single-canvas bumper with `renderFrame` | `renderFrame` (one canvas) | none | 1920x1080, 31 s, shipped at 60 and 30 fps without motion blur. Not yet tested with the legacy block, so run `render.py check` first. |

The renderer loads a legacy scene from file://, where it was built and shipped, so its relative URLs and file:/// references behave as they did. Over http they don't: a scene that loads a font with `local('Name')` first and a file:/// fallback second makes Chrome log that fallback as a console error over http even though the font resolves, which fails the render.
