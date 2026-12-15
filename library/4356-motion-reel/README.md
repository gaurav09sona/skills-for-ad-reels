# motion-reel

A Claude Code skill that turns a talking-head recording into a vertical 9:16 reel with motion graphics
built in code. You talk to the camera once; Claude cuts the pauses, studies the motion style you want to
follow, designs the graphics shot by shot, and walks you through a storyboard, a quick proxy render and
the final render, with a review player for your notes at every step.

![Storyboard player](docs/storyboard_dark.png)

## What it does

1. **Jump cut ("Level 1").** Transcribes the recording with word timestamps, removes the breath between
   sentences and trims long pauses, without ever clipping a word. Masters the voice to -14 LUFS.
2. **Studies your references.** Give it links to videos whose graphics you like. No links? It looks for
   the brand's own videos on X (the Media tab) and on [whatships.com](https://whatships.com), shows you
   the candidates and asks before going further.
3. **Plans the shots.** Split screen (graphics on top, you below), full-screen graphics, B-roll, or you
   full screen. Default mix: 60-70 % split, 20-30 % full-screen graphics, about 10 % face. Cuts sit on
   word boundaries; animations land on the word that names them.
4. **Builds the graphics in [Remotion](https://www.remotion.dev)** (React): phones, chat UI, composer
   pills, cards, counters, words that land in the accent colour and settle to black. Captions are
   automatic: a white pill on the seam, each word lighting up as it's spoken.
5. **Storyboard -> proxy -> final.** Never renders before you've approved the storyboard.

## The review player

One local page for the whole project. Big start / middle / end frames of the current shot, a filmstrip of
every shot below, and comments on the right. Pin a note on an exact spot of a frame, or leave timestamped
notes on a render. **Copy all comments** gives Claude one paste with every note tied to its shot.

| Mark up a frame | Notes on a render |
|---|---|
| ![Mark up](docs/markup.png) | ![Video notes](docs/video.png) |

Light mode too:

![Light mode](docs/storyboard_light.png)

Try it with the demo project (no install needed):

```bash
python3 scripts/serve.py demo        # then open http://localhost:4390/review.html
```

## Install

```bash
git clone https://github.com/<you>/motion-reel ~/.claude/skills/motion-reel
```

Then in Claude Code: `/motion-reel` (or just ask it to edit a talking-head video into a reel).

Needs: ffmpeg, Node 18+, Python 3.9+ with numpy, `yt-dlp`, and either `mlx_whisper` (Apple Silicon) or
`pip install faster-whisper` for transcription.

## Workflow at a glance

```bash
bash scripts/new_project.sh talk.mp4 talk_reel          # folders + Remotion template
python3 scripts/jump_cut.py talk_reel                    # Level 1 cut -> cut/roughcut.mp4
bash scripts/ref_sheets.sh talk_reel URL1 URL2           # reference contact sheets
# Claude writes remotion/src/shots.json + scenes.tsx
cd talk_reel/remotion && node storyboard.mjs v1          # storyboard -> review player
bash render.sh proxy v1                                  # 540x960 quick render
bash render.sh final v2                                  # 1080x1920
```

`SKILL.md` has the full instructions Claude follows.

## Layout

```
SKILL.md                    instructions for Claude
references/                 motion language, layout + captions, finding references
scripts/                    transcribe, jump_cut, new_project, ref_sheets, serve
template/                   Remotion project (ships with the demo scenes)
player/review.html          the review player
demo/                       a finished demo storyboard + proxy render
```

## Licence

MIT. Remotion is a separate project with its own licence: free for individuals and small teams, a company
licence above that. Check [remotion.dev/license](https://www.remotion.dev/license) for your case.
