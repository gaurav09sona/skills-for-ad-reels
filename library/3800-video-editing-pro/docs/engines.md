# One job, two engines: ffmpeg and VEGAS Pro

- **ffmpeg** (`scripts/ffbuild.py`): renders everything in this format, every OS, no GUI. Default engine.
- **VEGAS Pro 19** (optional `vegas-pro-19` skill, `VegasBuild.cs` v2): an editable `.veg` to finish by hand.
  Extended jobs go through `scripts/vegas_prep.py`, which writes one plain VegasBuild job per format: everything
  VEGAS can do natively stays editable; ffmpeg-only parts are **baked** by ffbuild into transparent ProRes 4444
  overlays / processed WAVs (same pixels and samples as the ffmpeg render).
  Location of the VEGAS skill: `--vegas-skill PATH`, env `VEP_VEGAS_SKILL`, or `../vegas-pro-19` next to this one.

Verified 22-11-2026 (VEGAS 19 build 341): the promo example built through `vegas_prep.py --run` matches the ffmpeg
render frame for frame in titles, lower thirds, CTA and picture (side-by-side stills), loudness −14.1 LUFS after
the automatic normalisation, QC PASS. Legacy VegasBuild jobs render pixel-identically with v1 and v2.

| Job field | ffmpeg (ffbuild) | VEGAS (vegas_prep → VegasBuild v2) |
|---|---|---|
| `formats`, `byFormat`, `only`, `extends`, `vars` | resolved per format | resolved by vegas_prep (one job + .veg per format) |
| `project.width/height/fps/sampleRate` | canvas, fps, 48 kHz | project settings |
| track order, `opacity`, `mute` | overlay bottom → top | tracks, CompositeLevel, mute |
| `opacityEnvelope` | — (use event fades) | Composite envelope (native) |
| `blend` | `blend` filter on a full-frame layer | CompositeMode (native) |
| `adjustment`, track `fx` | — | adjustment track, track FX (native) |
| event `file`, `offset`, `loop`, `stream`, `alpha` | inputs + trim | media, take offset, loop |
| `fit`, `motion` | scale/overlay, zoompan | Pan/Crop keyframes |
| `focus`, `punch`, `zoom` | → motion keyframes | → Pan/Crop keyframes (native) |
| `box` | scale + crop into the window | baked track |
| `rate` | setpts / atempo | playback rate |
| `speedRamp` | setpts integral of 1/rate | baked track (native alternative: `velocityEnvelope`) |
| `stabilize` | vid.stab two-pass | baked track |
| `fadeIn/Out`, `fadeCurve`, overlaps | alpha fades, crossfades | event fades, explicit crossfades |
| `transitionIn` Dissolve / Push / Zoom / Flash (VEGAS names) | dissolve (others warn) | native transitions |
| `transitionIn` Whip / Zoom / Flash / Dip (ffmpeg engine) | motion + directional blur / zoompan / colour fades | baked track |
| `text` + `anchor` | drawtext, safe-zone anchoring | Titles & Text, Location from the anchor (native) |
| `text` + `plate` / `outline` / `shadow` | drawtext box/border/shadow | baked track |
| `color` | colour source | Solid Color |
| `generator: lightLeak` | geq blobs, blur | baked track |
| VEGAS `generator`, OFX `params`, `fx` with plugin | skipped / small FX map (warnings) | native |
| `fx` keyframes `[{t, v}]` | — | OFX SetValueAtTime (accepted; timing not verified) |
| `ffmpegFx`, `fx[].ffmpeg` | raw filters | baked track |
| captions track | ASS (libass) | baked transparent overlay |
| titles track | ASS (libass) | baked transparent overlay |
| `look` | LUT + curves + saturation + halation/bloom + vignette + grain, letterbox | adjustment track: LUT Filter (`LUTFilename` = same .cube) only — curves, lift, vignette, grain and halation are not reproduced (the VEGAS version is brighter and more saturated; add them by hand). Letterbox = a transparent PNG with the bars, stretched over the frame (verified in a render: 1920×804 picture). VEGAS 19 always inserts the adjustment track at the top, so the LUT also tints the bars slightly (RGB 0,0,12 with teal-orange) |
| audio `file`, `gainDb`, fades, `rate`, `keepPitch` | atempo (pitch kept) / asetrate | event gain, fades, rate, PitchLock |
| audio `sfx` | synthesised | baked WAV |
| `voice`, `denoise`, `ffmpegAf` | filter chains | baked WAV per event |
| `volumeDb`, `volumeEnvelope` | volume / expression | track volume / Volume envelope (native) |
| `duck` (`under` or `words`) | volume expression from speech regions | Volume envelope from the same regions (native) |
| `markers` / `regions` | MP4 chapters / ignored | markers / regions |
| `render.loudness` | two-pass loudnorm | `vegas_prep --run` normalises the VEGAS render the same way |
| `render.ffmpeg` | encoder settings | ignored (VEGAS uses derived MAGIX AVC templates) |
| `renders[]` | — (one output per format) | several renders, one start-up |

Differences to keep in mind: the VEGAS look is an approximation (tune *LUT Filter* gain, *Film Grain* and
*Vignette* by eye; halation → *Glow*); everything baked is exact but not editable as separate events in VEGAS
(edit the job and re-run `vegas_prep.py`). Baked overlays are large (ProRes 4444: ~45 MB per 20 s of titles,
~0.8 GB per 20 s of 1080p picture).

ffmpeg-only (`motion.py`): effects tracks and FX transitions are not in the `.veg` (vegas_prep notes it; a track
with an FX transition is baked), `hud`/`crop`/`backdrop`/`punches`/`velocity`/`motionBlur` events are baked;
motion text styles and end screens are baked with the titles overlay.
