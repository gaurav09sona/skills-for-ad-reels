# MotionForge

Config-first cinematic motion graphics in the browser. Describe the video in a
JSON config, generate the assets with GPT image from prompts the skill writes,
and get a single `index.html` that moves like film, not like slides. Export to
MP4 or a looping GIF.

<p align="center">
  <img src="samples/promo-loop/output/promo.gif" width="360" alt="MotionForge promo loop">
</p>

<p align="center"><a href="samples/promo-loop/output/promo.mp4">MP4</a> · <a href="samples/promo-loop/index.html">index.html</a> · <a href="samples/promo-loop/project.config.json">config</a> · <a href="samples/promo-loop/ASSET-PROMPT.md">asset prompts</a></p>

That loop above was made with this skill, start to finish. The whole pipeline
is in [`samples/promo-loop`](samples/promo-loop):

| Step | File | What happens |
|---|---|---|
| 1. Prompts | [`ASSET-PROMPT.md`](samples/promo-loop/ASSET-PROMPT.md) | The skill writes one copy-paste GPT image prompt per asset, with a size and a mandatory transparent background. File name = block title, so nothing gets renamed. |
| 2. Images | [`assets/gen/`](samples/promo-loop/assets/gen) | You paste the prompts into GPT image and drop the PNGs in. The skill checks alpha and size. |
| 3. Config | [`project.config.json`](samples/promo-loop/project.config.json) | Style brief, scene rundown, asset manifest. The single source of truth. |
| 4. Build | [`index.html`](samples/promo-loop/index.html) | One double-clickable file. Deterministic GSAP timeline, camera rig, everything slams in, colour fields carry the act breaks, and it loops seamlessly. |
| 5. Output | [`output/`](samples/promo-loop/output) | Frame-by-frame render to `promo.mp4` and a looping `promo.gif`. |

## What makes it not look like slides

The laws are mechanical and the skill checks them before shipping:

- Scenes change because the world or the camera moves, never because a section
  fades in and out.
- At most two text tiers per scene. One statement per shot.
- Motion every second from a chosen background language, not Ken Burns.
- Deterministic: every visual is a function of timeline time, so scrubbing is
  exact and frame-by-frame export is identical every run.
- Style is born from the brand, never copied from a starter or a reference.

Read [`references/anti-ppt.md`](references/anti-ppt.md) for the full list.

## The snappy loop style

The sample uses the **snappy loop** style: bouncy, dense, fast, and it loops
like a GIF. Everything lands with a `back.out` slam and a 60 ms click, actions
get a tap ripple, act breaks are full-frame colour fields (a band slides, a
circle bursts out of the laptop, a field slides in), headlines are two big lines
per act, and the close tears itself down so the last frame equals the first.

The helpers, rhythm rules and the loop recipe are in
[`references/snappy-loop.md`](references/snappy-loop.md).

## Config-first

Every project is a `project.config.json`:

```jsonc
{
  "meta":   { "ratio": "9:16", "duration": 15.6, "loop": true },
  "brief":  { "palette": {...}, "fonts": {...}, "transitions": [...] },
  "assets": [ { "id": "card-mountain", "file": "assets/gen/card-mountain.png", "prompt": "see ASSET-PROMPT.md#card-mountain" } ],
  "scenes": [ { "id": "a1", "start": 0, "dur": 3.2, "text": { "line": "One config", "tier2": "is the video" }, "assets": ["emblem"] } ]
}
```

The renderer reads `window.CONFIG`; at build time the config is inlined into
`index.html` so the file still opens by double-click. Swap an image, reorder a
scene, change a colour: edit the data, not the timeline. Schema in
[`references/config-schema.md`](references/config-schema.md).

## Install

Copy this folder into your agent's skills directory (for Claude Code:
`~/.claude/skills/motionforge`). It follows the open Agent Skills format. Then
ask for a promo, opener, loop or explainer and the workflow takes over: intake
question → style brief → scene rundown → `ASSET-PROMPT.md` → build → verify →
ship.

## Render to MP4 / GIF

The deliverable needs only a browser. Rendering needs Node, puppeteer and
ffmpeg:

```bash
python3 scripts/serve.py 5178            # in the project folder
node scripts/export-frames.mjs           # writes frames/f00000.png …
ffmpeg -framerate 60 -i frames/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 16 promo.mp4
ffmpeg -i promo.mp4 -vf "fps=24,scale=540:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=192[p];[s1][p]paletteuse=dither=bayer:bayer_scale=4" -loop 0 promo.gif
```

## Layout

```
motionforge/
├── SKILL.md                      the workflow and laws
├── references/
│   ├── config-schema.md          project.config.json contract
│   ├── asset-generation.md       GPT image pipeline (ASSET-PROMPT.md)
│   ├── intake.md                 the one upfront question
│   ├── anti-ppt.md               scene design laws
│   ├── motion-engine.md          architecture, determinism, camera rig
│   ├── techniques.md             effect recipes
│   ├── styles.md                 style directions, concepts, explainer modes
│   └── snappy-loop.md            the bouncy loop style + loop recipe
├── assets/
│   ├── project.config.json       config template
│   └── starter-opener.html       the engine (reads window.CONFIG)
├── scripts/                      serve.py, snap.mjs, export-frames.mjs
└── samples/promo-loop/           the full pipeline, prompts to output
```

## Credit and license

MIT. MotionForge is based on **bang-motion** by Bang Tutorial (MIT); the
anti-PPT laws, the deterministic engine, the camera rig and the technique
recipes originate there. Logo and sample assets by codewithwan.
