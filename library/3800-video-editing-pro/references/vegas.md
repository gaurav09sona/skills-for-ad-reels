# VEGAS Pro 19 in depth

Install: `C:\Program Files\VEGAS\VEGAS Pro 19.0` (build 341). Unattended work goes through the **`vegas-pro-19` skill**
(`scripts/vegas-run.ps1` + `VegasBuild.cs`, job JSON). Read its SKILL.md for launching rules (working dir = install
folder, one instance, ~45 s start-up, never kill a VEGAS you didn't start). This file = how an editor uses VEGAS, and
how each thing maps to the builder ("job:" lines). "UI only" = not reachable through the current builder.

## Editing

- Tracks: top track composites over lower ones. Events: drag; trim edges; `S` split at cursor; ripple editing
  `Ctrl+L` (cycles off/auto/affected tracks/all); `Ctrl+drag` copies; `Alt+drag` slip (move media inside event);
  Alt+Shift+drag slide (move edit point between neighbours).
  job: `tracks[]` (top first), `events[]` with `start`, `length`, `offset` (= slip).
- Overlapping two events on one track = crossfade; the overlap length is the transition length. job: overlap times
  (VegasBuild v2 also sets the crossfade fades explicitly when VEGAS did not).
- Fades: drag the top corner of an event (fade handle); right-click the fade → curve (Linear, Fast, Slow, Smooth, Sharp).
  job: `fadeIn`, `fadeOut`, `fadeCurve`.
- Markers `M`, regions `R` (select range first); `render.includeMarkers` writes them into the render. job: `markers`, `regions`.
- Playback rate: Ctrl+drag the event edge (time-stretch) or *Properties → Playback rate* (0.25–4). Velocity envelope
  (Insert > Video Envelopes > Velocity) for ramps, -100 %…1000 %. job: `rate`, `velocityEnvelope` [{t, rate}] (v2).
- Smart resample / disable resample: event *Switches → Disable Resample* — **disable** for screen recordings and
  speed changes (no frame blending ghosts). job: `resample` (default `disable`).

## Envelopes (volume/opacity automation)

- Audio: select track → `V` volume envelope, `P` pan envelope; double-click to add points; right-click a point for
  curve type. Event-level gain: the line at the top of the event (drag down).
- Video: *Insert > Video Envelopes > Composite Level* (track opacity over time), *Fade to Color*, *Velocity*, *Mute*.
- job (VegasBuild v2): `volumeDb`, `gainDb`, `opacity`, fades, plus `volumeEnvelope` [{t, db}], `opacityEnvelope`
  [{t, value}] and `duck` (volume envelope built from the voice track's events or from a transcript).

## Transitions

Present on this install: 3D Blinds, 3D Cascade, 3D Fly In/Out, 3D Shuffle, Barn Door, Clock Wipe, Cross Effect,
**Dissolve**, Flash, Gradient Wipe, Iris, **Linear Wipe**, Page Loop, Page Peel, Page Roll, Portals, **Push**,
**Slide**, Spiral, Split, Squeeze, Star Wipe, Swap, Venetian Blinds, Warp Flow, **Zoom**. Professional use: Dissolve,
Flash (2–4 frames), Push/Slide (fast), Linear Wipe (soft edge) – see `craft.md`.
UI: Transitions window → drag onto an overlap or fade. job: `transitionIn: {plugin, preset}` (needs a fade/overlap).

## Video FX (present on this install, selected)

Colour: **Color Grading**, Color Corrector, Color Corrector (Secondary), Color Curves, Levels, White Balance,
Color Match, LUT Filter, Brightness and Contrast, HSL Adjust, Broadcast Colors, Saturation Adjust.
Fix: **Video Stabilization**, 360° Stabilization, Lens Correction, Denoise, Flicker Control, Upscale, Sharpen,
Unsharp Mask. Keys/masks: **Bézier Masking**, Mask Generator, Chroma Keyer, Cookie Cutter, **Motion Tracker**,
Picture In Picture, Crop, Border, Black Bar Fill. Looks: AutoLooks, Film Effects, Film Grain, Glow, Gaussian Blur,
Vignette, Style Transfer, Scene Detection, Timecode, Slow Motion, etc. (full list: `vegas-run.ps1 -Inspect`).
- Event FX (button on the event), track FX (track header), media FX (Project Media), video output FX (preview window).
- job: `fx: [{plugin, preset, params}]` on events (OFX params by name; unknown names produce a warning that lists
  the available ones). v2: keyframed double params `[{t, v}]`, track FX (`fx` on a track), adjustment tracks (`adjustment: true`).

## Masks

Bézier Masking FX (event FX → *Mask* tool in the Pan/Crop window for the older method): shapes, feather, invert,
mode (positive/negative), can be motion-tracked with **Motion Tracker** (FX) → apply tracking to the mask.
Use: blur a face/email, highlight a UI area (darken outside). UI only; ffmpeg alternative: `boxblur` on a `crop` +
`overlay`, or `drawbox` for highlight frames.

## Color Grading panel (VEGAS 19)

Toolbar button / *View > Window > Color Grading*: Input LUT/log, wheels (lift/gamma/gain/offset), curves, HSL,
Output LUT; scopes in *Video Scopes* window (waveform, vectorscope, histogram, parade). Grade on a track or
adjustment track for consistency across shots. job: `fx: [{plugin:"Color Grading", params:{...}}]` — parameter
names: run inspect/a warning to list them (not verified which ones are settable).

`vegas_prep.py` looks (verified 22-11-2026, cinematic example): adjustment track with *LUT Filter* (`LUTFilename`)
only — visibly brighter/more saturated than the ffmpeg look (no curves/lift/vignette/grain); the adjustment track
is always inserted at the top (`Project.AddVideoAdjustmentTrack`), so it also tints the letterbox bars
(0,0,12). Letterbox: transparent PNG with opaque bars (generated with `geq` — `drawbox` on RGBA left alpha at 0 and
the bars were invisible), `fit: stretch`.

## Stabilisation

Event → *Video Stabilization* FX (or right-click → *Create Stabilized Subclip*): analyse, then smoothness/crop.
job: `fx:[{plugin:"Video Stabilization"}]` – analysis triggering via script **not verified**; for unattended work
stabilise with ffmpeg vid.stab first (`ffmpeg.md`) and edit the stabilised file.

## Speed

Playback rate 0.25–4 per event (job `rate`), velocity envelope for ramps (UI), *Slow Motion* FX (optical flow,
not verified). Audio follows rate with pitch change unless *Lock to stretch* / pitch settings are changed.

## Titles & Text

Generator `{Svfx:com.vegascreativesoftware:titlesandtext}`: RTF text, colour, location (y from bottom), outline,
shadow, background, tracking, line spacing, stock animations (`collection`/`AnimationName`). job: `text`, `font`,
`size` (em px), `textColor`, `bold`, `location` (y from top), plus `params` for the rest.
Pixel-exact brand captions → transparent PNGs on a track (`alpha:"straight"`). Credits: *Credit Roll* generator.

## Proxies and performance

Right-click media → *Create Video Proxy*; preview quality *Preview (Auto)* / *Draft* while editing, *Best (Full)* only
for checks; *Options > Preferences > File I/O*: hardware decoding (NVIDIA NVDEC). Dynamic RAM preview (Shift+B)
for complex sections. Render quality is forced to Best by the builder.

## Shortcuts that matter

`S` split · `Ctrl+L` ripple mode · `M` marker · `R` region · `V`/`P` volume/pan envelope · `Ctrl+Z` undo ·
`Ctrl+M` render as · `Space` play/stop · `J K L` shuttle · `Ctrl+Shift+V` paste event attributes (FX/Pan-Crop to
many events) · `G` group · `U` remove from group (unlink A/V) · `Up/Down arrows` zoom timeline.
(Standard VEGAS defaults from memory, not re-checked on this install; *Options > Customize Keyboard* shows the real map.)

## Scripting API: what is and isn't possible (VEGAS 19, ScriptPortal.Vegas)

Possible (verified in the builder): new project & settings, tracks, events, takes/offset, fades + curves,
transitions on fades, Pan/Crop keyframes, OFX generator/FX parameters, markers/regions, save .veg, render with any
template, derive render templates by patching template bytes, inspect plug-ins/renderers.
Possible per API docs, not yet implemented/verified: envelopes (`Envelope`, `EnvelopeType.Volume/Composite`),
track FX, OFX parameter keyframes (`SetValueAtTime`), track motion (`VideoTrack.TrackMotion`), compositing modes,
media FX, multiple renders per run, audio FX (`vegas.AudioFX`).
Not possible / impractical: driving dialogs (Color Grading panel UI, render template dialog), triggering
stabilisation/motion-tracking analysis reliably, Titles & Text animation authoring beyond stock presets, reading
pixels for automated checks (use ffmpeg QC on the render), running without the GUI (VEGAS always opens a window).
Compiler: .NET 4, **C# 5 only** (compile-check with `csc /langversion:5`, see the vegas-pro-19 SKILL.md). History of the v2 extensions: `vegas-build-proposals.md`.
