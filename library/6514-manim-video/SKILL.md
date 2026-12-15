---
name: manim-video
description: Make a narrated 16:9 maths or science explainer video with Manim, from a blank machine to a finished, voiced 1080p60 MP4 with captions. This is the hub of the manim-video skills. It plans the video, creates the project folder and runs the phases in order through manim-video-setup (Manim, LaTeX, ffmpeg), manim-video-voice (a local or cloud TTS voice), manim-video-scene (the animation, with the narration written inside it) and manim-video-render (voice, render, mix, verify). Use it whenever someone wants to animate a maths idea, turn an exam, JEE or olympiad question into a video, or make a 3Blue1Brown-style explainer or a short animated clip with voice-over. Also use it to pick up an existing video folder (one with a video.json), even if they don't say "Manim" or name a voice engine.
---

# Narrated Manim videos

A video is one folder that holds one Manim scene, with the narration written
inside the scene as code. Each `with self.say("…")` block is one spoken line
plus the animation that goes with it. A TTS engine voices the lines into clips,
the render stretches every beat to fit its clip, and ffmpeg lays the clips onto
the picture. You do the creative work. The three scripts in `scripts/` handle
only what must be exact: timing, caching, mixing and checks.

In these skills, `<kit>` means this skill's base directory, for example
`.claude/skills/manim-video` or `~/.claude/skills/manim-video`.

## How voice and picture stay in sync

Read this before any phase. Most broken videos come from running steps out of
order.

```
scene.py ── voiceover.py tts ──► voiceover/manifest.json   (one clip per say() line, with its length)
   │                                    │
   └──────────── manim ◄────────────────┘   each beat lasts max(its animations, clip + 0.8 s)
                   │
                   ▼
   <Class>.mp4 + <Class>.timing.json + <Class>.srt, and narration_script.md beside the scene
                   │
          voiceover.py mix ──► <Class>_voiced.mp4 ──► voiceover.py verify
```

- **Captions must be string literals.** `tts` reads the `say()` captions straight from the source, so a line built with an f-string or a variable gets no clip, and `mix` later stops with "No clip for".
- **Render again after every `tts`.** The render reads the manifest to time each beat. Without clips it guesses 2.5 words/s, and the voice won't fit.
- **`mix` needs a render.** It places each clip at its line's start from `timing.json`, and only a render writes that file.

## The project folder

Use one folder per video. Put it in `videos/<topic_in_snake_case>/` under the
working directory unless the user names another place. In this repo, `videos/`
is git-ignored. Give the folder its own copies of the scripts, so the video
still renders after these skills change:

```bash
mkdir -p videos/odd_squares
cp <kit>/scripts/*.py videos/odd_squares/
```

Then write `video.json` beside them:

```json
{
  "scene": "odd_squares.py",
  "class": "OddSquares",
  "title": "Why the odd numbers add up to squares",
  "tts": {"backend": "kokoro", "voice": "af_heart", "speed": 1.0, "python": ".venv-tts/bin/python"}
}
```

`tts` needs only `backend`. manim-video-voice covers its other fields. API keys
never go in `video.json`: they belong in `.env` in the project folder, or in the
environment.

| In the folder | Made by | What it is |
|---|---|---|
| `<scene>.py` | you | the video |
| `video.json` | you | scene file, class, title, voice |
| `narration.py` | copied | `NarratedScene`, `say()`, `think()`, the palette and helpers |
| `voiceover.py`, `tts_backends.py` | copied | `test` / `tts` / `mix` / `verify`, and the TTS engines |
| `voiceover/` | `tts` | the clips and `manifest.json` |
| `media/videos/<stem>/1080p60/` | `manim -qh` | `<Class>.mp4`, `.srt`, `.timing.json` |
| `narration_script.md` | every render | each line with its timestamp and what's on screen |
| `<Class>_voiced.mp4` and `.srt` | `mix` | what the user gets |

`voiceover.py` and `tts_backends.py` use only the standard library, so any
`python3` from 3.9 up runs them. If an engine lives in its own environment,
`voiceover.py` re-runs itself under `tts.python`. Only `manim` needs the Manim
install.

## Workflow

Go through the phases in order, and load each sub-skill when you reach it. Skip
any phase whose "done when" already holds. An existing folder with a working
`video.json` usually starts at phase 3 or 4.

| # | Phase | Sub-skill | Done when |
|---|---|---|---|
| 1 | Setup | `manim-video-setup` | Manim runs, a `MathTex` compiles, ffmpeg and ffprobe run |
| 2 | Voice | `manim-video-voice` | `voiceover.py test` works, the user has heard the sample or waived it, and you know the pace in words/s |
| 3 | Scene | `manim-video-scene` | the scene is written, every caption is a literal, and the word count fits the target length |
| 4 | Render | `manim-video-render` | frames checked, `<Class>_voiced.mp4` made, `verify` passes, handed over |

Before phase 3, settle four things: the topic, the target length (4 minutes at
most unless asked), the narration language and the audience. If one of them is
unclear and would change the video a lot, ask once. Otherwise choose something
sensible and say what you chose.

## Smoke test

`assets/odd_squares.py` is a finished 40-second video. It uses most of the API:
chapters, a think pause, colour-coding and a boxed answer. Running it end to end
proves a new machine's toolchain in a couple of minutes, and it's worth reading
before you write a first scene:

```bash
mkdir -p videos/odd_squares && cp <kit>/scripts/*.py <kit>/assets/odd_squares.py videos/odd_squares/
cd videos/odd_squares
echo '{"scene": "odd_squares.py", "class": "OddSquares", "tts": {"backend": "say"}}' > video.json   # espeak on Linux
python3 voiceover.py tts && manim -ql odd_squares.py OddSquares
python3 voiceover.py mix media/videos/odd_squares/480p15/OddSquares.mp4 && python3 voiceover.py verify
```

At `-ql`, `verify` reports 854×480 at 15 fps. That's expected for a preview.
Sync and loudness should still pass.

## Ground rules

- **Ask before changing the machine.** Installing Homebrew packages, system libraries or a 5 GB MacTeX is the user's call. Say what you'll install and why, then wait for a yes. Packages in a project-local virtual environment only need a mention.
- **Keep keys in `.env`.** Never print, echo or write an API key anywhere else, including in commands. Check that a key exists, not what it is.
- **You can't hear the audio.** `verify` checks timing and loudness, not pronunciation. Ask the user to listen before publishing, especially to names, numbers and acronyms.
- **Run long renders in the background.** At 1080p60, rendering takes roughly 8–10× the video's length.
- **Don't overwrite another video.** If the chosen folder already holds a different `video.json`, use a new folder.

## Changing an existing video

| The user wants | Load | Then |
|---|---|---|
| a line reworded, an animation fixed, a section added | `manim-video-scene` | `manim-video-render`, from `tts` |
| another voice, engine or language | `manim-video-voice` | `manim-video-render`, from `tts` (every clip is redone) |
| a re-render or re-mix, or a failed `verify` fixed | `manim-video-render` | |
| a Manim, LaTeX, font or ffmpeg error fixed | `manim-video-setup` | the phase that failed |
