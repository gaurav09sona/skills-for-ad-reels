# FAQ and troubleshooting

**`ffmpeg failed … No such filter: 'ass'` / `'vidstabdetect'` / `'lut3d'`** — your ffmpeg build lacks libass /
vid.stab. Use a full build (gyan.dev on Windows, `apt install ffmpeg` on Ubuntu ≥ 24.04, Homebrew on macOS).

**`unresolved variable in ${VEP_MEDIA}/…`** — set the variable (`export VEP_MEDIA=/path/media`, PowerShell
`$env:VEP_MEDIA="D:\media"`) or define it in the job's `vars`.

**Validation errors** — `python scripts/vep.py validate job.json` prints every problem with its JSON path
(`$.tracks[2].events[0].length: number required`). The builder refuses to render invalid jobs (exit code 2).

**Captions are too small/large or in the wrong place** — tune per track: `"options": {"size_v": 0.11, "y_v": 0.6}`.
Positions are clamped to the safe zone; check the contact sheet (red box).

**Whisper transcription is slow / says `cublas64_12.dll not found`** — install the CUDA 12 wheels in the venv
(`docs/install.md`); otherwise it runs on the CPU (correct, ~5× slower).

**Words are wrong / timings off at the start** — always proofread: `captions.py fix` (replace/drop words keeping
timings). Whisper often starts a phrase early after silence; the jump-cut handles (0.12 s) absorb most of it.

**`text overlap` warning** — two texts share screen space at the same time (e.g. a lower third over captions).
Move one (`y`, `anchor`) or shift it in time. **`crossfade between two text/graphic events`** — fade one out, then
the other in.

**`invades the 'universal' safe zone`** — the text box (estimated) leaves the platform-safe rectangle; use
`anchor`, a smaller `size` or fewer words.

**QC FAIL `black frames … in the middle`** — an unintended gap. Intended black (smash cut) is accepted when it
comes from a gap in the job (`ffbuild --qc`), or pass `--allow-black 15.6-16.3` to `qc.py`.

**QC WARN `letterbox/pillarbox bars`** — on 9:16 the material was not framed for vertical (see
`vertical-vs-horizontal.md`). For an intended 2.39 look, `--allow-bars` (automatic with `look.letterbox`).

**QC WARN `loudness range`** — very dynamic music/voice; compress the music (`ffmpegAf`) or ride it with
`volumeEnvelope`.

**Render is slow** — ffbuild composites every layer at full size: `--draft`, `--encoder auto`, fewer simultaneous
layers, or render sections (`render.start/length` trims after compositing, so split the job instead).

**VEGAS: nothing happens / dialog / no `.veg`** — see the `vegas-pro-19` skill (working directory, one instance,
`.veg` save fix in VegasBuild v2). `vegas_prep.py` needs that skill next to this one or `VEP_VEGAS_SKILL`.

**VEGAS look differs from ffmpeg** — it is an approximation on an adjustment track; titles/captions/effects that
must match exactly are baked from the ffmpeg engine.

**Linux/macOS fonts** — captions and titles use the bundled OFL fonts (`fonts/`); `text` events also look there
first, then the system (fontconfig / macOS folders, Windows registry).
