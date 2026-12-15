# Examples

Six complete jobs with real, freely licensed media, each rendered in **16:9 and 9:16** from one file:

| Job | Style | Formats |
|---|---|---|
| `short-story/` | narrated short, animated tiktok-bold captions, jump-cut voice, ducking from the transcript | 9:16 + 16:9 |
| `cinematic/` | music-structure edit, teal & orange, 2.39 bars on 16:9, speed ramp, whip, flash, zoom, light leaks, SFX | 16:9 + 9:16 |
| `promo-tutorial/` | beat-cut promo, hook, step lower thirds, CTA | 16:9 + 9:16 |
| `jumpcut-talk/` | dialogue, jump cut + punch-ins, J/L cuts, clean-minimal captions, 1:1 window on 9:16 | 16:9 + 9:16 |
| `epic-trailer/` | trailer structure: drone, riser, drop with impact/flash/shake, beat cuts, speed ramps (optical flow), whip, zoom-through, cards on black, silence, final title | 16:9 + 9:16 |
| `gaming-montage/` | beat-locked montage (style `gaming`): beat map of the music drives the cut density, punches/RGB/drop package + SFX (`effects` auto), FX transitions (glitch, zoom-blur, punch, spin, rgb), slam/glow text, big word, aggressive end screen over a freeze frame, motion blur only on the fast ramp; your own 60 fps clips via `VEP_GAMEPLAY` | 16:9 + 9:16 + 2160p |
| `ffbuild-test/` | synthetic engine test (no downloads): `run-test.ps1` | 16:9 |

```bash
python -I fetch_media.py --dest /path/media          # downloads + verifies size/SHA-256 (media.json), ~2.3 GB
VEP_MEDIA=/path/media VEP_OUT=/path/out python -I run_examples.py [--draft] [--vegas]
```
Media are **not** in the repository (size, and Mixkit forbids redistributing raw clips). Each download goes into
its own folder; nothing downloaded is executed. Credits and licences: `CREDITS.md` (generated from `media.json`).
`data/` holds the proofread transcripts and cut lists (derived from public-domain / CC BY sources) so the examples
render without running Whisper (`369.beatmap.json` is the beat map of the gaming example's music, `vep.py beatmap analyze`); regenerate them with `captions.py transcribe` + `fix` and `jumpcut.py`.
