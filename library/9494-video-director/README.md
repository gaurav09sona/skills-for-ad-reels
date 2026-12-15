# video-director

A Claude Code skill that directs and renders code-made videos: explainers, reels, product and demo
films, thumbnails. Claude writes the script, gets the voice, plans a beat sheet, shows you a storyboard,
then builds the film scene by scene and renders it frame by frame with sound.

Three render styles:

1. **three.js engine** (`template/`, the default): voiced explainers, kinetic type, flow transitions
   between scenes, live interfaces on screens, real screen footage with eased zooms.
2. **Blender render kit** (`blender/`): objects and processes that should look like a real 3D render
   (soft and contact shadows, light bounce, refraction, true motion blur).
3. **toon25d** (`toon25d/`): flat, ink-outlined cartoon characters acting in a lit 3D room, rendered
   with Remotion.

`SKILL.md` is what Claude reads. It holds the process, the director's rules (no hard cuts, a camera
that eases in and out, one accent colour, nothing appears without a move, never zoom until the subject
turns into texture) and the checks Claude runs on its own frames before showing you anything.

## Install

Clone it into your Claude Code skills folder:

```bash
git clone https://github.com/ZahranTnc/video-director-skill ~/.claude/skills/video-director
```

On Windows that is `%USERPROFILE%\.claude\skills\video-director`. Restart Claude Code, then ask for a
video ("bikin video ...", "make a 30 s explainer about ...", "make a thumbnail for ...").

## Requirements

| For | You need |
| --- | --- |
| Every film | Node 18+, Python 3.10+, ffmpeg on PATH, Chrome or Edge |
| Draft voice and word timings | `pip install edge-tts faster-whisper numpy` |
| Real voice (optional) | the ElevenLabs connector in Claude, or an mp3 you drop at `assets/vo.mp3` |
| Sound | a folder of real sound effects (for example the free Sonniss GDC game-audio bundle) and `tools/sfxlib.py --lib "<folder>"` |
| Blender style (optional) | Blender 5.x. The kit is found at `~/.claude/skills/video-director/blender`, or wherever `VIDEO_DIRECTOR_BLENDER` points |
| toon25d style (optional) | `npm install` in `toon25d/engine` (Remotion has its own licence, see below) |

Start a project and render the example once to check the machine:

```bash
node ~/.claude/skills/video-director/scripts/new-project.mjs my-film
cd my-film
python tools/vo.py script.txt && python tools/words.py
node tools/render.mjs --sheet          # contact sheet in out/
node tools/render.mjs --out out/final_v1.mp4
```

## Companion skills (optional)

`SKILL.md` mentions skills that make the 3D and motion work better. They are separate projects:
threejs-* (github.com/cloudai-x/threejs-skills), blender-modeling / -materials / -animation / -export
(github.com/roble3/cc-blender-skill), motion-design (github.com/lottiefiles/motion-design-skill), and the
GSAP and HyperFrames skills. The skill works without them.

## It learns

When you correct a film, Claude is told to fix the work and then write the lesson into `SKILL.md` and
one line into `CHANGELOG.md`. The rules in this repo come from that loop. If two people use it, merge
both `CHANGELOG.md` files before replacing one copy with another.

## Licence

MIT, see `LICENSE`. Third-party parts are listed in `THIRD_PARTY_NOTICES.md`.
