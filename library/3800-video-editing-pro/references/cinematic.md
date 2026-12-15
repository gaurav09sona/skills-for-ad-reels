# Cinematic editing

What makes a piece read as "cinematic", and how to do each part with the job format (ffmpeg engine; VEGAS
equivalents at the end). Worked example: `examples/cinematic/job.json` (16:9 with 2.39 bars + 9:16 full bleed).

## 1. Structure first, effects last

- Cut to the **music's structure**, not to a beat counter: find the build, the drop/hit, the breaths.
  `beats.py` gives the grid; a loudness profile (`ffmpeg -af ebur128=framelog=verbose`, see `audio.md`) shows the
  sections. In the example the track has a 0.4 s silence before the hit: that silence becomes a **smash to black**
  and the title lands on the hit with an impact.
- Shots get longer in quiet passages (2–4 bars), shorter after the hit (1 bar ≈ 1.9 s at 128 BPM), then breathe
  again for the ending. Never cut every beat for minutes: it becomes a metronome.
- Picture leads emotion: hold the most beautiful shot for the end and push in slowly (`zoom: [1.0, 1.1]`, `zoomEase`).

## 2. Aspect ratio and letterbox

- **2.39:1** ("scope") inside 16:9 = bars of 138 px top and bottom on 1920×1080 (`look.letterbox: 2.39`; 2.0 or 1.85 for
  a softer feel). Titles and subtitles stay **inside the picture**, never in the bars (the titles track is drawn
  above the bars, so place it with `y` inside 0.13–0.87 on 16:9).
- **Vertical: no bars.** A 2.39 window on a phone wastes 70 % of the screen. Verticals stay full bleed with the same
  grade, grain and title style (`look` skips the letterbox on 9:16 unless `letterboxVertical` is set).
- Source shot in scope (e.g. Tears of Steel, 1920×800)? On 16:9 either keep it letterboxed (cinematic) or `fill`
  (crops the sides, fine for talking heads); on 9:16 use a `box` window (1:1 card over a blurred copy) or a
  native vertical shot — never a 2.4× upscale.

## 3. Grade

Order: fix range/matrix → balance → contrast → look (LUT) → texture. See `color.md` for the first three.

- **LUT** at 60–80 %, never 100 % on everything (`lutStrength`). `luts/` holds generated, licence-free looks:
  `teal-orange` (shadows to teal, skin/highlights to orange — keep skin warm), `film-warm`, `bleach-bypass`,
  `cool-night`, `clean-contrast`, `noir`. `python scripts/lut.py teal-orange --amount 0.8 -o mine.cube` makes variants.
- **Contrast**: gentle S-curve (`contrast` 0.03–0.05). Lifted blacks (`film-warm`) read as "film"; crushed blacks
  read as "music video".
- **Saturation** slightly down (0.92–0.98) with a strong LUT; skin must stay natural.
- **Texture**: luma grain 5–9 (`grain`; it also dithers banding in skies/gradients), vignette 0.25–0.4, halation
  0.1–0.2 (red glow around highlights, film-like) or bloom for night scenes. Grain also hides 8-bit banding in
  skies (the grade runs in 8-bit RGB: in 16-bit some ffmpeg filters wrap highlights instead of clipping).
- Same look on every shot of the piece; match exposure first so the LUT sees similar input.

## 4. Speed

- **Speed ramps** sell action and transitions: `speedRamp: [{src:0, rate:0.45}, {src:1.2, rate:0.45}, {src:2.6, rate:2.4}]`
  (slow on the hit while the title reads, then accelerate into the next cut). `rampInterp: "blend"` softens judder
  when slowing 24/25 fps footage; real slow motion needs high-frame-rate sources (50/60/120 fps).
- Constant slow motion: `rate` 0.5 on 50/60 fps footage only; 24 fps at 0.5 stutters.
- Audio under ramps: mute the clip's own sound and cover with music/SFX (a whoosh into the acceleration).

## 5. Cuts and transitions

| Technique | How | Job |
|---|---|---|
| J-cut | next shot's sound starts 0.3–1 s before its picture | audio event earlier than its video event (`examples/jumpcut-talk`) |
| L-cut | sound continues over the next picture | audio event longer than its video event |
| Match cut | shape/motion/colour continues across the cut (waves → waves, circle → sun) | plan the in-points; cut on the matching frame |
| Cut on the beat | 1–2 frames **before** the transient | `beats.py` grid − 0.04 s |
| Smash to black | silence + black for 0.3–0.8 s before a hit | leave a gap between video events; QC allows gaps that come from the job |
| Whip pan | 0.2–0.35 s directional blur push | `transitionIn: {plugin: "Whip", direction: "left", length: 0.3}` + a `whoosh` SFX peaking on the cut |
| Zoom-through | 0.3–0.5 s, out-going zooms in, in-coming zooms out | `transitionIn: {plugin: "Zoom"}` |
| Flash | 3–5 frames white on a hit | `transitionIn: {plugin: "Flash", length: 0.16}` |
| Light leak | warm glow drifting across a cut or an opening | `generator: "lightLeak"` on a `blend: "screen"` track, 0.6–0.8 opacity, long fades |

One whip direction per sequence. Max one or two "effect" transitions per 30 s; everything else is a hard cut.

## 6. Titles

- Tracked capitals (wide letter spacing that slowly opens), medium weight, long fades (0.9 s): `style: "cinematic"`.
- Small and centred; one title, one subtitle line. On verticals a bit larger (the phone is small) and at 0.40 of
  the height, never in the bottom UI zone.
- Credits at the end: small, same font, fade from black.

## 7. Sound design

- Synthesised, licence-free SFX: `sfx.py` / audio events `{"sfx": "riser" | "impact" | "whoosh" | "swish" | "hit" | "downer"}`.
- Riser ends **on** the cut to black; impact on the hit (−3…−6 dB under the music peak); whooshes peak on the
  whip cut (start ~0.5 s before); everything 8–12 dB under the music unless it is the point.
- Music: start in the quiet part, end on the music's own ending or a 3–4 s fade on a bar line. Wide dynamic
  scores need gentle upward compression for phones (`ffmpegAf: "acompressor=threshold=-40dB:ratio=3:attack=60:release=800:makeup=8dB"` took the example score from 17.6 to 9.6 LU;
  QC warns when LRA > 15 LU).
- Loudness: the default render normalises to −14 LUFS / −1 dBTP.

## VEGAS equivalents

`vegas_prep.py` maps the look to an adjustment track with *LUT Filter* (the same `.cube`), *Film Grain* and
*Vignette* (approximation: tune by eye), letterbox to two black solid-colour tracks, speed ramps/whips/light leaks
to baked tracks (exact). Native VEGAS options for hand finishing: *Color Grading* panel, velocity envelopes,
*Glow* for halation, *Push*/*Zoom*/*Flash* transitions.
