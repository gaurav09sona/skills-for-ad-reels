# video-editing-pro

A professional video-editing toolkit and **Claude Code skill**: describe a timeline in one JSON job and get
finished, platform-ready videos in **16:9 and 9:16** — animated word-by-word captions, cinematic looks, jump cuts,
reframing, lower thirds, sound design, loudness to spec and an automatic QC with contact sheets. Renders with
**ffmpeg** on Windows, Linux and macOS; optionally builds an editable **VEGAS Pro 19** project from the same job.

| Short with animated captions (9:16) | Cinematic (16:9, 2.39) |
|---|---|
| ![short](docs/img/short-story-9x16.jpg) | ![cinematic](docs/img/cinematic-16x9.jpg) |
| **Promo / tutorial (9:16)** | **Talking heads: jump cuts + 1:1 window (9:16)** |
| ![promo](docs/img/promo-tutorial-9x16.jpg) | ![talk](docs/img/jumpcut-talk-9x16.jpg) |
| **Epic trailer (16:9, 2.39)** | **Epic trailer (9:16)** |
| ![epic](docs/img/epic-trailer-16x9.jpg) | ![epic vertical](docs/img/epic-trailer-9x16.jpg) |
| **Gaming montage: beat-synced intro (16:9)** | **Gaming montage: slam end screen (9:16)** |
| ![gaming](docs/img/gaming-montage-16x9.jpg) | ![gaming vertical](docs/img/gaming-montage-9x16.jpg) |

Stills from the examples (media: Mixkit, Blender Foundation *Tears of Steel* CC BY 3.0, LibriVox — see
[`examples/CREDITS.md`](examples/CREDITS.md)).

## Features

- **One job, every format**: `"formats": ["16x9", "9x16"]`, per-format overrides (`byFormat`), templates (`extends`).
- **Captions**: local Whisper transcription with word timestamps (faster-whisper, GPU/CPU), proofreading,
  presets `tiktok-bold`, `clean-minimal`, `karaoke`, `documental`; SRT and transparent overlays for NLEs.
- **Titles**: hooks, lower thirds, chapter labels, cinematic titles, end cards, progress bars — sized and placed per
  format inside platform safe zones, with backing plates.
- **Cinematic**: generated LUT looks (teal & orange, film, bleach, night, noir), S-curve, halation, grain,
  vignette, 2.39 letterbox, speed ramps, whip pans, zoom-throughs, flashes, procedural light leaks, synthesised SFX.
- **Motion graphics without After Effects**: effects tracks (flash, shake, punch zoom, RGB split, glitch, tint,
  hue cycle, edge blur, card, letterbox…), FX transitions (glitch, spin, zoom-blur, punch…), animated and kinetic
  text with glow, end screens that match the edit (aggressive / cinematic / neon / clean) — ffmpeg + libass only.
- **Beat-locked editing**: beat maps with kicks, snares, drops and sections drive cut density, effects and SFX;
  word-timed **song lyrics** (vocal stem + Whisper + alignment to the lyric text) as captions for music edits.
- **PvP / combo montages**: hit and combo detection, combo-centric beat montages (kills on strong beats), typed intros
  on black with key clicks and a PUM into the song, neon text, outlines and saturation pops on hits, localised
  slam end cards with socials, fast numbered previews, GPU (NVENC) encoding with a CPU cap.
- **Gaming**: HUD-aware 9:16 (keep the HUD as a steady band or crop it out), 60/120/240 fps kept, slow motion on hits,
  motion blur only on fast ramps, `style` presets for montages, PvP edits and server trailers.
- **Editing**: silence-based jump cuts, punch-ins, focus reframing (automatic suggestions), window layouts,
  stabilisation, J/L cuts, beat grid.
- **Audio**: voice chain (denoise, de-ess, compression), ducking from a track or the transcript, envelopes,
  −14 LUFS / −1 dBTP normalisation by default.
- **Quality levels** `draft|standard|high|max|master` × any resolution (720p–2160p, vertical too) × fps (24–144):
  bitrate/CRF/preset for x264, x265, NVENC, AMF, QSV, VideoToolbox, ProRes; YouTube gets 4K by default.
- **Memory-aware renders**: decoding, cropping and scaling at the source, proxies, hardware decoding, and an automatic
  segmented render when the timeline would not fit (`memory: auto` keeps 4 GB free); peak RAM recorded per render.
- **QC**: format/codec/colour tags, loudness, black/freeze/silence, letterbox detection, bitrate per quality level,
  duplicated frames, exposure and grade consistency, 1:1 crops, contact sheets with exact
  timecodes, centre guide and safe zones; builder warnings for text outside safe zones, text over text and
  double text in crossfades.
- **VEGAS Pro 19 (optional)**: `vegas_prep.py` turns a job into editable `.veg` projects (native tracks, envelopes,
  ducking, adjustment-track grade) with ffmpeg-only parts baked into transparent overlays.

## Requirements

ffmpeg ≥ 6.1 (with libass, libx264, vid.stab, zscale) and Python ≥ 3.9 — standard library only.
Optional: faster-whisper in a local venv (transcription), VEGAS Pro 19 + the `vegas-pro-19` skill (Windows).
Details: [`docs/install.md`](docs/install.md).

## Install as a Claude Code skill

```bash
git clone https://github.com/Happyuky7/video-editing-pro-ai-skill ~/.claude/skills/video-editing-pro   # all projects
# or: <project>/.claude/skills/video-editing-pro                   # one project
```
Then ask Claude things like *"make a 30 s vertical short with animated captions from interview.mp4"* or
*"export this job for TikTok and YouTube"*; the skill's `SKILL.md` drives the workflow.

## Quick start

```bash
cd video-editing-pro
python scripts/vep.py --help
python -I examples/fetch_media.py --dest ~/vep-media        # ~2.3 GB of freely licensed media, hash-checked
VEP_MEDIA=~/vep-media python -I examples/run_examples.py    # renders every example in every format + QC + sheets (hours on a CPU)
```

A minimal job:

```jsonc
{
  "formats": ["16x9", "9x16"],
  "project": { "fps": 30 },
  "look": "film",
  "tracks": [
    { "type": "titles", "items": [ { "style": "hook", "text": "Three tips in 30 seconds", "start": 0, "length": 2 } ] },
    { "type": "captions", "words": "voice.words.json", "preset": "tiktok-bold" },
    { "type": "video", "events": [
      { "file": "broll-4k.mp4", "start": 0, "length": 30, "fit": "fill",
        "byFormat": { "9x16": { "focus": [0.45, 0.5] } } } ] },
    { "type": "audio", "name": "VOICE", "voice": "light", "events": [ { "file": "voice.wav", "start": 0, "length": 30 } ] },
    { "type": "audio", "name": "MUSIC", "volumeDb": -9, "duck": { "under": "VOICE", "db": -10 },
      "events": [ { "file": "music.mp3", "start": 0, "length": 30, "fadeOut": 2 } ] }
  ],
  "render": { "file": "out/tips-{format}.mp4" }
}
```
```bash
python scripts/vep.py captions transcribe voice.wav -o voice.words.json
python scripts/vep.py build job.json --qc
```

## Documentation

| | |
|---|---|
| [docs/job-format.md](docs/job-format.md) | every job field (+ [JSON Schema](schema/job.schema.json)) |
| [docs/engines.md](docs/engines.md) | ffmpeg ↔ VEGAS equivalence |
| [docs/styles-shorts.md](docs/styles-shorts.md) · [cinematic](docs/styles-cinematic.md) · [tutorial/promo/talking heads](docs/styles-tutorial.md) | style guides |
| [docs/vertical-vs-horizontal.md](docs/vertical-vs-horizontal.md) | one job, both formats; vertical rules |
| [docs/render-recipes.md](docs/render-recipes.md) | outputs per destination, quality levels, YouTube 4K upload |
| [docs/styles-gaming.md](docs/styles-gaming.md) | 60/120 fps gaming montages |
| [docs/performance.md](docs/performance.md) | memory and speed: strategies and measured peaks |
| [docs/faq.md](docs/faq.md) | troubleshooting |
| [references/](references/) | the editing craft the skill follows (rhythm, audio, colour, delivery specs with sources) |
| [templates/](templates/) | starting jobs: short, promo, tutorial, cinematic, vlog |

## Examples

| Example | Shows |
|---|---|
| [`short-story`](examples/short-story/job.json) | narrated short: LibriVox voice with tightened pauses, tiktok-bold captions, B-roll per format (native vertical clips / 4K reframes), music ducked from the transcript, progress bar, end card |
| [`cinematic`](examples/cinematic/job.json) | cut to the music's structure, teal & orange look with 2.39 bars (16:9 only), smash to black, title on the hit, speed ramp, whip pan, flash, zoom-through, light leaks, synthesised riser/impact/whooshes |
| [`promo-tutorial`](examples/promo-tutorial/job.json) | beat-cut promo with hook, step lower thirds, stabilised punch-ins, CTA end card over a blurred shot |
| [`epic-trailer`](examples/epic-trailer/job.json) | trailer structure on the music: tension, riser, drop with impact + flash + shake, beat cuts with speed ramps (optical-flow slow motion), whip, zoom-through, cards on black, the music's silence, final hit with a big tracked title |
| [`gaming-montage`](examples/gaming-montage/job.json) | 60 fps montage: velocity edits with motion blur, zoom punches, camera shake, impact flashes, kill callouts; 9:16, a YouTube 4K upload variant and a 120 fps cut; your own 60/120 fps captures via `VEP_GAMEPLAY` |
| [`jumpcut-talk`](examples/jumpcut-talk/job.json) | dialogue (*Tears of Steel*): jump cut, punch-ins on the speaker, J-cut in, L-cuts out, clean-minimal captions; on 9:16 a 1:1 window over a blurred copy |

## Limitations

- ffbuild composites every layer at full resolution (measured 0.15–0.25× real time for 1080p trailers and montages on a 12-core CPU; optical-flow
  interpolation is ~50× slower than real time). Measured times and memory: [docs/performance.md](docs/performance.md).
- Text widths are estimated (no font metrics in the standard library): the QC sheet is the final judge.
- libass draws monochrome emoji only.
- `reframe.py` follows motion/detail, not faces; check its keyframes on interviews.
- The VEGAS look is an approximation; baked overlays are large (ProRes 4444).
- Platform safe zones and loudness practices change; `references/delivery.md` lists sources and dates.

## Authors and credits

- **[Happyuky7](https://github.com/Happyuky7)** — author and maintainer: idea, direction, style references, testing on
  real edits and every round of feedback.
- **Claude (Anthropic)** — co-author: wrote the code, scripts and documentation with Happyuky7 in Claude Code.

Third-party media, fonts and tools keep their own credits: [`examples/CREDITS.md`](examples/CREDITS.md),
[THIRD_PARTY.md](THIRD_PARTY.md).

## Licence

Code: MIT, see [LICENSE](LICENSE). Bundled fonts: SIL OFL 1.1. Third-party details:
[THIRD_PARTY.md](THIRD_PARTY.md). Changes: [CHANGELOG.md](CHANGELOG.md). Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).
