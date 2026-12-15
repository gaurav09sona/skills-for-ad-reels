# Formats and export

One timeline renders every format. Compose each format for itself with `pick()` and never crop one format out of another. Pixel sizes and safe rects live in `formats.json` (copied into build/). This page says which destination gets which files, and why the export settings are what they are.

## Format keys (formats.json)

| Key | Pixels | Safe rect x, y, w, h | The rule behind the rect |
|---|---|---|---|
| 4x5 | 1080x1350 | 54, 135, 972, 1080 | Logo, headline and faces stay inside the centre 1080x1080, because Marketplace and Explore crop 4:5 to a square. Backgrounds fill the whole frame. |
| 9x16 | 1080x1920 | 65, 269, 950, 979 | x 65-1015, y 269-1248. The top 14% holds the profile and header UI, the bottom 35% the caption and CTA, the right edge the like and share icons. Only decoration sits outside. |
| 1x1 | 1080x1080 | 54, 54, 972, 972 | 5% margins. |
| 16x9 | 1920x1080 | 96, 54, 1728, 972 | Title-safe 90%. |
| 16x9-4k | 3840x2160 | 192, 108, 3456, 1944 | The 16x9 layout at 2x. Renders about 4x slower. |

Meta's own spec asks for less on 9:16: clear 250 px at the top, 340 px at the bottom and 115 px on the right. The engine uses a stricter band. `python qa.py safezone` checks every `data-key` element against the rect every 0.25 s.

## Destinations

| Destination | Format | fps | Length | Audio | Video | Target | Files in deliver.dir |
|---|---|---|---|---|---|---|---|
| Meta Feed (Facebook, Instagram) | 4x5 | 30 | 15-30 s, hook in 2 s | AAC 192k, 48 kHz stereo, -14 LUFS | H.264 High, CRF 14 | meta | `<base>-feed-v<N>.mp4`, `<base>-feed-v<N>-thumb.png` |
| Reels and Stories | 9x16 | 30 (a footage piece keeps the footage's 29.97) | the feed edit, reframed | as above | as above | meta | `<base>-story-v<N>.mp4`, `<base>-story-v<N>-thumb.png` |
| Square feed, LinkedIn | 1x1 | 30 | the feed edit, reframed | as above | as above | meta | `<base>-square-v<N>.mp4`, `<base>-square-v<N>-thumb.png` |
| YouTube | 16x9 | 30 | per piece | -14 LUFS | as above | youtube | `<base>-16x9.mp4`, `<base>-16x9-thumb.png` |
| YouTube overlay kit | 16x9-4k, `alpha: true` | 29.97 | stings about 6 s, lower thirds hold 4-6 s | picture only | ProRes 4444 + VP9 with alpha | overlay | `<base>-16x9-4k-alpha.mov`, `<base>-16x9-4k-alpha.webm` |
| Sunday screens | 16x9 | 60, plus a native 30 | bumpers about 30 s | -16 LUFS | H.264 High, CRF 14 | church | `<base>-16x9-1080p60.mp4`, `<base>-16x9-1080p30.mp4`, `<base>-Title-Slide-1920x1080.png` |
| Landing-page loop | 16x9 or the slot's shape | 30 | 8 s, seamless | muted | H.264 CRF 20 + VP9 | web | `<base>-<fmt>-web.mp4`, `<base>-<fmt>-web.webm`, `<base>-<fmt>-poster.jpg` |
| Phone preview | any | as the master | full length | AAC 96k | H.264 CRF 28, 540 px wide | phone-preview | `<base>-<fmt>-phone-preview.mp4` |

`<base>` is `deliver.basename` and `<N>` is `deliver.version` (default 1). Files land in `deliver.dir`, which defaults to `..`, the project folder top. Every finalize run also writes `out/poster_<fmt>.png` and `out/contact_<fmt>.png`, appends flash, loudness and spec results to `docs/qa_report.md`, writes a deliverables `README.md` (file list with specs, re-render commands, engine version, date) and deletes `out/frames_*` unless you pass `--keep-frames`.

## What new_project.py sets per piece type

| Type | dur (s) | fps | Formats, primary first | Sub-frames | Audio | LUFS | Targets |
|---|---|---|---|---|---|---|---|
| meta-ad | 15 | 30 | 4x5, 9x16 | 8 | synth, punchy | -14 | meta, phone-preview |
| sermon-bumper | 30 | 60 | 16x9 | 4 | synth, cinematic | -16 | church, phone-preview |
| product-reel | 30 | 30 | 16x9, 9x16, 4x5 | 8 | synth, punchy | -14 | youtube, meta, web, phone-preview |
| youtube-kit | 6 | 29.97 | 16x9-4k (`--alpha` for overlays) | 8 | synth, punchy | -14 | youtube, overlay |
| explainer | 60 | 30 | 16x9, 9x16 | 8 | synth, ambient | -14 | youtube, phone-preview |
| loop | 8 | 30 | 16x9 | 8 | none | -14 | web (`loop: true`) |
| talking-head | 60 | 29.97 | 9x16 (footage.py add sets it from the export) | 4 | none until footage.py add (then voice) | -14 | composite, srt (long-form: overlays, srt) |

For meta-ad and product-reel, `synth, punchy` is only a placeholder bed, and so is the explainer's `synth, ambient`: the real music comes from ElevenLabs (references/sound.md, Which bed). meta-ad's `poster_t` is 1.5 s (clamped inside the film). `--vo` adds `srt` to any type's targets.

These are starting values. Change timeline.json when the brief says otherwise, and log the change in docs/brief.md.

The explainer scaffold leaves `meta` out of its targets, because Meta's feed and story placements want 4x5 + 9x16 pairs and the youtube target delivers 16x9 formats only. For a Reel, add `meta` to `deliver.targets` in timeline.json: finalize names the 9x16 file `<base>-story-v<N>.mp4` and the 4x5 file `<base>-feed-v<N>.mp4`. A Reel that runs as an ad needs both, so scaffold it with `--formats 9x16,4x5`. A 9x16-only Reel that never runs as an ad gets the story file alone.

## Meta

- Every concept ships as a pair: one 4:5 feed master and one 9:16 vertical master, the same edit reframed. Check your brand's Meta spec: a common rule is that an ad doesn't get built when only one file arrives.
- Assume the ad account has auto-crop, uncrop and AI edits turned off. The file you export is exactly what runs.
- For a typical Meta account, skip 1:1-only and 16:9 assets. The 4:5 master covers square crops, and no placement in that setup uses 16:9. Add `1x1` for LinkedIn or an account that asks for it.
- 4:5 is the primary cut. On one past campaign, Feed carried 87% of impressions and 67% went to people 55 and over. Check your own account's placement split.
- Burn the captions in. Most delivery is sound-off.
- The hook builds in fast (house-rules.md), so the thumbnail is never frame 0. The `-thumb.png` is the still for the thumbnail picker at upload and comes from `poster_t`: a finished frame, 1.5 s by default for a meta-ad, rendered without caption cards. Using frame 0 is retired.

Naming follows a common convention: `[funnel]-[concept]-[feed|story]-[v#].[ext]`. Set `deliver.basename` to `[funnel]-[concept]`, lowercase with hyphens (for example `tofu-checkup`), and finalize adds `-feed-v1` and `-story-v1`. Examples: `grant-video7-feed-v1.mp4` and `social-still5-story-v1.png`. A new cut of a running ad gets a new `deliver.version`, so a live file is never overwritten. Pieces made before the engine may not follow the pattern.

## YouTube

- Stand-alone pieces render 16x9 at 30 fps. Anything an editor cuts into your camera footage renders at 29.97 (see Frame rates).
- YouTube allows end-screen elements only in the last 5-20 s of a video at least 25 s long. When a piece ends a video, keep that window clear where the elements will sit (formats.json says the lower right) and confirm the layout with whoever adds the end screen.
- On-screen text is also spoken at that beat in the video (taste.md).

## YouTube overlay kit

- 3840x2160 at 29.97 (exactly 30000/1001) with `alpha: true`. Record the camera at 3840x2160 at 29.97 so overlays line up with the camera timeline frame for frame. Confirm the editors cut at that spec and note it in taste.md.
- The ProRes 4444 `.mov` (`prores_ks` profile 4444, `yuva444p10le`) is the editors' file: Premiere Pro, DaVinci Resolve and Final Cut Pro read its alpha. Record which editor software your team cuts in once in taste.md.
- The VP9 `.webm` (`yuva420p`) keeps its alpha in Chrome and in OBS media sources. Most desktop players ignore the alpha and show black wherever the frame should be transparent (troubleshooting.md).
- The alpha files carry picture only. If the kit has a sound, hand the editor `audio/score.wav` with it.
- Type minimums double at 4K: lower-third names at least 96 px and titles at least 60 px (house-rules.md gives 48 and 30 at 1080).

## Talking-head footage

- `python footage.py add <video>` sets the timeline from the editor's export: fps, dur, format, audio and targets (playbooks/talking-head.md). The overlay format follows the footage: 1080x1920 gives `9x16`, 1920x1080 gives `16x9`, 3840x2160 gives `16x9` too.
- 3840x2160 footage gets 1920x1080 overlays (`16x9`), which Premiere scales 200% with "Set to Frame Size" (TIMING.md says so). `--overlay-res 4k` renders `16x9-4k` instead, at about 4x the cost, for an editor who wants native 4K clips.
- 29.97 timecode is drop-frame, written with a semicolon (`01:00:00;00`): frame numbers 00 and 01 are skipped each minute except every tenth. Clip names and TIMING.md use it, because Premiere counts that way.
- The timeline stores `fps` as 29.97, and ffmpeg gets 30000/1001 (the section on frame rates below). Footage pieces keep the footage's rate even at 9x16.
- A 9:16 footage piece renders with alpha and finalize composites it over the footage, so the Reel's file name is `<base>-9x16-v<N>.mp4`. Long-form delivers an `overlays/` folder of ProRes 4444 clips plus an `.srt`, never a composite.

## Sunday screens

- Render each rate natively: `python render.py final` for 60 fps, then `python render.py final --fps 30 --tag 30fps`. finalize.py turns `video_<fmt>_30fps.mp4` into the 1080p30 file. Each rate gets motion blur from its own shutter. A 30 fps file made by dropping every other 60 fps frame carries half the blur it needs, and motion strobes.
- The tech team plays the 60 fps file, or the 30 fps file when the playback system or switcher runs 29.97 or 30 (playback notes). Which system the room runs: confirm in intake.
- The title slide PNG is the frame at cue `title_slide`, or at `poster_t` when that cue doesn't exist. It goes on the stage screen during the sermon.
- -16 LUFS so the bumper plays at the walk-in music level (sound.md).
- Stay at 1080p unless the venue needs 4K.
- Ship a `PLAYBACK-NOTES.md` beside the files, like a church bumper's: which file to play, length, how it opens and ends, when to fire it, when to cross-fade to the pastor, a cue sheet, the audio level, and one run-through on the room speakers and screen before Sunday.

## Landing-page loops

- Set `loop: true`. `python qa.py loop` compares the first and last frames and, once a final exists, builds `out/loop_check_<fmt>.mp4` (the film played twice) so you can check the seam.
- Muted MP4 at CRF 20 plus a VP9 WebM. Browsers autoplay video reliably only when it's muted. List the WebM source first and the MP4 as the fallback.
- The poster JPG shows while the video loads. A site that honors reduced-motion settings shows some visitors only the poster: make it a complete frame.
- Site media usually lives on a CDN or object store. Uploading is a separate step and needs the user's yes.

## Drafts and phone previews

- `python render.py draft` writes `out/draft_<fmt>.mp4`: half scale, at most 30 fps, no motion blur, CRF 23 veryfast, muxed with `audio/score.wav` when it exists. It goes to the user with SendUserFile for the pacing and sound check.
- The `phone-preview` target writes a 540 px wide copy of each final (CRF 28, AAC 96k), small enough to send for sign-off.

## Encode settings

| Setting | Value | Why |
|---|---|---|
| Codec | libx264, `-profile:v high`, `yuv420p` | What every platform, phone and church playback machine decodes. |
| Quality | `-crf 14 -preset slow` | Meta and YouTube re-encode every upload, and a near-transparent master survives that second encode. Flat brand colour and soft gradients band first. A 15 s 4:5 master came out at 5.2 MB at CRF 14, so file size never forces a higher CRF. |
| Tuning | `-tune animation` | x264's tuning for flat colour fields and hard edges, which is what motion graphics are made of. |
| Colour | BT.709 primaries, transfer and matrix, tv range, written to the stream and the container | An untagged file makes every player guess, and the guesses differ. Bold Blue then shifts between QuickTime, Chrome and phones. |
| Start | `-movflags +faststart` | The index sits at the front, so playback starts before the download ends. |
| Audio | AAC 192 kb/s, 48 kHz, stereo | 48 kHz is the video standard and the rate score.py renders. Sources at 44.1 kHz get resampled on load. |

`yuv420p` stores colour at half resolution in each direction. Small saturated type, such as blue on a dark canvas, softens first. Judge it in a still pulled from the final MP4, not in the PNG frame.

The pre-skill pipelines missed the colour tags. Earlier files reported a BT.709 matrix with unknown primaries and transfer, or an sRGB transfer and an unknown matrix. The engine's filter chain (`setparams` plus `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709`) writes all four tags, and `python qa.py spec` fails any file missing one.

## Frame rates

- `fps` in timeline.json is an integer or an NTSC rate: 23.976, 29.97 or 59.94. The engine passes `common.fps_rational(fps)` to ffmpeg, which turns 29.97 into exactly `30000/1001` (59.94 into `60000/1001`, 23.976 into `24000/1001`).
- Never type `-r 29.97` into an ad-hoc ffmpeg command. ffmpeg reads it as `2997/100`, a rate no editing timeline uses.
- Use 29.97 for anything an editor cuts into the user's footage. A 30.000 fps clip in a 29.97 timeline drops a frame about every 33 s, the same stutter a mismatched screen recording gives.
- Use 30 for Meta (its spec asks for 30 fps), stand-alone YouTube pieces and web loops. A piece built on footage keeps the footage's rate, even a Reel: footage.py add copies it (29.97 for OBS and Premiere exports), and a 30.000 composite over 29.97 footage drops a frame about every 33 s.
- Church bumpers render at 60 with a native 30 cut, as above.

## Flashing

- No more than three flashes in any one second (WCAG 2.3.1). A flash is a large brightness swing that goes and comes back. WCAG sets a stricter limit for saturated red.
- Beat-synced pulses add up fast. A full-frame brightness pulse on every eighth note at 120 BPM is four flashes a second. Pulse small elements, or pulse on beats and bars.
- No full-frame white flashes in church rooms (house-rules.md).
- `python qa.py flash` hunts single-frame luminance spikes, which are render glitches (troubleshooting.md). It doesn't judge designed flashes. Check those by eye in `python render.py strip --at <t>`.

## Export commands (inside build/)

| Need | Command |
|---|---|
| Every format at the timeline's fps | `python render.py final` |
| One format | `python render.py final --fmt 9x16` |
| A second frame rate, such as the church 30 fps cut | `python render.py final --fps 30 --tag 30fps` |
| Re-render a few seconds (needs frames kept by an earlier `--keep-frames` run) | `python render.py final --from 4.0 --to 6.5 --keep-frames` |
| Mux, export every target, write the README | `python finalize.py` |
| One target only | `python finalize.py --targets meta` |

## Checking a deliverable

`python qa.py spec <file|all>` prints the ffprobe table and checks size, fps, duration, the four BT.709 tags and 48 kHz stereo AAC. `python qa.py loudness <file|all>` checks integrated loudness within 0.5 LU of the target and true peak within 0.2 dB of the ceiling. `python qa.py all` runs everything and writes `docs/qa_report.md`.

To add a format, give it a key, pixels, a safe rect and a one-line `note` naming the platform rule behind the rect, in the project's `formats.json`. Add it to the skill's `engine/formats.json` as well when it will recur.
