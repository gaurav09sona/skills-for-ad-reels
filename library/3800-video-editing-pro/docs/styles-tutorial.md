# Style guide: tutorials, promos and talking heads

Examples: [`examples/promo-tutorial`](../examples/promo-tutorial/job.json) (beat-cut promo with step lower thirds
and a CTA) and [`examples/jumpcut-talk`](../examples/jumpcut-talk/job.json) (dialogue with jump cuts, punch-ins,
J/L cuts and a 1:1 window on 9:16). Templates: `templates/tutorial.json`, `product-promo.json`, `vlog.json`.
Techniques in depth: [`references/pro-techniques.md`](../references/pro-techniques.md).

## Tutorial / screen recording

- Record the UI at the output size or larger (1.5× for zooms); 60 fps if it scrolls. **For 9:16, record the
  mobile layout** (phone viewport) — never crop the desktop recording.
- No look/grade on screen recordings (`color.md`); `resample: "disable"` (default) to avoid ghosting.
- Chapters: `markers` (→ MP4 chapters, YouTube needs the first at 0:00) + titles `style: "chapter"`.
- Zoom to the area being used with `focus` + `punch` (≤ 2× on a 1.5× recording) or keyframed `motion`.
- Captions `clean-minimal`; voice chain `voice: "normal"`; music −12 dB ducked under the voice.

## Promo

- Cut on the beat grid (`beats.py`), 2 beats per shot at 120–135 BPM, a flash or hit on the first downbeat.
- Hook in the first 1.5 s (`style: "hook"`, one highlighted word), one lower third per step, CTA end card over a
  blurred/darkened shot (`ffmpegFx`), `look: "clean"`.
- Repeated footage: change framing (`punch`, `focus`) so it reads as a new shot.

## Talking head

- `jumpcut.py` with the transcript, alternate `punch` 1.12–1.3 around the speaker, B-roll over long sentences.
- J-cut into the scene, L-cut out (audio events longer/earlier than the picture).
- With burned-in captions, lower thirds move up (`y` 0.55–0.6 on 16:9) — the builder warns when they overlap.
- Scope/16:9 sources on 9:16: a `box` window (1:1) over a blurred copy, captions and titles in the free bands.
