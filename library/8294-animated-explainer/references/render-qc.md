# Render and quality control

## Smoke test first

Never start a full render cold.

1. Render 3–6 representative seconds at half resolution and 30 fps.
2. Watch it at full speed and at 0.25×.
3. Check text clipping, sprite edges, alpha, camera bounds, and audio sync.
4. Only then run the full 1920×1080 60 fps capture.

A full render is the most expensive step; a 10-second smoke test catches most fatal defects.

## Render settings

| Setting | Value |
| --- | --- |
| Resolution | 1920×1080 |
| Frame rate | 60 fps |
| Codec | H.264 / libx264 |
| CRF | 16–18 (default 17) |
| Preset | slow |
| Pixel format | yuv420p |
| Audio | AAC 192 kbps, 48 kHz |
| Color | bt709, tagged |

```bash
ffmpeg -y -framerate 60 -i build/frames/%05d.png -i audio/mix.wav \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k -movflags +faststart -shortest out/final.mp4
```

Motion blur only for fast moves: render a 180° shutter sub-frame blend when supported, never globally.

Verify the export:

```bash
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt \
  -show_entries format=duration -of default=nw=1 out/final.mp4
```

Frame count must equal `round(END × fps)`. Duration must match the approved plan.

## Capture rules

- Native resolution, always. Never capture small and upscale.
- Time comes from `seek(frame / fps)`, never from screenshot wall time.
- Write `frames.json` with logical times; resume with skip-existing frames.
- Parallelize with 2–4 pages, never so many that memory pressure drops frames.
- Compare a frame rendered early with the same frame rendered after a full run; they must be
  identical. Any difference means hidden state.

## Contact sheets

Two sheets minimum, 16 frames each, timestamps burned in. Cover the whole film, not just the start.

```bash
ffmpeg -i out/final.mp4 -vf "fps=1/2,scale=480:-1,tile=4x4" -frames:v 2 build/sheet-%02d.jpg
```

Inspect for:

- character drift, wrong proportions, wrong colors
- empty borders, cropped heads, black frame edges
- broken alpha, halos, holes in sprites
- strange faces, dead eyes, mismatched expressions
- text overflow, unreadable labels
- missing props, props from the wrong scene
- static compositions, repeated camera moves
- transitions that cut mid-action

Contact sheets cannot show timing. Also render three 5-second clips: cold open, dense middle, final
5 seconds. Watch at full speed and 0.25×.

## QC checklist

Visuals

- One illustration language across the film.
- Palette per scene matches the plan; no accidental swaps.
- Every scene has background, midground, foreground.
- No AI artifacts at 100% zoom.
- No scene is a single image zoom.
- Style anchor still matches the final frames.

Animation

- Actions match the narration they sit under.
- Easing on every entrance and landing; no linear robot motion.
- Anticipation and follow-through on major actions.
- No one-frame jumps or flicker.
- Characters blink, breathe, and react; nothing frozen for more than 4 s without reason.
- Camera moves are varied and motivated.
- Scene re-entry is clean: seeking backward and forward yields identical frames.

Story

- Hook lands in the first 4 s.
- Every scene advances the explanation; cut any that does not.
- Facts match the claim ledger.
- Twist connects back to the opening.
- Ending resolves without an abrupt cut.

Audio

- Narration intelligible at every beat.
- Sync verified at first word, mid reveal, final word.
- Music ducked under speech; no clipping.
- Integrated loudness ≈ −14 LUFS, true peak ≤ −1 dBTP.

Audits

- `node scripts/audit_timeline.mjs` passes.
- Overlap sweep at 0.5 s returns zero non-whitelisted collisions.
- No dead zone over 4 s; every scene has a late beat.
- No `DEAD` or `WRONG-OBJECT` phrases.

Export

- Plays start to finish in a clean player.
- Correct resolution, fps, duration, audio stream.
- No missing or duplicated frames.
- The seekable HTML opens offline and matches the MP4.
- File size sane for distribution.

## Optional captions

Burn-in only when the platform needs it, using timings from `script/timings.json`:

```bash
ffmpeg -i out/final.mp4 -vf "ass=build/captions.ass" \
  -c:v libx264 -preset slow -crf 17 -c:a copy out/final-captioned.mp4
```

Two lines max, bottom safe area, 5% margins, no face coverage. Sidecar `.srt` is preferable when the
platform supports it.

## Triage

| Defect | Fix |
| --- | --- |
| Character drift | regenerate from the approved sheet; do not patch by hand |
| Empty border | widen the plate or clamp the camera path |
| Green halo | re-cut with tighter color distance and stronger spill suppression |
| Hole in sprite | inpaint the source; never leave alpha gaps |
| Static shot | add parallax, secondary motion, or a motivated camera drift |
| Text overflow | shorten copy in code, reduce size, re-check safe margins |
| Audio drift | re-align words, snap scene boundaries, re-render |
| Frame drop | check the frame sequence count before encoding |
| Single-frame flash | clamp state at scene boundaries; verify `seek` on both sides |
| Backward-seek difference | find hidden state; reset every animated property per scene |

Fix at the stage where the problem originated, not in assembly. Deliver only after defects are fixed
and sheets are regenerated from the final render.

## Delivery

Ship: `out/final.mp4`, the seekable `timeline/index.html`, contact sheets, three preview clips,
`out/report.md`, `timeline/`, assets and manifest, `film.config.json`, script, shot plan, timings,
claim ledger, prompts log, and cost ledger.

State what was verified versus assumed. If any step was skipped, say so.
