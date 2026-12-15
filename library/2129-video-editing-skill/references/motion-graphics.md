# Motion graphics

You design and animate graphics yourself. Pick the engine per moment and mix freely.

| Engine | When | Output |
|---|---|---|
| **Templates** (`vedit mg templates`) | Common beats: titles, lower thirds, lists, counters, CTAs, callouts | alpha video |
| **3D templates** (Three.js) | title_3d (Bangla too), logo_3d, product_spin, device_mockup, particles, camera_flythrough, chart_3d, globe (`references/vfx.md`) | alpha video, live in the Studio |
| **Blender** (optional add-on) | Hero shots needing real light: bevelled metal titles, extruded logos, product turntables (`references/blender.md`) | alpha video, slow |
| **Custom HTML** (GSAP/CSS/SVG/Canvas/Three.js/Lottie) | Anything bespoke: explainer diagrams, data viz, branded intros, kinetic type synced to words | alpha video |
| **Remotion** (`mg/remotion`) | React-based scenes, reusable compositions, heavy data-driven scenes | ProRes 4444 alpha |
| **Effects library** (`vedit effects`) | Talking-head moments: 40 effects (behind-the-speaker type, UI props, footage tricks), 9 data cards, 7 footage effects | alpha video / edit changes |
| **HyperFrames registry** (`vedit hf`, optional add-on) | 210 ready blocks (transitions, lower thirds, charts, maps, 3D) and 238 components; 180 blocks run in vedit's own renderer (and live in the Studio), the rest through the pinned CLI | alpha WebM / MP4 |
| **HyperFrames project** (`npx hyperframes`) | Full-screen HTML video scenes with embedded video | MP4 |
| **PIL fallback** | No Node/Chrome available | simple text card |
| **Higgsfield** (optional) | Photoreal/cinematic shots, 3D product, VFX, characters | MP4 clip (b-roll/overlay) |

`engine: auto` uses the renderer for templates and `.html`, Remotion for `.tsx/.jsx`.
Remotion's licence is free for individuals and companies with 3 or fewer employees; larger companies
need a company licence. Prefer HTML when unsure (Apache/MIT stack, no licence questions).

## Using a template
```json
{"id": "steps", "start": 4.2, "duration": 5,
 "mg": {"template": "list_reveal", "data": {"heading": "3 rules", "items": ["Hook fast", "Cut pauses", "Caption it"],
        "times": [0.5, 1.6, 2.7], "brand": {"accent": "#39FF6A"}}}}
```
Data keys per template are in `mg/templates/index.json`. All templates accept `brand`
{accent, accent2, ink, paper, font, fontBangla} and `duration`. Sync to speech: take word times from the
caption chunks and subtract the overlay `start` for `times`.

## The effects library

`vedit effects list [--group fx|card|footage] [--layer over|behind|full]` lists them; `vedit effects show <name>`
gives the data keys; `vedit effects preview <name> --at 1.2 --out still.png` draws one frame;
`vedit effects add <p> <name> --at T [--dur D] [--data '{...}'] [--layer over|behind|full]` places one (`--layer` overrides its own: the kinetic hook in front of the speaker or behind them).

| Group | What | Examples |
|---|---|---|
| `fx`, layer `over` | On top of the picture: UI props, type, stickers | prompt_bar, comment_cta, file_drop, live_cursor, predict_keys, voice_note, reel_feed, video_card, nle_timeline (filled from this edit), page_scroll, press_front, banknote, odometer_recursion, code_body |
| `fx`, layer `behind` | Behind the speaker: `add` puts the effect on layer -1 and sets `subject.above: 0` on every clip under it, so the speaker is cut out above it | word_stamp, kinetic_hook, giant_captions, magazine_cover, clone_row, head_stack, orbit_ring (back half behind, front half on top), post_wall, plane_grid |
| `fx`, layer `full` | The whole frame, often a freeze of the shot | blade_slice, paper_tear (put `--at` on a cut), layer_explode, grid_collapse, blow_away, letter_dive |
| `card` | Full-screen data cards (reel-kit's card geometry, fitted on 16:9) | scissors, lines_by_group, counter_loupe, doubling, task_grid, blueprint_stamp, dollar_split, pie, source_screenshot |
| footage | Changes to edit.json, no template | grade_slider, mood_curtain, eyedropper (split, wipe, new look; `--until`), film_look, impact_frame, rack_focus (depth model), dolly_zoom (held cut-out) |

What an effect needs from the footage, `add` makes into `<p>/assets/fx/` (the `needs` in index.json): `frame` (the
picture), `cutout` (the person matte), `mask` (where the picture is light: type splits light/dark against it instead
of wearing an outline), `plate` (the speaker painted out), `face` (the face box: head stacks and orbits find the head),
`timeline` (this edit's tracks) and `inside` (code_body: the render cuts it to the live person matte frame by frame;
the Studio previews it with the still cut-out). The stills come from `still` seconds into the effect; freeze effects
take them where they start, and effects built on a moment start `anchor` seconds early so the moment lands on `--at`.

Pick by the line, not by novelty: one signature effect per idea, a different one for the next idea, nothing on
every sentence. Cards hold numbers that are true to scale (a pie that grows 1.48x grows 1.48x in area). Interface
effects are generic; never dress one up as a real app. In the Studio, footage stills don't show until the overlay
is rendered (`vedit mg render`): the preview draws the rest of the effect.

Write new ones on `mg/lib/fxkit.js` (`window.F`): `F.url` (absolute files through `/__abs/`), `F.load` + `F.ready`
(the renderer waits for images and fonts), `F.type` / `F.count` / `F.stamp` (timeline-driven text), `F.spring` /
`F.fall` (closed-form physics, any frame on its own), `F.dual` (the light/dark split), `F.card` (the 1080x1920 card
space) and `F.readable` (a brand colour nudged to 3:1 contrast on the card's ground). Declaring `top`, `location`,
`document` or `window` at a script's top level breaks the whole page; the lint catches it.

## Kinetic reels

`vedit reel new <p> <name>` copies the kinetic-reel template (opus-video-skills, MIT) into `<p>/custom/reel/<name>/`
and places it as a full-frame overlay. Every frame is a pure function of `t`:
- three.js layers: particle terrain, liquid marble, a chrome knot;
- a type canvas: condensed headlines, HUD micro-type, slams, counters;
- a WebGL post pass: RGB split, slice glitch, grain;
- shape-continuity transitions: iris, zoom into a shape, push, grid.

`reel/cues.js` is the one timeline the picture and the score read.

Write STORYBOARD.md first: what leads and how long each part gets (the lead at 35-40%), facts only from the source.
Then write the scenes in `reel/reel.js` (STYLE-GUIDE.md, SOUND.md) and `vedit reel score <p> <name>` for its beat-locked
score. It is 1920x1080 and letterboxes on other canvases.

## HyperFrames registry (optional)

`vedit hf catalog --query "lower third" [--type block|component] [--tag t]` searches a local index of HeyGen's
HyperFrames registry (Apache-2.0); it needs neither the network nor the CLI. Items that imitate a real brand's
interface (chat apps, social posts, OS chrome) are flagged `brand` and left out unless `--brand` is given; use one only
with that brand's permission.

`vedit hf add <p> <block> --at T [--dur D] [--vars '{"title": "..."}'] [--as overlay|full] [--engine auto|html|cli]`
fetches the block into a small HyperFrames project in `<p>/custom/hf/` and places it as an overlay. There are two
engines:

- **html** (vedit's own renderer). `auto` picks it for the 180 blocks on `presets/hf_compat.json`.
  - The block's file is inlined into one page (`vedit.html`) with `mg/lib/hf-runtime.js`, vedit's implementation of
    the composition format: mounts, variables (`getVariables`, `data-var-*`, `var(--id)`), slots, clip windows,
    media, each composition's own clock, `hf-seek`, `buildReady`.
  - A block made for another size is scaled to fit and centred.
  - Fonts come from HyperFrames' own font cache (the same files the CLI uses) when it has them.
  - The overlay renders with the edit like any MG composition and plays live in the Studio. The 38 blocks that load
    their own shipped scripts (the shader blocks) play from the render there.
- **cli**: the pinned CLI checks and renders a transparent WebM (or an MP4 for `--as full`), cached by its inputs.
  The 30 blocks that need it say why: a Lottie player, d3, three's old global build, other web modules.

`vedit hf compat [<registry folder>] [--query name]` rebuilds the list or says where one block stands.
`vedit hf verify <p> <block> [--items a,b] [--times 1,2]` renders blocks both ways at the same moments and compares
them by SSIM.

A component is a snippet: `add` installs it, you wire it into the project's `index.html` following its header comment,
then `vedit hf render <p> <project dir> --at T`.

The CLI is pinned (`hyperframes@0.9.30`, 117 MB from npm with its dependencies, installed without package scripts into
`.cache/tools/hyperframes`). When it is missing, vedit answers `needs_download`: ask the owner, then
`vedit hf install --yes`. Every call runs with telemetry, update checks and skill installs off and uses the system
Chrome; vedit never runs `events`, `feedback`, `publish` or the cloud commands. With the html engine the CLI only
fetches the block (`add`); nothing of HyperFrames runs in the render.

## Writing a custom composition (the real superpower)
Create `edit/mg/<name>.html`:
```html
<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/__mg/base.css">
<style>/* size with vmin/vw so it works at any ratio */</style></head>
<body><div id="stage" data-composition-id="main" data-duration="4"> ... </div>
<script src="/__vendor/gsap.min.js"></script><script src="/__mg/vedit.js"></script>
<script>
  const d = V.data({ title: "Default" });          // window.__VEDIT_DATA__ merged over defaults
  V.brand(d.brand || {});
  const tl = V.timeline("main");                     // paused, registered for frame-accurate seeking
  tl.from(".x", { y: 60, opacity: 0, duration: 0.6, ease: "expo.out" }, 0.1);
</script></body></html>
```
Contract: timelines are **seeked**, never played, so everything must be a pure function of time.
- GSAP: build everything on registered timelines; use `tl.eventCallback("onUpdate", ...)` for state
  that flips (see subscribe_cta). No `setTimeout`, no `Math.random()` (use `V.rand(seed)`).
- Canvas/WebGL/Three.js: define `window.__seek = (t) => { draw(t) }` and draw synchronously.
- CSS animations/WAAPI are driven automatically.
- Assets: put files next to the HTML (relative URLs) or use `/__abs/<absolute path>`.
- Libraries served locally: `/__vendor/gsap.min.js`, `/__vendor/gsap/<Plugin>.min.js` (SplitText,
  MotionPathPlugin, DrawSVGPlugin, MorphSVGPlugin, CustomEase - all free), `/__vendor/three.module.js`,
  `/__vendor/lottie.min.js`. Fonts: Poppins, Anton, Bebas Neue, Archivo Black, Luckiest Guy, Bangers,
  DM Serif Display, Instrument Serif, Permanent Marker, Caveat Brush, Rubik Mono One, Hind Siliguri,
  Tiro Bangla, Galada, Atma (declared in base.css).
- Bangla text: never split into characters (breaks conjuncts); `V.split` splits Bangla by word.
- Transparent background is automatic; only draw what should be on top of the video.

Preview while authoring: open the HTML in Chrome (it auto-plays and shows a checkerboard), then render:
```
vedit mg still --comp edit/mg/growth.html --t 1.2 --out edit/qa/growth.png --width 1080 --height 1920
vedit mg file --comp edit/mg/growth.html --out edit/mg/growth --duration 4 --formats webm,prores
vedit mg sheet --comp edit/mg/growth.webm --out edit/qa/growth_sheet.png
```
Look at the still/sheet before using it. Iterate on spacing, hierarchy, timing.

## Design principles
- Hierarchy: one focal element; supporting text at ≤ 50% size; max 2 typefaces.
- Motion: anticipate → act → settle. `expo.out`/`back.out` for entrances, `power2.in` for exits,
  60-90 ms staggers for words, 0.3-0.6 s entrances, exits shorter than entrances.
- Colour: brand accent for emphasis only; white/near-black for body; add soft shadows for legibility
  over busy footage.
- Leave the face clear. Use `callout`/`highlight_box` to point, not to cover.
- Consistency: same entrance language across a video (pick 1-2 easing families).

## Animated pieces

An illustrated animation (`vedit anim`, `references/animation.md`) is a composition like any other: a one-file
canvas page with `window.__seek`. `vedit anim add` places it as an overlay (`mg.file: anim/<piece>/index.html`,
opaque MP4 or alpha for doodles), so the cache, the Studio and the hand-offs treat it like the rest.

## Renderer passes (for checks)

`mg/renderer/render.mjs` also renders, without a video:
- `--stills` (frames at chosen times) and `--board` (a page's storyboard);
- `--audio` (a page's score: mix, music and sfx stems);
- `--probe-text` (every string drawn or shown, in screen pixels: QA's text check);
- `--hash-frames` (determinism) and `--info`;
- `--lint`: counts what the page's own code calls while it is seeked (the wall clock, unseeded Math.random,
  timers, requestAnimationFrame, fetch; vendor libraries excluded). It also lists network requests, endless
  repeats, tweened layout properties, GSAP tweens no registered timeline holds (those play on the wall
  clock and are never seeked), script exceptions (a page that throws renders blank) and missing files;
- `--assert x.motion.json`: motion assertions on the seeked timeline.

**Lint before you render a composition you wrote:** `vedit mg lint --comp comp.html`, or `vedit mg lint <p>`
for every custom composition in the edit. It reads the source too, with line numbers. The rules:
- frames are a function of timeline time (no clock, timers or unseeded random);
- every tween sits on the timeline you register;
- move with x / y / scale / rotation, never left / top / width / height / letter-spacing;
- no `repeat: -1`;
- nothing from the network (fonts from `/__fonts`, libraries from `/__vendor`).

Next to a composition, `<name>.motion.json` asserts intent instead of eyeballing it:
`{"assertions": [{"kind": "appearsBy", "selector": "#headline", "bySec": 0.5}, {"kind": "before", "a": "#headline",
"b": "#cta"}, {"kind": "staysInFrame", "selector": ".card"}, {"kind": "keepsMoving", "withinSelector": ".scene",
"maxStillSec": 2}]}`. The lint reports failures as motion_appears_late, motion_out_of_order, motion_off_frame
and motion_frozen.

The rules follow HyperFrames' composition contract (Apache-2.0). Every shipped template passes them; three
were changed to transforms for it.

Every run also reports `gpu`: whether WebGL runs on the GPU. Here it is the Intel Arc via ANGLE/D3D11; it
warns when Chrome falls back to software.

## Alpha formats and CapCut
Renders produce `.webm` (VP9 alpha, used by the MP4 render) plus `.mov` (ProRes 4444) and/or
`_key.mp4` (green screen) for CapCut, depending on `capcut.alpha_overlays` (set once with
`vedit capcut probe-alpha` → `vedit capcut set-alpha prores|webm|chroma`). With `chroma`, the CapCut
builder imports the green version with CapCut's chroma key applied.

## Remotion
`mg/remotion/` contains a ready project (`npm install` happens on first use). Write a component in
`mg/remotion/src/`, register it in `Root.tsx`, then reference it: `"mg": {"engine": "remotion",
"file": "<base>/mg/remotion/src/index.ts", "data": {"composition": "KineticTitle", ...props}}`.
