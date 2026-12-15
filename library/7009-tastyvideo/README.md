# tastyvideo

An agent skill for making animated films where **every frame is drawn by code**. A deterministic `render(t)`
function paints each frame on an HTML canvas, headless Chromium captures it, and ffmpeg muxes it with a voiceover,
music and sound effects built on the same timeline. No stock footage, no video generation.

The agent entry point is [`SKILL.md`](SKILL.md). It routes each request to the right reference and walks through
the workflow: treatment, then approved stills, then voice, sound, animation, render and QA.

## What's inside

| Path | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The skill: task router, workflow, non-negotiable rules, environment, delivery checklist |
| [`references/story/`](references/story/) | Script writing, story structure, the treatment (`TREATMENT.md`) |
| [`references/directing/`](references/directing/) | Directing, shot rules, recreating a reference animation |
| [`references/sound/`](references/sound/) | TTS voices, speech check, procedural music and foley, the mix |
| [`references/animation/`](references/animation/) | The page contract, shots engine, camera, transitions, character rigs |
| [`references/styles/`](references/styles/) | Optional looks: painted brush, pixel art, Papercut Cozy, pen + watercolour picture book, sketchbook |
| [`references/qa/`](references/qa/) | QA before delivery, and a pitfalls table |
| [`scripts/`](scripts/) | Render, QA, audio and TTS tools (`render/`, `lib/`, `audio/`, `tts/`, `tools/`), plus the picture-book starter |
| [`templates/`](templates/) | `TREATMENT.md`, `spec.json`, a 2 s `example-film/`, and a starter per style |

## Styles

- **Default** – flat vector shapes on the `scripts/lib/` engine (`templates/example-film/`).
- **Painted brush** – watercolour and ink with boiling lines and chunky beat-locked characters, p5.js + p5.brush on
  the GPU (`templates/painted-brush/`).
- **Pixel art** – 16-bit look at native 320x180, scaled 6x nearest-neighbour (`templates/pixel-art/`).
- **Papercut Cozy** – torn-paper collage with stepped 10 fps boil (`templates/papercut-cozy/`).
- **Pen + watercolour picture book** – chapters that draw themselves on, Vite + TypeScript engine
  (`scripts/picturebook/`).
- **Sketchbook** – coloured pencil on warm paper with construction marks and an 8 fps character boil
  (`templates/sketchbook/`).

| Painted brush | Papercut Cozy | Pixel art |
|---|---|---|
| ![Painted brush contact sheet](references/styles/examples/painted-brush-contact.jpg) | ![Papercut Cozy contact sheet](references/styles/examples/papercut-cozy-contact.jpg) | ![Pixel art contact sheet](references/styles/examples/pixel-art-contact.png) |
| **Pen + watercolour picture book** | **Sketchbook** | |
| ![Pen + watercolour picture book contact sheet](references/styles/examples/pen-watercolor-picturebook-contact.jpg) | ![Sketchbook contact sheet](references/styles/examples/sketchbook-contact.jpg) | |

More stills and notes in each style guide under `references/styles/`.

## Requirements

- Node 20+, ffmpeg and ffprobe on `PATH`.
- [uv](https://docs.astral.sh/uv/) (recommended) or Python 3.11-3.13.
- Google Chrome for the painted-brush, pixel-art and sketchbook renderers (others use Playwright's headless Chromium).
- A GPU is strongly recommended for the painted-brush style.
- On Windows, run the `.sh` tools from Git Bash or WSL.

## Setup

```sh
sh scripts/setup.sh check          # report what is missing
sh scripts/setup.sh core           # npm packages, headless Chromium, Python .venv (~350 MB)
sh scripts/setup.sh voice          # + offline Kokoro TTS model (~350 MB download), edge-tts, faster-whisper
sh scripts/setup.sh music          # + numba for the plucked-string synth
```

Starters with their own `package.json` (`templates/painted-brush/`, `scripts/picturebook/`) need `npm install`
in their folder.

Environment variables (all optional):

| Variable | Used by | Purpose |
|---|---|---|
| `CHROME` | painted-brush, pixel-art, papercut, sketchbook, picture-book renderers | path to Chrome if it is not in the default location |
| `PW_CORE` | papercut-cozy, pixel-art, sketchbook renderers | path to a `playwright-core` install if not `scripts/node_modules` |
| `HF_ENDPOINT` | `tts/asr_check.py` | Hugging Face mirror for the Whisper model download |
| `VOLC_TTS_APPID`, `VOLC_TTS_TOKEN` | `scripts/picturebook/tools/tts/tts_book.py` | optional Volcengine (Doubao) TTS; edge-tts is used without them |

## Quick start

```sh
sh scripts/setup.sh core
cd scripts
node render/still.mjs ../templates/example-film 0.5 1.5  # stills at t = 0.5 s and 1.5 s
sh ../templates/example-film/build.sh                     # the whole 2 s example film with sound
```

## Using it as an agent skill

Copy or clone this folder into your agent's skills directory (the folder that contains `SKILL.md` is the skill)
and ask for an animated video. The skill asks one round of questions, writes a treatment, and stops for approval
of the stills before animating.

## How it works, in one paragraph

Every frame is a pure function of time: nothing carries over between frames, and any randomness is seeded, so the
same `t` always gives the same pixels and a film can be rendered in parallel, in any order. Shots, beats, sound
events, voice lines and subtitles all come from one timeline, so the picture locks to the music grid. QA scripts
check determinism, motion in every shot, text readability, loudness and black frames before delivery.

## Credits and licences

Code and docs: MIT ([`LICENSE`](LICENSE)). Bundled fonts, npm/Python dependencies, optional sample libraries and
credited sources are listed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). Every film made with the skill
gets its own `CREDITS` file listing the third-party assets it used.
