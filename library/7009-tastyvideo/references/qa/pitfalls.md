# Pitfalls and troubleshooting

## Picture

| Symptom | Cause | Fix |
|---|---|---|
| Lines break / gaps open at shoulders, elbows, knees | character built from separate pieces or cut-out puppet parts | one continuous outline per layer from a skeleton: outline pass at w + 2lw, then fill pass, round joins ([characters-and-rigs](../animation/characters-and-rigs.md)) |
| A stray line stays behind when the head turns | the cut-out mask of one part caught the neighbour's edge (e.g. the chin's bottom line inside the body piece) | remask with margin, or redraw as a rig |
| "The arm is bent backwards": every forward reach has its elbow up and behind the shoulder | two-bone IK solved on the wrong side (`bend` sign) | the forearm folds toward the facing side: with `ORIG.ik2` that is `bend = -f` for arms; check a writing and a phone-holding pose at full size ([dark-motivational §4](../styles/dark-motivational.md)) |
| Seated hand floats over the desk, its arm hidden | the shoulder sits at desk height, so a correct elbow drops behind the desk | raise the seat (hip) until the shoulder is well above the desk top and reach further across it, so the forearm rests on the desk |
| Arms read as thumbs sticking up out of the body | the arm's outline wraps its shoulder end | between the outline and fill passes, cover the shoulder end with a body-coloured disc so the arm grows out of the body |
| Arms go through odd angles when standing up / hands slip behind the head | pose switched or interpolated through a bad intermediate; shoulder order wrong | keyframe the arm path explicitly; abduction then flexion; check extremes at 2x |
| Viewer says "too fast" | motion cycles and holds shorter than reading time | halve the speed; cycles ~1-1.5 s; text holds letters / 15 + 1.5 s |
| Loop jumps at the seam | a periodic motion doesn't complete a whole number of cycles in the loop | period = loopLength / n for every loop, including blinks and noise phases |
| Frames flicker in the final render but look fine in preview | non-determinism: `Math.random`, `Date.now`, state carried between frames, caches keyed on content | seed everything, no frame-to-frame state, `g.reset()` scratch contexts; `qa.mjs` determinism must say ok |
| A draw-on / reveal flashes in the first seconds, "not like natural drawing" | RNG called inside a loop whose length grows with progress; screen-fixed reveal masks over moving actors; big colour bands | fixed RNG counts; masks anchored to the object; ink grown along recorded paths, washes bled from wet spots, pixel-identical hand-over ([pen-watercolor-picturebook §3](../styles/pen-watercolor-picturebook.md)); `flicker-check.py` = 0 |
| Character poses snap from key to key | params switched at the key time | tween params with a `blend` per key, quantised in-betweens, continuous params instead of modes ([characters-and-rigs](../animation/characters-and-rigs.md), [pen-watercolor-picturebook §6](../styles/pen-watercolor-picturebook.md)) |
| Watercolour drifts purple / violet | many very-low-alpha wash layers round toward violet in 8-bit; night blues mixed toward violet | each wash layer alpha >= 0.06; fewer, stronger layers; night blues toward teal; check purple share on stills ([pen-watercolor-picturebook §4-5](../styles/pen-watercolor-picturebook.md)) |
| Whole-frame shimmering | a texture or brush pass re-seeded every few frames | keep positions fixed; animate the direction field continuously; boil only line art |
| Zoom gets blurry | a rendered bitmap was scaled up | redraw the world through `CAM` each frame |
| An iris / spotlight drifts off its subject | screen coordinates typed by hand | one world-to-screen function (`CAM.toScreen`) |
| Transition reads as a plain wipe | too short; in-out easing hides both ends | 0.45-0.5 s for complex transitions; time by the visible part |
| Beat accent feels late ("sound first, picture after") | accent applied only to the incoming layer, which is not visible yet | apply the accent to both layers (`enter.shock`) |
| Black holes in the video | `destination-out` on the shot canvas leaves transparency (black in MP4) | cut holes in an offscreen canvas, then `drawImage` it |
| Pattern composite wipes itself out | several `source-in` passes clear each other | draw all patterns into one scratch, then `source-in` once against the silhouette |
| Texture over a character washes it out | `source-atop` with a paper colour | texture layer `destination-in` the silhouette, then `multiply` back |
| Self-drawn glyph has holes | two opposite-wound strokes in one path cancel under nonzero | fill each component separately |
| `putImageData` ignores camera / transition clip | it bypasses transforms and clips | write to an offscreen canvas, then `drawImage` |
| Small objects unreadable | drawn at "natural" size | make props bigger than feels right; subject >= 1/3 of frame height at key moments |
| Too dark to read / colour on same colour | night scene done as "dim everything" | dark wall + one warm light source; contrast between subject and background |
| Night scene muddy or violet; characters lost in it | blues mixed toward violet; no rim light | teal-blue palette, warm additive glow for the light source, a cool tint on the actors, teal rim on silhouettes ([pen-watercolor-picturebook §5](../styles/pen-watercolor-picturebook.md)) |
| Bare paper strip at the bottom of a wide, or in portrait | ground layer ends just below the landscape frame | extend skies far up and ground far down for every framing; check bottom rows on stills |
| Text falls back to another font on another machine | glyph missing in the font file | `U.assertGlyphs(font, text)` at init; self-host and subset fonts |

## Sound

| Symptom | Cause | Fix |
|---|---|---|
| Voice buried or pumping | TTS peaks; balanced by peak instead of RMS | compress voice first, then voice ~10 dB above music by RMS; duck music |
| Muddy, boomy mix | synthetic bass and low pads | 20-120 Hz about -3 dB vs the rest, no pads below MIDI 48, add bass harmonics |
| Hits drift off the picture | sounds placed by hand | drive foley from `window.EV` (`render/events.mjs`) |
| Speech check keeps failing on a correct line | names, numbers, homophones | listen; if right, set the line's `asr` field to what Whisper writes |
| An edge-tts line ends early, or "No audio was received" | the online stream dropped mid-sentence | retry until the word boundaries cover >= 90 % of the words ([sound-voice-music](../sound/sound-voice-music.md)); write LRC and subtitles from real clip durations |
| A processed character voice (pitched down, growl) is not understood | effect layers stacked at full strength erase consonants | add layers one at a time with `asr_check.py --model small.en` running; back off before rewriting lines; rewrite lines TTS cannot say ([dark-motivational §5](../styles/dark-motivational.md)) |
| The beat feels weak though the drums are loud | pads and bass fill the kick's band | `beats.pump()`: duck the score under every groove kick; a kick with a 180 Hz knock for phones |
| Film misses -14 LUFS / true peak goes positive after mux | loudness range > 11 LU, so loudnorm's second pass goes dynamic | glue-compress the mix and master it to about -14 LUFS, LRA <= 10, TP <= -1.5 dB before `mux.sh` (`beats.glue`, `beats.master`) |
| `tts.py` cannot find espeak data | the venv path is too long (> 159 bytes) | keep the skill under a short path; recreate the venv there |

## Render and environment

| Symptom | Cause | Fix |
|---|---|---|
| Render is very slow | slow CPU-only machine, WebGL falls back to software | on that machine do stills, QA and clips of a few seconds; long renders on a fast machine with a GPU |
| `window.READY never became true` | a script error before READY, a font or image that never loads | `node render/still.mjs <project> 0` prints page errors; open the page in a normal browser |
| `the page needs /lib/... but the server answered 404` | wrong path | library files use absolute `/lib/...`, project files relative paths |
| `another render is already writing ...` | two renders share one `--out` | give each version its own `--out`; delete a stale `.lock` only if no render runs |
| Inline PowerShell sent to a Windows machine loses `$variables` / runs something else | the calling shell expands or strips `$...` inside double quotes | write the commands to a `.ps1` file, copy it over, run `powershell -NoProfile -ExecutionPolicy Bypass -File x.ps1` ([pen-watercolor-picturebook §8](../styles/pen-watercolor-picturebook.md)) |
| Colours shift between preview and MP4 | range / matrix tags | default full-range output; `TV_COLOR=bt709 sh render/mux.sh ...` for limited-range BT.709 |
