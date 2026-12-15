# AGENTS.md

Guidance for coding agents working on this repository. If this file was loaded while the skill is being used to edit someone's video, it does not apply: follow `SKILL.md`.

## What this is

A Claude Code skill (`name: video-edit`) for editing talking-head, tutorial, explainer and Short videos: word-accurate cuts, GSAP scene pages locked to the spoken words, synthesized sound effects, loudness handling and frame-exact renders. Users clone it into `~/.claude/skills/video-edit`; Claude reads `SKILL.md` and runs the scripts from the user's own project folder. MIT.

## Layout

- `SKILL.md`: the long-video workflow Claude follows (frontmatter, intake, stages 0-7, scripts table).
- `reference/`: detail that `SKILL.md` points to. `audio.md` (cut rules, loudness, effects, captions), `style.md` (graphics, palette, transitions), `profile.md` (creator profile format), `edl.md` (the `work/edl.json` format).
- `scripts/`: the long-video pipeline. Python: `transcribe.py`, `cuts.py`, `build.py`, `verify.py`, `loudness.py`, `sfx.py`, `mix.py`, `serve.py`, with shared helpers in `_common.py`. Node: `render.mjs`, `audit.mjs`, with the headless-Chrome driver in `_cdp.mjs`.
- `template/`: the scene page users copy into their project as `scene/`. `engine.js` (timeline, `at()`, `cue()`, `?t=` / `?still` / `?demo`), `script.js` (the beats), `demo.js` (built-in demo program), `index.html`, `style.css`, `sfx/` (generated WAVs, ignored).
- `shorts/`: reels from a long video. `SHORTS.md` (workflow), `taste.md` (dated approved / rejected notes), `engine/` (1080x1920 reel engine), `tools/` (fetch, prep, joins, tighten, sheet, render, mix, sfx_fetch, camera and face tracking, tts), `examples/` (`topic-reel`, `web-reel`).
- `docs/images/`: pictures used by `README.md`.
- `README.md`: user docs in English, then the same content in Turkish under `## Türkçe`.

## Requirements

- Python 3.10+ with numpy (`requirements.txt`).
- ffmpeg and ffprobe on `PATH`.
- Node 20+. The Node scripts need a global WebSocket: built in on Node 22+; on 20/21 `scripts/_cdp.mjs` re-launches with `--experimental-websocket`. `shorts/tools/render.mjs` and `sitecap.mjs` are run as `node --experimental-websocket ...`.
- Google Chrome or Chromium. Set `CHROME=/path/to/chrome` if it is not in a standard location (read by `scripts/_cdp.mjs` and `shorts/tools/render.mjs`; `shorts/tools/sitecap.mjs` only uses the macOS Chrome path).
- One Whisper backend: `faster-whisper` (any OS) or `whisperkit-cli` (Apple Silicon). `transcribe.py --backend auto` picks whichever is installed.
- Optional: Pillow (labels in `shorts/tools/sheet.py`), yt-dlp (`shorts/tools/fetch.py`), macOS for `shorts/tools/faces.swift` (Apple Vision face tracking).
- There is no `package.json`: the Node scripts use built-in modules only.

## Checks

There is no test suite and no CI. From the repo root:

```bash
python3 -m py_compile scripts/*.py shorts/tools/*.py      # syntax; __pycache__/ is ignored
for f in scripts/*.mjs shorts/tools/*.mjs shorts/engine/*.js template/*.js shorts/examples/*/scene.js; do node --check "$f"; done
python3 scripts/cuts.py --help                            # every scripts/*.py has argparse --help
```

Do not run `--help` on `shorts/tools/sfx_fetch.py`, `shorts/tools/tts.py` or `shorts/tools/mix.py`: they read `sys.argv` directly, and `sfx_fetch.py --help` would treat `--help` as its output folder and start downloading.

Template smoke test, no footage needed (5600 is the default port; use another if it is taken, and stop the server afterwards):

```bash
python3 scripts/sfx.py lib --out template/sfx
python3 scripts/serve.py --project . --port 5600 &
node scripts/audit.mjs "http://127.0.0.1:5600/template/?demo" --every 0.5    # expect "0 problem(s)"
node scripts/render.mjs "http://127.0.0.1:5600/template/?demo" --stills out/stills --at 0,3,12
```

For anything that touches `transcribe.py`, `cuts.py`, `build.py`, `verify.py`, `mix.py`, `render.mjs` or `template/engine.js`, also run the sample-clip test in `CONTRIBUTING.md`.

## Conventions

- **SKILL.md frontmatter:** `---` on line 1, then `name: video-edit` (the folder name the README installs into) and one `description:` line that says what the skill does and when to use it, including the Reels / Shorts trigger that routes to `shorts/SHORTS.md`. Claude Code truncates descriptions in the skill listing at 1,536 characters.
- **SKILL.md is the workflow, not the reference.** It is about 210 lines. Put detail in `reference/*.md` or `shorts/*.md` and point to it from the stage that needs it ("read `reference/audio.md` before any cut").
- **Commands in the docs** use `$SKILL/...` (the skill folder, set once in the shell) and run from the user's project folder with `--project .`. Outputs go to that project's `work/`, `scene/` and `out/`, never into the skill folder.
- **Script names:** one lowercase word per tool (`cuts.py`, `audit.mjs`). Shared helpers start with `_` (`_common.py`, `_cdp.mjs`) and are not run directly.
- **Script headers:** Python files start with `#!/usr/bin/env python3` and a docstring with a `usage:` block that is also the `--help` text (`argparse.ArgumentParser(description=__doc__, ...)`). Node files start with a `// usage:` comment. Change the usage text together with the flags.
- **Dependencies:** standard library + numpy in Python, built-in modules in Node. A new dependency goes into `requirements.txt`, both README sections and the "Requirements" line in `SKILL.md`, and should be discussed first.
- **Measure, do not guess:** cut points come from the 10 ms energy envelope, sync from the shared timeline clock, checks from re-transcription (`verify.py`, `shorts/tools/joins.py`). New features should report numbers the user can check.
- **Dated notes:** `shorts/taste.md`, the dated rules in `shorts/SHORTS.md` and its "Pitfalls already paid for" table record real review outcomes. Add new entries with a date; do not rewrite or delete old ones unless the maintainer asks.
- **Docs in step:** a new, renamed or removed script must be updated in its usage text, the `SKILL.md` "Scripts" table (long-video scripts) or `shorts/SHORTS.md`, the README "What is inside" block, and the Turkish section where it says the same thing.

## Do not

- Rename `name: video-edit`, move the frontmatter off line 1, or reduce the description so it no longer says when to use the skill.
- Grow `SKILL.md` with reference material, or repeat the same rule in several files.
- Add voice processing by default (noise reduction, EQ, compression, gates). `build.py` applies one linear gain; `--highpass` and `--limiter` stay opt-in. See `reference/audio.md`, section 1.
- Commit media or generated files. `.gitignore` covers `work/`, `out/`, `template/sfx/*.wav`, `__pycache__/` and `*.pyc`, but not `src/`, `scene/`, `media/` or `shared/`, so build test projects outside the repo.
- Commit Mixkit sound files (their licence forbids redistribution; `shorts/tools/sfx_fetch.py` downloads them per user), third-party logos, anyone's footage, a creator profile (`~/.claude/video-edit/`) or API keys (`shorts/tools/tts.py` reads `$FISH_API_KEY` or `~/.config/fish-audio/key`).
- Document a command, flag or path without reading the script's argparse block (or `sys.argv` handling) first.

## Verifying a change

1. Run the checks above.
2. Docs: every command, flag and path you mention exists; `SKILL.md` frontmatter is intact; the English and Turkish README sections still agree.
3. Pipeline scripts: run the sample-clip test on `main` and on your branch, and compare the program length and cut count printed by `cuts.py`, `work/verify.txt` and the `loudness.py` numbers.
4. Template or engine: the smoke test, then look at the stills, including `t=0` (the first frame must not show beats that belong later).
5. Say in the PR what you could not check (Linux or Windows, the other Whisper backend, face tracking off macOS, reels).
