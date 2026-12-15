# QA and delivery

Numbers first, then eyes, then someone else's eyes. Nothing is delivered until all three are done.

## 1. Machine checks (run from `scripts/`)

| Check | Command | Pass |
|---|---|---|
| Page health + determinism, frame cost, motion, smoothness, blank frames, text framing | `node render/qa.mjs <project>` | exit 0; read `qa/qa.md` |
| Every on-screen text stays long enough to read | `node render/readcheck.mjs <project>` | exit 0 |
| Speech matches the script | `PY tts/asr_check.py lines.json voices/` | exit 0 |
| Graphics stay out of the subtitle band (light, clean backgrounds; `--dark` for dark ones) | `PY tools/subzone_gate.py <no-subs render>.mp4` | exit 0, or every hit looked at |
| Loudness | `ffmpeg -i film.mp4 -af ebur128=peak=true -f null -` | about -14 LUFS, true peak <= -1 dB |
| Sound sync and balance on the final file ([sound-voice-music §3](../sound/sound-voice-music.md)) | `PY render/audio_qa.py film.mp4 <project>/events.json` | exit 0: hits 0-2 frames after the picture, 3+ dB over the bed, most energy in 200 Hz-6 kHz, true peak <= -1 dB |
| Reveals and draw-ons do not blink (change-then-revert blocks) | `python3 tools/flicker-check.py clip.mp4 --t1 9` (in `scripts/picturebook/`; works on any clip) | 0 frames; a moving page-curl edge is a known false positive, so check those times by eye |
| Watercolour stills: purple drift, bare paper along the bottom | `python3 tools/check-stills.py "stills-code/*.png"` (in `scripts/picturebook/`) | purple < 0.5 %; bottom paper about 0 on wides (cards are mostly paper by design) |
| Black / frozen frames | `ffmpeg -i film.mp4 -vf blackdetect=d=0.1:pix_th=0.05 -an -f null -` | none unintended |
| Final voice | whisper again on the final mix (if narrated) | lines intact under the music |

How to read `qa.md` (rules of thumb, not laws): motion 0.5-8 % per sample pair looks alive for most shots; still
pairs > 40 % reads as stutter; any jump = look at that frame (a deliberate beat flash is fine); determinism must say
`ok` everywhere; text leads (cut by the edge, in the subtitle band, overlapping) are places to look, not failures.
`qa.mjs` cannot see problems inside the skipped first part of each shot or inside transitions: the contact sheets
and 0.2 s strips cover those.

## 2. Your own eyes

1. **Contact sheets:** a frame every 1-2 s (`node render/still.mjs <project> --range 0:<dur>:1.5`), tiled with
   `PY render/sheet.py sheet.jpg <project>/stills/*.jpg --cols 6`. Two full passes: once for story, once for craft.
2. **0.2 s strips of every key action** (hand-overs, falls, hits, stands, turns, character extremes) at 2x zoom.
   Look for: lines breaking at joints, hands passing through the head, feet sliding, pops between poses.
3. **One viewing at full speed with sound.** Is anything too fast to read? Does every action have a sound?
   Are the silences there?
4. **Against the brief:** the logline, the stills the user approved, the sound design table row by row.

5. **Around every hit, a contact sheet every 0.1 s** (about 0.3 s before to 0.5 s after): take, shake, flash and
   pop-word must read as one event.
6. **The first and last frame of every shot**, at full size: pushes that crop text, props that swap, poses that pop.
7. **A frame-cost budget:** log ms/frame on test sheets and multiply by the frame count before the full render.
   For example, the painted brush style ([painted-brush](../styles/painted-brush.md)) is about 2.5 s/frame typical and 4.5 s
   at most on an RTX 3080. Fix an expensive shot before rendering the film.

## 3. Independent review pass

Before delivery, give the finished MP4 (and only that, plus the brief) to an agent that did not make it. It reports
problems with timecodes: unreadable moments, motion that's too fast, broken lines, sync drift, subtitles over the
subject, logic or number errors, anything confusing. Long films get two reviewers. For each problem record
timecode -> root cause -> change -> re-check; keep regressions separate from new findings. If the same class of
problem survives three rounds and two different fixes, go back to the material or the engine instead of patching.

## 4. Freeze and deliver

When the user picks a version, freeze code, timeline, mix and subtitles together; keep candidates in the project and
never overwrite an approved version without asking.

Deliver in the project folder:

- `<name>.mp4` (24 fps, about -14 LUFS) and `poster.jpg` (a strong frame, not the first one);
- `<name>.srt` when there is narration, dialogue or subtitles;
- when the user watches on a phone, a small copy `<name>-phone.mp4`:
  `ffmpeg -i <name>.mp4 -vf scale=960:-2 -c:v libx264 -profile:v main -crf 26 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart <name>-phone.mp4`
  (about 8 MB for 2 min);
- `TREATMENT.md`, `qa/qa.md`;
- `CREDITS`: every third-party asset (voice engine, sample libraries, fonts, images) with source and licence
  (`sampler.credits(names)` for instruments);
- the source with a one-command `build.sh` (see [../../templates/example-film/build.sh](../../templates/example-film/build.sh)).

Tell the user where the folder and the film are, what `CREDITS` covers, that they are responsible for material they
supplied, and one or two honest notes on what could still be better.

## 5. Feed lessons back

After each film, note what worked and what broke as: symptom -> root cause -> fix -> how it was verified. Generic
lessons belong in [pitfalls.md](pitfalls.md) or the relevant reference; checks a machine can do belong in
`render/qa.mjs`. Project-specific feedback stays in the project.
