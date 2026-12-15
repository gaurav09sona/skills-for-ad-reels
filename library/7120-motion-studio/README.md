# Motion Studio

A Claude Code skill that makes motion graphics and videos from code. Claude writes each piece as an HTML/JS scene, renders it frame by frame in headless Chrome with motion blur, scores it to a beat grid, checks the frames with measuring scripts and a fresh reviewer, and exports every format from one timeline.

It handles:

- sermon series bumpers and countdowns
- Meta ads (4:5 and 9:16 pairs)
- Reels and Shorts animations
- YouTube kits: intros, lower thirds, end cards
- seamless loops for screens and backgrounds
- animated explainers and product reels
- graphics and captions over talking-head footage (YouTube, podcast or sermon clips)
- voice-overs and word-synced captions (optional, with ElevenLabs)

Built by Thomas Costello at REACHRIGHT for church and ministry video work.

## Requirements

- **Claude Code.**
- **Python 3.12** (the version it is tested on; 3.10 or newer should work).
- **Python packages:**
  - required: `numpy`, `scipy`, `Pillow`, `opencv-python`, `playwright`
  - optional: `faster-whisper` (word timings for a recorded voice take and footage transcripts) and `librosa` (beat detection on a music track)
- **Chromium for Playwright:** `python -m playwright install chromium`.
- **ffmpeg and ffprobe** on your PATH. Time-stretching a music track uses ffmpeg's `rubberband` filter, which most full builds include.
- **Node.js** is not needed.
- **ElevenLabs account** (optional), for generated music, sound effects and voice. The docs also mention vidIQ music as a fallback, which needs the vidIQ connector in Claude Code (optional).

```
pip install numpy scipy Pillow opencv-python playwright
pip install faster-whisper librosa        # optional
python -m playwright install chromium
```

## Install

Clone or copy this folder to your Claude Code skills folder:

```
git clone https://github.com/reachrightstudios/claude-motion-studio.git ~/.claude/skills/motion-studio
```

On Windows that is `%USERPROFILE%\.claude\skills\motion-studio`. Restart Claude Code and the skill is available.

## Quick start

Ask Claude in plain words:

```
Make me a 15-second sermon bumper for a series called "Rooted".
Make a 9:16 Reel announcing our Easter services.
Make lower thirds for our podcast host.
```

Claude then:

1. Asks two short rounds of questions, with its best answers already filled in.
2. Renders two different style frames as stills. You pick one.
3. Sends a draft with real timing and sound. You approve it or say what to change.
4. Renders the finals in every format, checks safe zones, loudness, colour tags and flash frames, and puts the files in the project folder.

Say "autopilot" to skip the questions and the draft check. Claude lists every assumption it made when it delivers.

You can also scaffold a project yourself:

```
python tools/new_project.py --dir /path/to/rooted-bumper --slug rooted-bumper --title "Rooted" --brand example --type sermon-bumper
cd /path/to/rooted-bumper/build
python render.py check
python render.py stills --t 1,5
```

Piece types: `sermon-bumper`, `meta-ad`, `product-reel`, `youtube-kit`, `explainer`, `loop`, `talking-head`. Run `python tools/new_project.py --help` for the defaults of each.

## Add your brand

`brands/example/` is a neutral placeholder kit (colours, two free fonts, placeholder logos) so everything works on day one. Make your own kit before you ship anything: copy `brands/example/` to `brands/<your-brand>/`, then swap in your colours, your fonts and your logo files, and write your brand rules in `brand.md`. `brands/README.md` has the format.

Only bundle fonts you are licensed to redistribute. The engine renders from the font files in the kit, not from installed system fonts.

## ElevenLabs (optional)

Music, sound effects and voice-overs can come from ElevenLabs. The skill asks before every call that spends credits.

Set your API key in one of two ways:

- the environment variable `ELEVENLABS_API_KEY`, or
- a file holding the line `ELEVENLABS_API_KEY=...`, with its path in the environment variable `ELEVENLABS_CREDENTIALS`. Keep that file out of git (`.gitignore` already ignores `credentials.env` and `*.env`).

Check it with `python engine/elevenlabs.py check`. The key is never printed.

For voice-overs, the scaffold sets the voice name to "My Voice". Name your own cloned voice "My Voice" in ElevenLabs, or put its real name in the project's `build/script.json`.

## How it learns

Two files at the skill root grow as you use it:

- `taste.md` records your preferences and one-time answers, so you're never asked twice.
- `ledger.md` records the look of every shipped piece, so new pieces don't repeat old ones.

Both start empty.

## Layout

- `SKILL.md`: the workflow Claude follows.
- `engine/`: renderer, audio, QA and export code. Each project gets its own copy, so old projects keep working when the engine changes. Refresh one with `python tools/new_project.py --update-engine --dir <project>`.
- `playbooks/`: one per piece type.
- `references/`: motion craft, styles, sound, formats, critique and troubleshooting notes.
- `templates/docs/`: the brief, shot list and review templates copied into each project.
- `tools/`: the project scaffold, a logo tracer and the tested recipe library.
- `brands/`: brand kits.

## Licences

- Motion Studio's own code and docs: MIT, see `LICENSE`. Copyright (c) 2026 Thomas Costello / REACHRIGHT.
- `engine/lib/vendor/gsap/`: GSAP 3.15.0 by GreenSock, vendored unmodified under the GSAP Standard "No Charge" License (https://gsap.com/standard-license/).
- `engine/lib/vendor/lottie/`: lottie-web 5.13.0 by Airbnb, vendored unmodified, MIT (see its `LICENSE`).
- `brands/example/fonts/`: Raleway and Hanken Grotesk, SIL Open Font License 1.1 (see `OFL.txt`).
- Music, sound effects, Lottie files and footage you add carry their own licences. Each project logs them in `docs/sources.md`.
