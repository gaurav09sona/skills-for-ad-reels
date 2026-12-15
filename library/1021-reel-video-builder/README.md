# Reel Video Builder

Make vertical 9:16 videos (Instagram Reels, YouTube Shorts, TikTok, ads and explainers) for free, from one text file. No video editor, no stock footage, no paid tools, no browser, no AI video generation. You describe the video in a small JSON file, run one command, and get an MP4 with animated scenes, word-by-word captions and, if you want, voiceover and music.

It is also built to be driven by AI. An assistant only has to write `reel.json` from your real facts; the project checks the result and renders it. It works with Claude (as a skill), with coding agents that can run shell commands, and with any chat AI through a paste-in prompt. See "Use it with any AI or agent" below.

<p align="center">
  <img src="docs/example-1-hook.png" width="250" alt="Example frame: hook scene with logo, headline and a word-by-word caption">
  &nbsp;
  <img src="docs/example-2-input-output.png" width="250" alt="Example frame: input and output comparison cards with a result pill and caption">
  &nbsp;
  <img src="docs/example-3-hindi-steps.png" width="250" alt="Example frame: three step cards with Hindi captions">
</p>

Frames from the bundled examples (English hook, comparison scene, Hindi steps). A complete 20 second sample without audio is in `docs/example-silent.mp4`.

## What it is

- A small Node.js project in `template/`. Every frame is drawn with a canvas library and piped straight into ffmpeg. Nothing is uploaded and no frames are stored on disk.
- A library of seven scene types (title, bubble, cards, compare, steps, bigtext, cta) that cover hooks, quotes, step lists, before and after, big numbers and calls to action.
- Quality checks that run before rendering: caption fit with real font metrics, a pixel-level safe-zone check for platform interface overlays, and a check that scene content does not run into the caption area.
- Bundled Poppins fonts for Latin and Devanagari text, including the rupee sign, so English and Hindi captions work without setup.

## Why it is free

| Part | What it is | Cost |
| --- | --- | --- |
| Node.js 18 or newer | Runs the project | Free |
| @napi-rs/canvas | Draws the frames (MIT licence) | Free |
| ffmpeg-static | Bundled ffmpeg for encoding and audio (downloaded by `npm install`) | Free |
| Poppins font | Included, SIL Open Font Licence | Free |
| Voiceover | Record your own voice, or the optional free `edge-tts` helper | Free |
| Music | Any music you have the right to use (optional) | Your choice |

There is no account, API key or watermark. FFmpeg is licensed under LGPL or GPL depending on the build; this applies to the ffmpeg program, not to the videos you make. Check the licences if you redistribute the tool itself.

## Quick start

1. Install Node.js 18 or newer from nodejs.org (free).
2. Open a terminal in the `template` folder of this project and run:

```
npm install
npm run doctor
npm run lint
npm run stills
npm run render
```

3. Open `out/reel.mp4`. `stills/reel/contact.png` shows every scene on one sheet.

The default `reel.json` is a complete 20 second demo, so the first render works immediately and is silent. To make your own video, edit `reel.json` (or ask an AI to write it) and run `npm run build`, which lints and then renders.

`npm install` downloads the ffmpeg binary once, so it needs internet access. If that download is blocked, install ffmpeg 4.4 or newer yourself and make sure `ffmpeg` runs in the terminal; the project uses it automatically. You can also point to a specific binary with the `FFMPEG` environment variable.

## Make your own video

1. Write the script as short lines (one idea each). Each line has a caption (`cap`) and the spoken text (`say`). Wrap a word in `*asterisks*` to colour it.
2. Choose one scene for each line or group of lines.
3. Put your colours, brand name, handle and logo in `reel.json` and replace `assets/logo.png`.
4. `npm run lint`, then `npm run stills`, and look at the contact sheet.
5. Voice (optional, see below), then `npm run sync`.
6. `npm run render`.

A minimal `reel.json`:

```json
{
  "meta": { "brand": "Crumb Lane", "handle": "@crumblane" },
  "theme": { "bg": "#3B2A20", "accent": "#F2B84B" },
  "lines": [
    { "say": "Fresh sourdough at six every morning.", "cap": "Fresh sourdough at *six* every morning" },
    { "say": "Come early. We sell out.", "cap": "Come early. *We sell out.*" }
  ],
  "scenes": [
    { "type": "title", "lines": [0, 0], "text": "Fresh sourdough, *6 am*", "icon": "logo" },
    { "type": "cta", "lines": [1, 1], "button": "Visit us today" }
  ]
}
```

The full schema is in `references/spec.md`. `template/examples/all-scenes.json` shows every scene type and every option.

## Scene types

| Type | Use it for |
| --- | --- |
| `title` | Hook or headline with optional logo and sub line |
| `bubble` | A quote or question in the viewer's voice, optional star row |
| `cards` | One to four cards revealed one by one (label, title, note, badge, tone) |
| `compare` | Two cards side by side with an optional result pill |
| `steps` | Two to five numbered steps with the current step highlighted |
| `bigtext` | One big word or number with a small label and chips |
| `cta` | Brand, headline, action button, handle and an optional QR or image |

## Voiceover and music (all free)

- Record your own voice on a phone, one file per line, saved as `audio/01.wav` ... `audio/NN.wav` (mp3, m4a and ogg also work). Then `npm run sync`.
- Or use the optional helper: `pip install edge-tts`, then `npm run tts -- --voice hi-IN-SwaraNeural` (or `en-IN-NeerjaNeural`, or any voice from `npm run tts -- --list`). It is an unofficial client of an online service, so check its current terms before commercial use. The helper has been tested against a stand-in only.
- Optional music: add `audio/music.mp3` before syncing. It is looped, lowered and ducked under the voice.
- `npm run sync` trims silence from each take, times captions and scenes to the real audio, mixes everything and normalises loudness to about -14 LUFS.
- No voice at all: `npm run estimate` times the lines from word counts and `npm run render` makes a silent captions video.

Details and tips: `references/script-and-audio.md`.

## Use it with any AI or agent

| You use | What to do |
| --- | --- |
| Claude (claude.ai, Claude Code, Cowork) | Upload this folder as a skill (`SKILL.md`), then ask for a reel for your brand |
| A coding agent that can run commands (Codex, Cursor, Copilot agent mode, Gemini CLI, Aider, Cline, Windsurf, and similar) | Point the agent at `AGENTS.md` and the `template/` folder |
| A chat AI with no file access (ChatGPT, Gemini, Copilot, Mistral, any other) | Paste `PORTABLE_PROMPT.md`, answer its questions, save the JSON it gives you as `template/reel.json`, run the commands |
| No AI | Edit `template/reel.json` by hand using `references/spec.md` |

The contract between the AI and the engine is only the JSON file, so any model that can write valid JSON can drive it. The rules every AI is told to follow: never invent facts or claims, ask when something is missing, use free tools only, and flag ad policy risks before writing the script. `evals/evals.json` has four test prompts to check an AI follows them.

## Quality checks

`npm run lint` fails the build when:

- the JSON is invalid, a scene type or required field is missing, line ranges overlap, or timings are stale;
- a caption needs more than two rows at the smallest size;
- anything is drawn outside the safe zone (about 68 px at the sides, 256 px at the top and 341 px at the bottom of a 1080 x 1920 frame, based on commonly cited Reels, Shorts and TikTok guidance; check the platform's current guide);
- scene content runs into the caption area.

It also warns about fast pacing, lines without a visual, missing logo and scripts that need an extra font. For `"kind": "ad"` it prints a policy checklist. It cannot judge whether your claims are true; that stays your responsibility.

## Project layout

```
reel-video-builder/
  README.md  SKILL.md  AGENTS.md  PORTABLE_PROMPT.md  LICENSE  CHANGELOG.md
  docs/         example images and a sample silent video
  references/   spec.md, script-and-audio.md, visual-system.md
  evals/        test prompts for AI behaviour
  template/     the project you run
    reel.json   the video (edit this)
    examples/   hindi.json, all-scenes.json
    assets/     logo.png (placeholder, replace it)
    audio/      your voice files 01..NN and optional music
    fonts/      Poppins (Latin, Devanagari) and its licence
    src/        engine: scenes, captions, fonts, config, ffmpeg helper
    render.mjs  sync.mjs  lint.mjs  doctor.mjs  tools/tts-edge.mjs
```

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Cannot find package` or missing `package.json` | You are not in the `template` folder, or you have not run `npm install` there |
| `npm run doctor` reports ffmpeg missing | Run `npm install` again with internet access, or install ffmpeg 4.4+ and add it to your PATH |
| Boxes or blanks instead of letters | The script is not covered by the bundled fonts. Add a font with `theme.fontFiles` (see `references/spec.md`) |
| "timings.json was made for N lines" | You changed the number of lines. Run `npm run sync` or `npm run estimate` again |
| Caption too long | Shorten the `cap` text to about 6 to 9 words |
| Audio and captions drift | Make sure files are named `01`..`NN` in order and run `npm run sync` after replacing any take |
| Colours look different from the palette | The output is tagged BT.709. Check the colours in the target app, not a legacy player |
| Rendering is slow | Use `"width": 720, "height": 1280` in `video` for drafts, or add `--preset veryfast` |

## Limits and what was tested

Tested in a Linux environment with Node 22 and the bundled ffmpeg 7: environment check, linting (including failure cases), stills, full renders with and without audio, sync with generated test tones and music, loudness measurement, and Devanagari and rupee rendering. A 20 second 1080 x 1920 render took about 30 seconds.

Not tested: Windows and macOS (the libraries publish builds for them, but no run was made here), real voice recordings, the live `edge-tts` service, uploading to any platform, and use inside every AI product named above. Speech is never generated by this tool itself. Right-to-left text is not supported, and Chinese, Japanese and Thai captions cannot be wrapped (keep them very short). Platform interface zones and ad policies change over time; verify them before publishing.

## Licence

MIT for the project code (`LICENSE`). Poppins is under the SIL Open Font Licence 1.1 (`template/fonts/Poppins-OFL.txt`). Dependencies keep their own licences.
