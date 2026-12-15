# product-demo-video

A Claude Code skill that turns a running web app into a short, on-brand demo film: 1080p60 MP4,
with music and sound effects, ready for X or LinkedIn.

It records real footage of your app with Playwright, composites it frame by frame into a branded
edit, scores it, and encodes it. You describe what to show; Claude writes the takes, the edit and
the score, then reviews preview frames before rendering.

## Two modes

- **normal** (default): lean on tokens. Claude scans the running app for brand values and controls,
  writes a short `storyboard.json`, and a generator produces the first cut. It's on-brand, with a
  personality archetype setting the music and motion.
- **maxx** (say "maxx"): art-directed. Claude first asks which way to go:
  - **Apple-style minimal** (`premium`): restraint, a quiet void, invisible cuts, almost no effects.
    Each library comes in only where the engine lacks something.
  - **Fully expressive** (`expressive`): go nuts, on a plan. Loud brand colour on an energy curve that
    peaks on your differentiator, bold transitions, full sound, and every library in the toolkit.

  Then it writes a one-page art direction with a **toolkit plan** (which library each beat uses and
  why), hand-tunes camera, rhythm, framing and sound, and checks every cut against the beat.

## The maxx toolkit

Fetched once into `~/.cache/product-demo-video` and used through the plan, with budgets set by the
finish: sparing when minimal, all five when expressive (`references/toolkit.md`):

| Library | Used for |
|---|---|
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | 124 shot recipes from launch films (timing, easing, choreography), rebuilt in the film's own engine |
| [librosa](https://github.com/librosa/librosa) | the beat check: every cut and cue against the score, and what is actually heard there; tempo of reference audio |
| [LYGIA](https://github.com/patriciogonzalezvivo/lygia) | shader grounds and light passes (noise, colour, SDF). Prosperity/Patron licence: free for noncommercial use, so Claude asks first |
| [vhs-productions](https://github.com/dmitrykurash/vhs-productions) | analogue looks (tape, tube, lens) on a card or between beats: one when you ask (minimal), up to two (expressive) |
| [Lots of Sounds](https://github.com/lotsofsounds/free-sound-effects-api) | recorded CC0 UI sounds (click, whoosh, ding…) in place of the synth's |

Needs Node, Python 3 and git; `node toolkit/toolkit.mjs setup all` takes about 1.5 minutes.

## What the films look like

- Restraint by default (the premium finish, after how Apple's product films look expensive): one idea
  per shot, a quiet void behind the product, colour only on the UI and one accent word, cuts you barely
  notice, sound effects only where they matter. `finish: 'lively'` brings back brand gradients and wipes.
  In maxx, `finish: 'expressive'` goes the other way: a dark brand hook with glowing echoes, the brand's
  gradients at full strength, a knockout highlighter, bold wipes and full sound
- A hook line with one highlighted word, then 3–5 short scenes of the real product, then an end card
- The app in a rounded window on a quiet void (lively: your brand gradient), tilted or full-bleed if you like
- Camera push-ins that follow the cursor to the action, then pan to where the result appears
- A drawn cursor with click ripples
- Gliding cuts between scenes, every one on the beat (lively: brand-colour circle, slide, diagonal or drop wipes)
- Quiet captions under the window: plain type with the key word in the accent (lively: a frosted chip)
- A synthesized music bed (key, tempo, progression and rhythm vary per product) plus UI sounds synced to the picture (synthesized, or recorded CC0 samples in maxx)
- Smooth motion: takes are recorded in 2× slow motion, then played back at normal speed

## Install

Copy the folder into your Claude Code skills directory:

```bash
git clone https://github.com/anirdeepm/product-demo-video ~/.claude/skills/product-demo-video
```

Then ask Claude Code for a demo, for example: "make a 25-second launch video of this app for X".

## Changes

See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

## Requirements

- Node 18+
- Google Chrome (or Chromium)
- `playwright-core`, found automatically; if it's missing, run `npm i -D playwright-core`
- An encoder: `ffmpeg` if installed, otherwise the bundled AVFoundation encoder on macOS
  (compiled on first use with `swiftc`, part of Xcode Command Line Tools)

## What's inside

| Path | Contents |
|---|---|
| `SKILL.md` | The workflow Claude follows and the rules that matter most |
| `references/storytelling.md` | Pacing, captions, camera, cursor, transitions, brand fidelity |
| `references/capture.md` | Recording takes in slow motion; seeding data; gotchas |
| `references/compositor.md` | The timeline, compositor, score and encoding |
| `references/review-checklist.md` | What to check before and after rendering |
| `references/direction.md` | Personality → archetype → music and motion |
| `references/maxx.md` | Maxx mode: references, art direction, hand-tuning, director's review |
| `scripts/` | Copied into each project: scan, init, capture, timeline, brand, direction, compositor, score, stills, render |

## Using the scripts by hand

```bash
cp ~/.claude/skills/product-demo-video/scripts/* my-demo/ && cd my-demo
node scan.mjs http://localhost:5173/ --src ..   # brand values + clickable controls
# write storyboard.json (schema in SKILL.md)
node init.mjs                                    # → brand.js, capture.mjs, timeline.js
APP_URL=http://localhost:5173/ node capture.mjs frames && node gen-clips.mjs
node stills.mjs stills --quick                   # contact sheet + checks with exact fixes
node render.mjs demo.mp4
```

## License

MIT — see [LICENSE](LICENSE).
