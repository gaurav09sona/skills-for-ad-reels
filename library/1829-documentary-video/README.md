# Documentary Video

A skill for turning a topic into a finished short documentary: research, script,
narration, sourced archival stills, captions, credits, and a graded MP4.

Works with OpenCode and Claude Code (any agent that can run shell commands).
Only needs **Python 3** and **ffmpeg** -- no Node, no Chrome, no cloud.

## Install

Global (available in every project):

```bash
git clone <this> ~/.config/opencode/skills/documentary-video
```

or copy the folder there. OpenCode also reads `~/.claude/skills/`. For one
project, put it in `.opencode/skills/documentary-video/`.

Check the machine:

```bash
python3 ~/.config/opencode/skills/documentary-video/scripts/doc.py doctor
```

## Use

In the agent, just ask:

> Make a three-minute documentary about why the Aral Sea dried up.

Or drive the CLI yourself:

```bash
DOC=~/.config/opencode/skills/documentary-video/scripts/doc.py
python3 $DOC new aral --title "The Sea That Left"
python3 $DOC archive aral --query "Aral Sea 1989" --n 4
python3 $DOC tts aral
python3 $DOC build aral --draft
python3 $DOC sheet aral
python3 $DOC build aral --subs
```

Output: `out/<slug>.mp4`, `out/<slug>.srt`, `CREDITS.md`.

## Visual styles

Two presets, picked with `--style` on `new` (default: `vox`) or overridden per
render with `--style` on `build`:

| style | look |
|---|---|
| `vox` | Flat, bright, punchy. Bold sans type, coloured cards with accent bars, yellow label chips that slide in, 22% quick zoom, saturated grade, no grain/vignette, bold subtitles. |
| `archival` | Muted, grainy, slow. Serif type, near-black cards, small evidence captions, 14% creep, warm grade, soft vignette. |

```bash
python3 $DOC new aral --title "The Sea That Left" --style vox
python3 $DOC build aral --draft --subs
python3 $DOC build aral --draft --subs --style archival   # one-off switch
```

Everything else (stills, research, credits, timing) is identical between the two.
The style only changes typography, colour, camera moves and grade.

## The pipeline

```
research.md -> script.md -> shots.json -> (archive images) -> (tts)
   -> work/clips/*.mp4 -> concat -> grade -> out/<slug>.mp4
```

Each shot's length comes from its narration audio, so the edit is written by the
script. Change a line, rebuild, and the timing follows.

## Commands

| command | does |
|---|---|
| `doctor` | checks ffmpeg, encoders, filters, fonts, voice backends |
| `new <dir> --title T [--style vox|archival]` | scaffolds a project |
| `archive <dir> --query Q` | downloads eligible Wikimedia Commons stills + credits |
| `tts <dir>` | narrates each shot (ElevenLabs, or offline espeak/say/termux) |
| `build <dir> [--draft] [--subs] [--music f] [--style S]` | renders the film |
| `srt <dir>` | writes subtitles |
| `sheet <dir>` | 12-frame contact sheet |
| `clean <dir>` | drops cached clips |

## Environment

| var | effect |
|---|---|
| `ELEVENLABS_API_KEY` | best narration |
| `ELEVENLABS_VOICE_ID` | voice choice (default: Rachel) |

Without a key the skill falls back to `espeak-ng`, Android `termux-tts-speak`,
or macOS `say`; with none, timings are estimated and the film renders silent.

## Notes

- `--draft` renders at half resolution with a faster preset. Always iterate in
  draft and only do the full pass at the end.
- Interior clips are cached by shot id; deleting a clip forces a re-render.
- Rendering at 1080p is CPU-bound. A phone takes minutes; a laptop takes seconds.
- The `archival` look is deliberately restrained; `vox` is deliberately loud.
  Neither uses transitions beyond a short fade at the head and tail. Cuts do
  the work.

## Licence hygiene

`archive` only keeps public domain, CC0, CC BY and CC BY-SA. `CREDITS.md` is
generated from the API metadata, not from memory -- do not hand-write it. If you
add a still from anywhere else, add its author, licence and URL yourself.
