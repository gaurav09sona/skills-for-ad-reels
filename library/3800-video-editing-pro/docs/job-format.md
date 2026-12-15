# Job format reference

A job is one JSON file (`//` and `/* */` comments and trailing commas allowed) that describes a timeline. The same
file renders with **ffmpeg** (`scripts/ffbuild.py`) and, through `scripts/vegas_prep.py`, with **VEGAS Pro 19**
(optional `vegas-pro-19` skill). Machine-readable schema: [`schema/job.schema.json`](../schema/job.schema.json).
Validate any job with `python scripts/vep.py validate job.json` (errors carry JSON paths, e.g. `$.tracks[2].events[0].length`).

Times are seconds. Paths are relative to the job file. Tracks are listed **top first** (the first track is drawn
over the others). Colours are `#RRGGBB` or `#RRGGBBAA`.

## Top level

| Key | Type | Meaning |
|---|---|---|
| `name` | string | short name (used for the .veg name by `vegas_prep.py`) |
| `extends` | string \| [string] | base job(s) deep-merged under this one (objects merge, lists and values replace) — see `templates/` |
| `vars` | object | defaults for `${NAME}` placeholders in any string; **environment variables win** (e.g. `VEP_MEDIA`, `VEP_OUT`) |
| `formats` | [string] \| object | output formats: `16x9` 1920×1080, `9x16` 1080×1920, `1x1`, `4x5` 1080×1350, `4k`, `9x16-4k`, `21x9`. As an object, each value is an override merged for that format; a value with `"base": "16x9"` defines a **derived format** (same timeline as the base, own overrides and output name), e.g. `"youtube-4k-upload": {"base": "16x9", "render": {"resolution": "2160p"}}` |
| `byFormat` | object | on **any** object (job, track, event, title item…): `{ "9x16": { …overrides… } }` |
| `only` | string \| [string] | on any track/event/item: keep it only for these formats |
| `project` | object | `width`, `height` (even), `fps` (default 60), `sampleRate` (48000), `title`. A format sets width/height |
| `look` | string \| object | colour + texture grade applied under captions/titles — see [Looks](#looks) |
| `tracks` | [track] | the timeline (top first) |
| `markers` | [{`t`, `label`}] | chapters in the MP4 when `render.includeMarkers` is true; markers in the .veg |
| `regions` | [{`start`, `length`, `label`}] | VEGAS only |
| `render` | object | output — see [Render](#render) |
| `renders` | [render] | VEGAS: several outputs from one start-up |
| `veg` | string | VEGAS: save the editable project here |

| `language` | string | `en`, `es`, `pt`, `fr`, `de`, `it`: default call-to-action words of end cards |
| `socials` | object | `{youtube, tiktok, x, twitch, discord, instagram, kick: "@handle", website: "site.com"}` for end cards |
| `style` | string | edit style: `gaming`, `pvp`, `montage`, `trailer`, `kinetic`, `lyric`, `corporate`, `tutorial`, `vlog` — end-screen variant, beat-fx preset, > 1x gameplay rule ([motion.md](motion.md)) |

## Tracks

Common keys: `type` (`video` default, `audio`, `captions`, `titles`, `effects`, `ass`), `name`, `mute`, `byFormat`, `only`.

- **effects** track: `items` of effects or `{"auto": "music.beatmap.json", "preset"}` — [motion.md](motion.md#effects-track-adjustment-layer), [beat-editing.md](beat-editing.md)
- **ass** track: `file` (a .ass), `offset`
- **audio** track `overlap`: `auto` (default: SFX and sounds < 1.5 s always MIX; two long music/voice files
  crossfade like VEGAS) | `mix` | `crossfade`
- **captions** `select`: `"keywords"` (only the `emphasis` words) | `{"lines": [0, 3]}` | `{"every": 2}` - selective
  lyrics; `start` / `end` are hard limits (no word is held past `end`)
- titles `accent: "auto"`: a colour taken from the footage under the item
- render: `gpu` (true = hardware encoder for deliveries), `ffmpeg.maxThreads`; drafts/previews use the GPU by default
- Gaming / vertical event keys `hud`, `crop`, `backdrop`, `punches`, `sync`, `velocity`, `freeze`, `allowFast` and the
  new `motionBlur` form: [motion.md](motion.md#video-event-keys-for-gaming-and-vertical)
- Title styles `text`, `kinetic`, `big-word`, `end-screen` (variants): [motion.md](motion.md#animated-text-titles-track)
- Captions: `lines` (hand-timed lines instead of `words`), lyric presets: [beat-editing.md](beat-editing.md#4-song-lyrics-as-captions)

### Video track

| Key | Meaning |
|---|---|
| `opacity` | 0..1 for the whole track |
| `opacityEnvelope` | `[{t, value, curve}]` opacity automation (VEGAS composite envelope) |
| `blend` | `screen`, `add`, `multiply`, `overlay`, `softlight`, `hardlight`, `lighten`, `darken`, `difference` (light leaks: `screen`) |
| `aboveLook` | true = composited after the look and the letterbox (logos, graphics that must keep brand colours) |
| `adjustment` | VEGAS adjustment track (FX apply to everything below) |
| `fx` | VEGAS track FX `[{plugin, preset, params}]` |
| `events` | list of video events |

### Video event

| Key | Meaning |
|---|---|
| `start`, `length` | position on the timeline (required) |
| `file` | video or image; `offset` = in-point in the file, `stream` = video stream index, `loop` (default true), `alpha` = `straight` \| `premultiplied` \| `none` |
| `color` | solid colour event (`#RRGGBBAA` with alpha allowed) |
| `text` | text event: `font`, `size` (px em height), `textColor`, `bold`, plus placement below |
| `generator` | `lightLeak` (procedural light leak; `params`: `seed`, `speed`, `intensity`, `blobs`, `tint` [r,g,b]); VEGAS generator names/UIDs for VEGAS |
| `fit` | `letterbox` (default), `fill`, `stretch`, or `{x, y, w[, h]}` in project pixels |
| `focus` | `[fx, fy]` (0..1 of the source) or `[{t, x, y}, …]`: centre of interest kept in frame when the source is cropped (`fill`) — reframing 16:9 → 9:16 |
| `punch` | scale 1.0–3.0 on top of `fit` (punch-in 1.10–1.25 hides jump cuts) |
| `zoom` | `[z0, z1]` Ken Burns over the event (`zoomEase` true = ease in/out) |
| `box` | `[x, y, w, h]`: fill only this window of the frame (split screens, a 1:1 card on a vertical, picture-in-picture); `focus`/`punch` act inside it |
| `motion` | explicit Pan/Crop keyframes `[{t, x, y, w[, h]} | {t, cx, cy, scale}, smooth]` (overrides the sugar above) |
| `rate` | constant playback rate; `speedRamp` `[{src, rate}, …]` = variable speed (src = seconds into the clip), `rampInterp: "blend"` for frame blending |
| `interpolate` | `"mci"` (motion-compensated, real new frames, warping artefacts possible) or `"blend"`: for sources slower than the project fps and for slow motion from 24/30 fps footage. Without it, slower sources are flagged (frames would repeat). Also at `project.interpolate` |
| `shake` | camera shake on impacts: `{"hits": [t, …] (s from the event start), "amp": px, "freq": Hz, "decay": 1/s}` or `[{t, amp}, …]`; combine with `punch` ≥ 1.05 so edges never show |
| `motionBlur` | 2–8: average N consecutive frames (velocity edits, fast pans) |
| `stabilize` | `true` or `{shakiness, smoothing}` (vid.stab two-pass) |
| `fadeIn`, `fadeOut`, `fadeCurve` | alpha fades; overlapping events on a track crossfade |
| `transitionIn` | `{plugin, length, direction}`: `Dissolve` (overlap), `Whip` (whip pan, hard cut, `direction` left/right/up/down), `Zoom` (zoom-through), `Flash`, `Dip` (to black). VEGAS plug-in names also accepted |
| `fx` | `[{plugin, preset, params}]` VEGAS FX; `{ffmpeg: "<filter>"}` items are ffmpeg-only; params may be keyframed `[{t, v}]` in VEGAS |
| `ffmpegFx` | raw ffmpeg filter chain on the event (ffmpeg only) |
| `resample` | `disable` (default; right for screen recordings) \| `smart` |

#### Text placement (anchoring, plate, safe zones)

Never place text by eye. Use `anchor` and let the format decide:

| Key | Meaning |
|---|---|
| `anchor` | `top`, `upper-third`, `center`, `lower-third`, `bottom` — inside the safe zone of the format |
| `align` | `center` (default, centred on the **frame**), `left`, `right` |
| `margin` | extra px inside the safe zone |
| `safe` | platform for the margins: `universal` (default on vertical), `tiktok`, `reels`, `shorts`, `title` (default on 16:9), `action` |
| `plate` | `true` or `{color: "#000000B3", pad}`: a backing box behind the text (use it on any busy footage) |
| `outline`, `shadow` | px |
| `location` | legacy `[x, y]` fractions (y from the top); `ffbuild` warns when the text box invades the safe zone |

`ffbuild` warns when a text box leaves the safe zone, when two texts overlap on screen at the same time
(including captions and titles), and when two text/graphic events crossfade (double image).

### Captions track

```jsonc
{ "type": "captions", "words": "voice.words.json", "preset": "tiktok-bold",
  "keep": "cuts.json",            // or [[src_start, src_end, dst_start], …]: follow a jump-cut edit
  "offset": 0.1,                  // shift (s)
  "emphasis": ["money", "free"],  // keywords in the accent colour
  "emoji": false, "emojiMap": {"money": "💰"},
  "platform": "universal",        // safe zone on verticals
  "options": { "y_v": 0.62 },     // preset overrides (size_v, size_h, y_v, y_h, color, active, emph, words, chars...)
  "assFile": "custom.ass" }       // or a hand-made .ass instead of words
```
`words` is a `captions.py transcribe` file (or any `.srt`). Presets and their layout: [styles-shorts.md](styles-shorts.md).

### Titles track

```jsonc
{ "type": "titles", "accent": "#FFD400", "items": [
  { "style": "hook",        "text": "Your week, sorted.", "highlight": "sorted.", "start": 0, "length": 1.8 },
  { "style": "lower-third", "text": "Step 1 - Plan", "sub": "Drag tasks into your week", "start": 3.6, "length": 3.3, "y": 0.6 },
  { "style": "cinematic",   "text": "The Long Road", "sub": "a journey west", "start": 16.3, "length": 5 },
  { "style": "chapter",     "text": "Part two", "start": 30, "length": 2.5 },
  { "style": "end-card",    "text": "Try it free", "sub": "link in bio", "start": 40, "length": 3, "plate": true },
  { "style": "callout",     "text": "Double kill", "sub": "headshot", "start": 12.3, "length": 0.9, "rotate": -6 },
  { "style": "progress",    "start": 0, "length": 45, "only": "9x16" } ] }
```
Item keys: `style`, `text`, `sub`, `start`, `length`, `y` (0..1, overrides the default position), `scale`,
`plate`, `highlight`, `accent`, `color` (progress bar), `rotate` (callout), `wrap` (cinematic: `false` keeps a
long title on one line and shrinks it instead of splitting it into two balanced lines).

### Audio track

| Key | Meaning |
|---|---|
| `volumeDb` | static track gain |
| `volumeEnvelope` | `[{t, db, curve}]` volume automation |
| `duck` | `{under: "VOICE" \| words: "w.json", keep, offset, db: -12, attack: 0.15, release: 0.5, mergeGap: 1.0}` music down under speech |
| `voice` | `light` \| `normal` (true) \| `strong`: high-pass, FFT denoise, de-esser, compressor, presence |
| `denoise` | `true` (afftdn) or `"arnndn:model.rnnn"` (RNNoise model file) |
| `ffmpegAf` | raw ffmpeg audio filter chain for the track |

Audio event: `file` or `sfx` (`whoosh`, `swish`, `riser`, `impact`, `hit`, `downer`, `drone`, `boom` — synthesised), `start`,
`length`, `offset`, `loop`, `gainDb`, `fadeIn`, `fadeOut`, `fadeCurve`, `rate`, `keepPitch`.

## Looks

`"look": "cinematic"` or `{ "preset": "film", "grain": 5, "letterbox": null }`. Keys: `lut` (name in `luts/` or a
`.cube` path), `lutStrength` 0..1, `contrast` (S-curve, 0.02–0.06), `saturation`, `grain` (0–20), `vignette` (0–1),
`halation`, `bloom` (0–0.5), `letterbox` (aspect, e.g. 2.39; skipped on verticals unless `letterboxVertical`).

| Preset | What |
|---|---|
| `cinematic` | teal & orange 75 %, gentle S-curve, halation, vignette, grain, 2.39:1 bars |
| `film` | warm, lifted blacks, rolled highlights, grain |
| `teal-orange` | the LUT only |
| `clean` | neutral contrast + vibrance (product, corporate, tutorials) |
| `noir` | black and white, strong curve, grain, 2.0:1 |
| `night` | cool shadows, bloom |
| `bleach` | bleach bypass |

## Render

| Key | Meaning |
|---|---|
| `file` | output path; `{format}` placeholder (otherwise `-<format>` is appended when there are several formats) |
| `start`, `length` | render a range (ffbuild trims after compositing) |
| `loudness` | default `{"i": -14, "tp": -1, "lra": 11}` (two-pass loudnorm, linear when possible); `false` to skip |
| `quality` | `draft` \| `standard` \| `high` \| `max` \| `master` → bitrate/CRF/preset per encoder, resolution and fps (`scripts/quality.py`, table in `references/delivery.md`); QC checks the bitrate range |
| `resolution` | `720p` \| `1080p` \| `1440p` \| `2160p`: output short side (aspect kept; up- or down-scale). `upscale` is an alias. `scaler`: `lanczos` (default) or `spline36`; `sharpen` 0–1 (very light, upscales only) |
| `fps` | output frame rate (24, 25, 30, 50, 60, 120, 144); above the project fps it repeats frames and warns |
| `destination` | `youtube` → 2160p (from any edit size) + `quality: high` by default |
| `tenBit` | 10-bit output for HEVC/AV1 encoders (against banding) |
| `memory` | `auto` (50 % of free RAM, keep 4 GB free) \| `low` (2 GB, proxies) \| `high`; `maxRamGB`, `maxInputs` (default 8, 6 with 4K sources), `segments` (`true` force / `false` forbid); `ffmpeg.decodeThreads` (2), `ffmpeg.filterThreads`, `ffmpeg.hwaccel` (`auto`) — see [performance.md](performance.md) |
| `qc` | `{"motion": true}`: QC fails on duplicated frames (fake 60/120 fps) |
| `includeMarkers` | write markers as chapters |
| `renderer`, `template` | VEGAS renderer and template (name, GUID or `{base, width, height, fps, videoKbps, maxKbps}`) |
| `ffmpeg` | `{encoder, crf, cq, preset, pixFmt, audioKbps, audioCodec, alpha, profile, zoompanOversample, extra[]}` |

Encoders: `libx264` (default), `libx265`, `h264_nvenc`/`hevc_nvenc`/`av1_nvenc`, `h264_qsv`, `h264_amf`,
`h264_videotoolbox` (macOS), `prores_ks` (masters/alpha), `libvpx-vp9`. `--encoder auto` picks a working GPU encoder.

## Field support per engine

The full ffmpeg ↔ VEGAS table is in [engines.md](engines.md).
