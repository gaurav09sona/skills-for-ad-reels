# Motion Explainer: a Claude Code skill

Turn your website or product into a premium motion-design explainer video. Give Claude Code your URL; it reads your
site, writes a short script from your own words, picks a look, and builds a finished MP4: kinetic type that slams and
bounces, whips with motion blur, colour floods, beat cuts, your real pages in a browser window or a phone, a clicked
call to action and a logo lockup. Vertical 9:16 for Reels, TikTok and Shorts, landscape 16:9 for YouTube and your
site, or both. 15, 30 or 45 seconds. Text only, or with a voiceover and captions.

No AI video generation, no subscriptions and nothing uploaded: the video is written as code (HTML and a timeline of
animations) and rendered on your own computer by HyperFrames, an open-source renderer from HeyGen. Every word, colour
and timing is a line of text, so a change is an edit and a re-render.

## Quick start (no terminal)

1. **Get Claude.** Download the Claude desktop app from [claude.com/download](https://claude.com/download) and sign in.
   Claude Code runs in its **Code** tab (Pro, Max, Team or Enterprise plan).
2. **Get Node.js 22 or newer:** the LTS installer from [nodejs.org/en/download](https://nodejs.org/en/download).
3. **Get FFmpeg.** Mac: the FFmpeg and FFprobe installers from [ffmpeg.martin-riedl.de](https://ffmpeg.martin-riedl.de).
   Windows: the release essentials build from [gyan.dev/ffmpeg/builds](https://www.gyan.dev/ffmpeg/builds/), plus
   [Git for Windows](https://git-scm.com/install/windows). Then ask Claude: "I downloaded FFmpeg to my Downloads folder.
   Set it up so Claude Code can use ffmpeg and ffprobe."
4. **Install this skill.** In the Code tab, pick a folder for your videos and paste: "Install the Motion Explainer skill
   from https://github.com/jaredcroxton/motion-explainer, then check my setup."
5. **Make a video:** "Make a motion video for https://your-site.com"

The sections below are for people who prefer a terminal or want to build on the skill.

## Manual setup (if you prefer a terminal)

- **Claude Code** (on a plan that includes it).
- **Node.js 22 or newer**: `node --version`. macOS: `brew install node`. Windows: `winget install OpenJS.NodeJS.LTS`.
  Linux: from nodejs.org (distribution packages are often older).
- **ffmpeg**: `ffmpeg -version`. macOS: `brew install ffmpeg`. Windows: `winget install Gyan.FFmpeg`. Linux:
  `sudo apt install ffmpeg`.
- Internet on the first run (npx fetches the HyperFrames CLI and its Chrome, once).
- Windows: Git for Windows (for Git Bash) or WSL, to run the QA scripts.
- Optional, for a voiceover: Python 3.10+ (see "Narration" below).

### Install by hand

Copy the `motion-explainer` folder into your Claude Code skills folder:

- macOS and Linux: `~/.claude/skills/motion-explainer/`
- Windows: `%USERPROFILE%\.claude\skills\motion-explainer\`
- or, for one project only: `<your project>/.claude/skills/motion-explainer/`

Start (or restart) Claude Code. Then, once, ask Claude to check your setup, or run it yourself:

```bash
node ~/.claude/skills/motion-explainer/scripts/check-setup.mjs
```

Optional but useful: the official HyperFrames skills, which teach Claude the framework's rules for hand edits:
`npx skills add heygen-com/hyperframes` (pick Core Skills).

## First run

In Claude Code, in a folder where you keep your videos, type:

```text
Make a motion video for https://your-site.com
```

Claude asks five quick questions in one message (format, length, text or voice, look, logo) with defaults, so
"just build it" works. Then it captures your site, shows you a beat sheet, builds, checks and renders, and hands you
the MP4 with a contact sheet and a list of every claim it put on screen and where it came from.

Other things you can say: "explainer video for my app", "9:16 reel for my product, 15 seconds, Neon Night",
"turn my site into a video in my brand colours", "make it faster", "try a different look", "swap the hook",
"now the 16:9 version".

## How it works

```
your site ──> capture (HyperFrames + a small screenshot tool) ──> brand.json: colours, fonts, logo, your words
                                                               └─> captures/: desktop and phone screenshots
scenes.json (the film as data: scene types, words, beats, look)
      │
      └─> build.mjs ──> index.html (one HyperFrames composition made of tested motion "painters")
                            │
                            ├─> npx hyperframes lint / check / snapshot   (catches mistakes, contrast, layout)
                            ├─> npx hyperframes render                    (headless Chrome, frame by frame, to MP4)
                            └─> tools/qa_scan.sh, safe_zones.sh, loudness.sh   (ffmpeg checks and mastering)
```

Each project folder is self-contained: the generator, the painters, the fonts and the tools are copied into it, so a
film re-renders the same way months later, and you can change anything in it without touching the skill.

## Customise and build on it

- **Words, timing, order:** edit `scenes.json` and run `node build.mjs`. Scene types and every field:
  `references/scene-types.md`.
- **A look:** six are built in (Poster Bold, Neon Night, Cream Editorial, Mono Swiss, Signal Dark, and Brand, which
  uses your own colours and display font). Add your own in the `LOOKS` table in `build.mjs`: `references/looks.md`.
- **Transitions:** whip, push, cut, flash, iris, truchet, dive, morph: `references/transitions.md`.
- **New scene types and new motion:** the painters in `snippets/` share one small contract (a pure function of
  time). `references/painters.md` shows how to add a scene type or a painter.
- **Music:** drop an MP3 you are allowed to use into `assets/music/` and the build puts every scene on its beat.
- **Narration:** a local voice (Kokoro) and local word timing (whisper.cpp) with word-by-word captions.
  `references/audio.md` has the setup.

## What is in the folder

```
motion-explainer/
  SKILL.md                 the workflow Claude follows
  README.md                this file
  LICENSE                  MIT (the code), with notes on the fonts and tools
  references/              looks, story and tempo, scene types, transitions, kinetic type, safe zones, audio,
                           research, painters, troubleshooting
  scripts/                 check-setup.mjs, new-project.mjs
  template/                what every project starts as:
    build.mjs              the generator (scenes.json to index.html)
    scenes.example.json    an example brief
    snippets/              the motion painters (39 files)
    fonts/                 Archivo, Inter, JetBrains Mono, Instrument Serif, Plus Jakarta Sans (+ licences)
    tools/                 capture, brand, fetch-font, narrate, make-sfx, qa_scan.sh, safe_zones.sh, loudness.sh, sheets
```

## Licences

- **The skill** (SKILL.md, references, scripts, the generator, the painters and tools): MIT, see `LICENSE`.
- **Fonts** in `template/fonts/`: Archivo, Inter, JetBrains Mono, Instrument Serif and Plus Jakarta Sans, all under
  the SIL Open Font License 1.1 (from Google Fonts; the licence files are in `template/fonts/licenses/`). You can use
  them in your videos, commercial ones included. Fonts fetched with `fetch-font.mjs` come from Google Fonts with
  their own licence file.
- **Sound effects** are synthesised on your computer by `tools/make-sfx.mjs` (sine waves and noise): nothing is
  downloaded and the sounds are yours (CC0).
- **HyperFrames** (the renderer, fetched by npx) is Apache-2.0, by HeyGen. **GSAP** is loaded from the jsDelivr CDN
  by each page under GreenSock's standard no-charge licence. **puppeteer-core** (installed by npm in each project) is
  Apache-2.0. None of them is bundled in this folder.
- **Your content** stays yours. Only use music, logos and words you have the rights to.

## Credits

Built by PerformOS. The motion techniques were developed and tested on real client films, then generalised for
anyone to use and extend.
