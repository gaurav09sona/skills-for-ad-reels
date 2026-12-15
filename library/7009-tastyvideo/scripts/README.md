# tastyvideo scripts

Run every command from this folder (`cd scripts`). `<project>` = a folder with an `index.html` (absolute or relative
path). `PY` = `.venv/bin/python` (`.venv/Scripts/python.exe` with Windows Python; created by setup). Library files are served at `/lib/...` to the page.

## Setup

| Command | What it does |
|---|---|
| `sh setup.sh check` | report what is installed and which system tools are missing |
| `sh setup.sh core` | npm packages, Playwright headless Chromium, `.venv` from `requirements.txt` (~350 MB) |
| `sh setup.sh voice` | + kokoro-onnx, edge-tts, faster-whisper and the Kokoro model (~350 MB; Whisper downloads ~145 MB on first check) |
| `sh setup.sh music` | + numba for `audio/pluck.py` |

System tools (not installed by setup): Node 20+, ffmpeg + ffprobe, uv or Python 3.11-3.13. On Windows run the `.sh`
tools from Git Bash or WSL. Renders longer than a few seconds belong on a fast machine, ideally with a GPU.

## Layout

| Path | What it is |
|---|---|
| `lib/util.js` | `U`: clamp, lerp, smoothstep, seeded `rng`, `hash`, `stepTime`, easing, glyph checks |
| `lib/motion.js` | `MO`: easings, springs, stagger, stepping, beat helpers, motion tokens (`MO.EASE`, `MO.DUR`, `MO.STAGGER`, `MO.springZ`); `U.setStage(w, h)` |
| `lib/camera.js` | `CAM`: world camera, keyframes, push-to, parallax, world-to-screen |
| `lib/kit.js` | `KIT`: resample, ribbon (variable-width line), warps, star, blob, label |
| `lib/paint.js` | `PAINT`: caches, noise, textures, rough lines, base-layer renderers, particles |
| `lib/transitions.js` | `TRANSITIONS`: 26 transitions `(c, A, B, p, o)` |
| `lib/outline-rig.js` | `ORIG`: skeleton + continuous-outline characters, IK, pose blending, walk cycle |
| `lib/shots.js` | `SHOTS.film(cfg)`: shot list -> page contract (DUR, render, READY, EV, TEXTS, SHOT_LIST) |
| `render/` | capture, QA, mux and subtitle tools (below) |
| `audio/` | `sfx.py` procedural foley + mix helpers, `beats.py` drum kit + grooves + pump + glue/master, `pluck.py` plucked strings, `sampler.py` sampled instruments |
| `tts/` | `tts.py` (Kokoro), `tts_edge.py` (edge-tts), `voice_fx.py` (character voices: villain, whisper, giant, psst), `asr_check.py` (faster-whisper check) |
| `tools/` | `breakdown.py`, `compare.py`, `key_green.py`, `key_split.py`, `subzone_gate.py` |
| `picturebook/` | separate Vite + TS starter for pen-line + watercolour picture books (own engine, TTS, music, stills, recorder, `flicker-check.py`, `check-stills.py`, `pc-render.ps1`); see [picturebook/README.md](picturebook/README.md) and [../references/styles/pen-watercolor-picturebook.md](../references/styles/pen-watercolor-picturebook.md) |

## Render

| Command | What it does |
|---|---|
| `node render/still.mjs <project> <t> [<t> ...] [--range a:b:step] [--prefix t_] [--out dir]` | review stills as JPEG (default `<project>/stills/`) |
| `node render/video.mjs <project> [--fps 24] [--workers 3] [--out <project>/out/video.mp4]` | all frames to H.264, parallel workers (up to 6); each version needs its own `--out` |
| `node render/events.mjs <project> [--out file]` | export `{dur, ev}` to `<project>/events.json` |
| `node render/readcheck.mjs <project> [--step 0.04] [--latin-cps 15] [--cjk-cps 4.5] [--pad 1.5] [--min 1.5]` | every `TEXTS(t)` entry stays in frame and unchanged long enough to read |
| `node render/qa.mjs <project> [--fps 12] [--skip 0.35] [--band 0.852] [--out dir]` | determinism, ms/frame, motion %, still pairs, jumps, near-blank, text framing -> `qa/qa.md` |
| `PY render/sheet.py out.jpg img... [--cols 4] [--w 480]` | contact sheet |
| `PY render/srt.py cues.json out.srt` | subtitles from `[{t0, t1, text}]` |
| `PY render/audio_qa.py film.mp4 events.json [--fps 24] [--types a,b] [--skip vo] [--csv out.csv]` | sound checks on the decoded film: per-event sync offset and hit-over-bed dB, phone-band and sub-60 Hz share, DC, LUFS, true peak (exit 1 = something flagged) |
| `sh render/mux.sh video.mp4 mix.wav out.mp4 [fps=24] [grain=2]` | mux + two-pass loudnorm to -14 LUFS / true peak -1.2 dB, optional grain; prints loudness |

All page tools take `--size WxH` (default 1920x1080, even numbers) and `--q 'k=v&...'` (reaches the page as
`location.search`). A page error or a 404 on a script stops the tool (exit 1); other missing files only warn. Tools
wait up to 180 s for `window.READY`.

## Audio and voice

| Command | What it does |
|---|---|
| `PY tts/tts.py lines.json out_dir` | Kokoro offline. `[{id, text, voice?, speed?, lang?}]` (defaults `af_bella`, 0.92, `en-us`); writes `<id>.wav` + `dur.json` |
| `PY tts/tts_edge.py lines.json out_dir [--voice en-US-AndrewNeural] [--rate +0%] [--pitch +0Hz]` | edge-tts online; per line `voice`, `rate`, `pitch`, `say`; same outputs; exit 2 when offline |
| `PY tts/voice_fx.py lines.json raw_dir out_dir [--preset villain\|whisper\|giant]` | character voice on TTS lines (pitch + formants down, growl, rasp, doubled voice, room); per line `fx` (a preset or `psst`); 48 kHz stereo + `dur.json`; check the output with `asr_check.py --model small.en` |
| `PY tts/asr_check.py lines.json voices_dir [--lang en\|zh\|auto] [--threshold 0.92] [--model base]` | speech-to-text check; writes `words.json`; an `asr` field overrides the expected text |
| `from audio import sfx` | `click`, `whoosh`, `thump`, `ding`, `pop`, `step`, `crash`, `rumble`, noise + filters, `compress`, `limit`, `add(buf, x, at, gain, pan)` |
| `from audio import beats` | `Kit` (kick with phone-speaker knock, clap, bigsnare, snare, hat, ohat, tom, taiko, crash), `Drums(n, bpm).groove(beat, nb, 'soft'\|'dark'\|'drive'\|'peak'\|'pound', v, fill)`, `.bus()`, `pump(M, kicks)`, `duck_spans`, `glue`, `master` |
| `from audio import pluck` | `pluck('guqin', 'D3', 4, bend=..., vib=...)`, `strum(...)` (needs the music tier) |
| `from audio import sampler` | `note`, `hit`, `chord`, `render(events)`, `room` (reverb), `info()`, `credits(names)` |

**Sampled instruments.** `sampler.py` expects sample libraries under `audio/instruments/<lib>/`: `vsco2ce`
(VS Chamber Orchestra Community Edition, CC0), `vcsl` (Versilian Community Sample Library, CC0), `freepats`
(FreePats, CC0), `karoryfer` (Karoryfer / sfzinstruments, CC0), `salamander` (Salamander Grand Piano V3, CC BY 3.0).
Download each from its publisher, keep the folder layout the registry in `sampler.py` names (`src=` paths), then run
`PY -c "from audio import sampler; sampler.build_index()"` once (needs `librosa`). For most films numpy synthesis
and `pluck.py` are enough and need no download.

## Environment variables

| Variable | Meaning |
|---|---|
| `PLAYWRIGHT_CHROME` | use this Chrome / headless-shell executable instead of Playwright's |
| `TV_ANGLE` | WebGL backend (`metal` default on macOS; `default` passes none) |
| `RENDER_SLOTS` | limit concurrent full renders across processes |
| `TV_COLOR=bt709` | `mux.sh` writes limited-range BT.709 instead of the default full-range output |
| `WHISPER_MODEL` | Whisper model for `asr_check.py` (default `base.en` for English, `base` otherwise; `small` is better for Chinese) |
| `HF_ENDPOINT` | Hugging Face mirror for the Whisper download |

## Exit codes

| Tool | 0 | 1 | 2 |
|---|---|---|---|
| render tools | done | page error, missing required file, ffmpeg failure | usage, no `index.html`, `--out` busy |
| `readcheck.mjs` | all texts long enough | some too short / never fully visible | no `TEXTS` |
| `qa.mjs` | deterministic | frames differ between renders of the same t | usage |
| `mux.sh` | film written | any failure | - |
| `asr_check.py` | all lines pass | mismatches | model failed to load |
| `tts_edge.py` | done | bad input | network unreachable |
| `audio_qa.py` | all checks pass | something flagged | usage / unreadable file |
| `subzone_gate.py` | band clean | graphics in the band | - |
