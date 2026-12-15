# Changelog

All notable changes. Versioning: [SemVer](https://semver.org/).

## 1.0.0 — 2026-11-22

First public release on GitHub. Same code as 0.3.0, declared stable: job formats are now covered by SemVer
(breaking changes only in a new major version).

- Authors and credits in the README (Happyuky7, Claude by Anthropic); MIT licence confirmed.
- Install from `https://github.com/Happyuky7/video-editing-pro-ai-skill`.

## 0.3.0 — 2026-11-22

Round 2 for gaming / PvP edits (from three real edits made with the skill). Job formats stay backward compatible.

### Fixed
- Renders write `<file>.partial.<ext>` and rename on success: a stopped or failed render never destroys the previous file.
- Segmented renders honour `render.start/length` (only the intersecting windows, audio of the same range) and print the
  timeline range of every output; `sync` and speed ramps survive window cuts.
- Captions `start`/`end` are hard limits (also per window): no word is held over the end card.
- Overlapping SFX on one audio track MIX instead of crossfading (a click over a bed was silent, a boom had a 1.8 s
  fade-in); long music/voice files still crossfade (`overlap`: auto | mix | crossfade).
- Memory: the estimate counts the 4K encoder lookahead and split branches; later windows are split smaller when a
  window's measured peak exceeds the budget; mid-shot splits when there is no cut.
- QC bitrate of `high` 9:16 (maxrate 1.35x, buffer 1.8x the target); contact-sheet centre guide = small labelled ticks
  (`--no-guides`); silent ranges skip loudness normalisation; `beats.py` prints why a file cannot be decoded.
- Freeze frames and generated layers (light leaks) render identically with one or many segment windows (a freeze
  cut by a window showed a later frame / black backdrop); the result reports the real number of windows;
  `render.ffmpeg.hwaccel` set explicitly (`cuda`) applies to every source (`hwaccelMinSize` for `auto`).
- Shake on frame-sized pictures happens inside the frame (perspective + covering zoom): no edges, no false warning.
- `aggressive` end screen: no English SUBSCRIBE button by default. Glow keeps its blur through slam / zoom-out / blur
  in-animations (it was a hard sticker outline). Kinetic emphasis ignores punctuation. Drops = the first beat on the
  loud plateau (sections start on it). Integer fps ratios are reported as an even cadence. Effects tracks never touch
  text or `.ass` overlays (`affectText` to opt in). `accent: "auto"` resolved before drawing.

### Added
- `slam` end screen (default for gaming / pvp / montage): slanted slams, CTA in the job `language`, website + socials
  with self-drawn icons (YouTube, TikTok, X, Twitch, Discord, Instagram, Kick), `accent: "auto"` from the footage,
  4-6 s check; job keys `language`, `socials`.
- `neon` text style (per-letter flicker on/off), typed text with per-letter key-click SFX (`"sfx": "keys"`), `intro`
  preset `black` (typed lines on black + bed + tape stop + PUM into the song), `outro` presets `win-darken`, `hard-cut`.
- Effects `whip-pan`, `handheld`, `dolly`, `sat-pop`, `outline` (colour-keyed glowing stroke that changes colour on
  hits); transitions `whip-blur`, `spin360`; 9:16-aware zoom and punch strength (`punchScale`, `verticalScale`).
- SFX `key`/`key2`/`key3`, `click`, `ding`, `hiss`/`bed`, `tapestop`, `zap`/`glitch`, `subdrop`, `pum` with default
  levels under the music; one synthesis per kind and length.
- `hits.py` (hits / combos / kills from game audio + centre-frame cues) and a combo-centric `beatmap montage` (combos as
  1x long takes with the kill on a strong beat, gaps cut on the grid, punches on hits); beat-map effects
  `colorAccents` (opt-in, no yellow/green) and `skip` ranges; edge blur only on drops.
- `probe.py` (real fps / VFR / unique images; `conform --mode nearest|even|keep`), `preview.py` (numbered fast previews
  of a range, GPU encode, contact sheet), `lyrics.py` multi-model consensus, hallucination filter and `check` (click
  track), captions `select` (keywords / lines / every n).
- GPU: hardware encoder by default for drafts and previews, tuned NVENC (p7, multipass, AQ, lookahead, B-refs) on
  request for deliveries (`render.gpu`), CPU thread cap (`render.ffmpeg.maxThreads`, `VEP_MAX_THREADS`, default 75 % of
  cores), headless-Chrome GPU flags documented; job `style: "product"`.

## 0.2.0 — 2026-11-22

Gaming / music-driven editing: motion-graphics layer, beat-locked editing, song lyrics, HUD-aware vertical.

### Added
- **Motion graphics** (`scripts/motion.py`, `docs/motion.md`): effects tracks (adjustment layers) with flash, shake,
  zoom/punch, spin, zoom-blur, RGB split, glitch, blur, exposure, strobe, invert, bw, tint, hue-cycle, vignette,
  animated letterbox, edge-blur (sharp centre) and card; FX transitions on cuts (glitch, rgb, shake, punch, spin, blur,
  burn, strobe, zoom-blur); animated text (`text` with 19 in- and 12 out-animations, glow, stroke, per word/char),
  `kinetic` lyric lines, `big-word`, and end screens in four variants (aggressive, cinematic, neon, clean).
  Effects run inline with timeline `enable` + `sendcmd` curves: no frame buffering, cost only inside windows.
- **Job `style`** (gaming, pvp, montage, trailer, kinetic, lyric, corporate, tutorial, vlog): end-screen variant,
  beat-fx preset, progress bar off in montages, warning for > 1x gameplay (opt-in `allowFast`).
- **Beat maps** (`scripts/beatmap.py`, `docs/beat-editing.md`): kick/snare/hat onsets, energy per beat, sections,
  drops and breaks, tempo checked against the drums (with candidates + confidence), bar grid anchored on the drop;
  generated effects + SFX per preset (`{"auto": map}` items), cut grids whose density follows the section,
  montages from a clip list (combos as long takes, hits on accents), story words on the beat grid.
- **Song lyrics** (`scripts/lyrics.py`): vocal stem (demucs if installed, else an ffmpeg vocal-focus chain),
  Whisper without VAD, alignment to the official lyric text, retime with shift/anchors; caption presets
  `lyrics-bottom`, `lyrics-pop`, `lyrics-karaoke`, `tiktok-bottom` (glow), `lines` input for hand-timed captions.
- **Vertical gameplay**: event keys `hud` (keep as a steady band / drop with the crosshair centred), `crop`,
  `backdrop` (blurred fill behind a letterboxed shot), `punches` (event-level impact zooms), `sync` (a source frame on
  a timeline time), `velocity` (slow-mo on the hit), `freeze`; `scripts/hud.py` finds the HUD region.
- `grade` effect (saturation / contrast / gain per section); `captions transcribe --music` (no VAD, no-speech 0.9);
  `lyrics retime --snap map.json` (word starts on the 1/2-beat grid); text `width` (fraction of the frame width,
  same impact on 16:9 and 9:16) with per-character width tables measured on libass renders of the bundled fonts.
- Titles style `intro` (presets gaming / trailer / tutorial: line-by-line title sequences on the beats of the song's
  intro, hitting into the content on the drop) and structure guide (hook-first / cold open / titled intro).
- Frame-rate conform policy (`conform`: auto | speed | cadence | blend | interpolate, `docs/frame-rates.md`): sources
  within 1 % are retimed so no frame repeats; odd rates (55 -> 60) are warned with the options.
- QC: `cadence` (regularly repeated single frames from an fps conversion) and `colour cast` (strong tints held >= 6 s).
- Track type `ass` (raw .ass overlays, shifted correctly in segmented renders); `VEP_MIN_FREE_GB` / `render.minFreeGB`.
- Templates `gaming-montage`, `server-trailer`, `kinetic-text`; `examples/gaming-montage` rebuilt beat-locked.

### Changed
- `motionBlur` blends frames only where a speed ramp is fast (centre-weighted, `{frames, strength, when}`); at 1x it
  is ignored with a warning (it smeared normal-speed 60 fps gameplay).
- `velocity` defaults: 1x into the hit, 0.5x on it (no fast-forward).
- The `pvp` beat preset's colour changes are one-bar accents instead of tints held for whole sections.
- Progress bars are full width on the top (9:16) or bottom (16:9) edge (`position`), never inset by the safe zone.
- `--output` with a single `--format` keeps the exact name.
- The shake edge warning checks the real margin of the picture (no false positives with motion keys).

### Fixed
- `assFile` captions in segmented renders lost every event after the first window (now shifted per window).

## 0.1.0 — 2026-11-22

First public-ready version.

### Added
- **Multi-format jobs**: `formats`, `byFormat`, `only`, `extends`, `vars` (`scripts/jobfile.py`); one job renders
  16:9 and 9:16 (and 1:1, 4:5, 4K) with per-format overrides.
- **Captions** (`scripts/captions.py`): faster-whisper transcription with word timestamps (local venv, GPU or CPU),
  proofreading (`fix`), animated ASS presets `tiktok-bold`, `clean-minimal`, `karaoke`, `documental`, SRT export,
  transparent ProRes 4444 / PNG overlays for NLEs; captions tracks in jobs (follow jump-cut edits).
- **Titles**: cinematic (two balanced lines instead of a tiny line on verticals), lower third, hook, end card, chapter,
  callout, progress bar — layout per format, safe zones, plates.
- **Looks**: cinematic / film / teal-orange / clean / noir / night / bleach with generated LUTs (`scripts/lut.py`),
  S-curve, halation, bloom, vignette, luma grain, 2.39 letterbox.
- **Editing**: focus/punch/zoom reframing, `box` windows, speed ramps, stabilisation, whip/zoom/flash/dip
  transitions, procedural light leaks, blend modes, track opacity envelopes.
- **Audio**: voice chain, denoise (afftdn / RNNoise), volume envelopes, ducking from a track or a transcript,
  synthesised SFX (`scripts/sfx.py`: whoosh, swish, riser, impact, hit, downer, drone, boom), `ffmpegAf`, default loudness normalisation to −14 LUFS / −1 dBTP.
- **Tools**: `jumpcut.py` (silence removal), `reframe.py` (automatic focus keyframes), `safezones.py`, `vep.py`
  (single CLI), `vegas_prep.py` (extended job → VegasBuild jobs with baked overlays).
- **QC**: legible contact sheets with exact timestamps, centre guide and safe zone; bar/pillarbox detection;
  intended black gaps; text-overlap and double-text warnings in the builder.
- **Quality levels** (`scripts/quality.py`): `draft|standard|high|max|master` × resolution (720p–2160p, vertical
  too) × fps (24–144) → bitrate/CRF/preset for x264, x265, NVENC, AMF, QSV, VideoToolbox, AV1, VP9, ProRes;
  `render.resolution`, `render.fps`, `render.destination: "youtube"` (2160p by default), `upscale` with
  lanczos/spline36 and light sharpening; x264 `aq-mode=3` at high/max against banding in dark gradients.
- **Frame rates**: no silent frame duplication; `interpolate: "mci"|"blend"` (warned), interpolated speed ramps,
  `motionBlur`, `shake`.
- **Memory-aware rendering**: decoder thread limits, crop/scale at the source, proxies, hardware decoding,
  `render.memory: auto|low|high`, `--max-ram`, automatic segmented render (windows + stream-copy concat), peak RAM
  and time in the result JSON; each window is re-estimated and split while it would not fit, and its length is
  checked before the join.
- **Loudness**: the true peak is verified on the encoded file and the pass repeated with more headroom when AAC
  overshoots (dense trap / impacts).
- **QC additions**: bitrate per quality level, duplicated frames (`--motion`), exposure (too dark for phones),
  grade consistency (shots warmer/cooler/brighter than the rest), 1:1 full-resolution crops.
- **Examples** with real, freely licensed media in both formats (short, cinematic, promo/tutorial, talking heads,
  epic trailer, gaming montage with 4K-upload and 120 fps variants); `fetch_media.py` with pinned SHA-256.
- Templates per video type, JSON Schema, pytest suite, optional GitHub Actions workflow.
- VegasBuild v2 (for the `vegas-pro-19` skill): envelopes, ducking, adjustment tracks, track FX, blend modes,
  keyframed OFX parameters, velocity envelopes, anchored text, several renders per job, audio templates in
  inspect, and a fix for `.veg` files not being written.
- `vegas_prep.py`: letterbox bars as a transparent PNG with a real alpha plane (verified in a VEGAS render), QC
  with `--allow-bars` and 1:1 crops.
