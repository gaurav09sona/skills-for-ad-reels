---
name: motionforge
description: Build cinematic motion graphics in the browser (promo videos, openers, intros, bumpers, kinetic typography, explainers/illustrated explanation videos in 16:9 or 9:16) with HTML + CSS + GSAP (+ Three.js when needed), where the result moves like a real video, not a slideshow. Config-first: every project is driven by a JSON project config (style brief + scene rundown + asset manifest), and the workflow generates ready-to-paste GPT image prompts for transparent-background assets. Use this skill whenever the user asks for a "promo video", "opener", "intro animation", "motion graphic", "bumper", "kinetic typography", "cinematic text animation", "explainer", or "explanation video", shows a reference video and wants a web version, complains that a web animation "looks like a PowerPoint/slides" and wants it more cinematic, wants to render a web animation to MP4, or wants an AI-generated video where images/motion/assets can be swapped. Successor to and full English rewrite of the bang-motion skill.
license: MIT
metadata:
  author: codewithwan
  based_on: bang-motion by Bang Tutorial (MIT)
  version: "2.1.0"
  updated: "2026-09-18"
---

# MotionForge — cinematic web motion, driven by config

**v2.0.0.** A config-first rewrite of the bang-motion skill. Same hard-won laws
that keep web motion from looking like slides, plus two upgrades:

1. **Config-first.** Every project is a `project.config.json` (style brief +
   scene rundown + asset manifest). The config is the single source of truth;
   the HTML is generated from it. This is what makes assets, text, order, and
   duration swappable later without rewriting hand-authored timelines.
2. **GPT image asset pipeline.** The workflow produces ready-to-paste GPT image
   prompts for transparent-background cutouts, asks how many assets to generate,
   and binds each generated PNG to a slot in the config.

Read the laws before writing code. They are mechanical and checkable.

## Prerequisites — a browser is enough

The deliverable (`index.html`) needs only a modern browser plus internet for
CDN (GSAP, fonts). Python and Node are **optional** work tools:
`scripts/serve.py` (no-cache dev server, only for local modules),
`scripts/snap.mjs` (visual verification), `scripts/export-frames.mjs` (MP4).
If the user has neither: (1) still ship a single file opened by double-click;
(2) verify visually via `?debug=1` (scrub panel) and manual screenshots at key
seconds; (3) MP4 via screen recording, noting it can drop frames. **Never ship
a deliverable that needs `npm install` to be watched.**

## The config-first model — read this first

Everything in MotionForge rests on one idea: **a project is data, not code.**

- The authoring artifact is `assets/project.config.json` (schema in
  `references/config-schema.md`). It holds the style brief, the scene list, and
  the asset manifest.
- The renderer (`assets/starter-opener.html`) reads a `window.CONFIG` object and
  builds the deterministic GSAP timeline from it.
- **The file:// law still wins.** The shipped `index.html` must open by
  double-click, so at build time the config object is **inlined** into the page
  as `window.CONFIG = {...}` (a local `fetch()` of a `.json` fails under
  `file://`). Keep `project.config.json` as the editable source; inline a copy
  into the deliverable.

Why this matters: because text, assets, order, durations, and presets all live
in the config, a future editor (or a follow-up chat request) can change them
without touching timeline code, and the anti-PPT guards run against the config.

## Workflow

### 0. Identify the type and run intake

Match the request to a type (see the type table below). Then run the intake in
`references/intake.md`: a **single** question covering type, ratio, duration,
audio, and asset plan. **If the config is not complete, ask the gating
questions before writing anything.** Skip parts the user already stated. If a
reference video exists, take its rhythm only (Law #3), never its skin.

### 1. Write the style brief into the config

Fill the `brief` block of `project.config.json` (Law #3). Show it to the user
with the scene rundown. **Without an approved style brief, do not touch code.**

### 2. Write the scene rundown into the config

Fill the `scenes` array: `start | dur | style | text | assets | camera |
bgMotion | transitionOut`. Scene count follows the concept, not
`duration ÷ 6`. Get approval on the rundown before building; reworking the
config is cheap, reworking code is expensive.

### 3. Plan and generate assets (GPT image)

Fill the `assets` manifest, then follow `references/asset-generation.md`:

- Derive the asset list from the scenes (one hero + a few props per scene).
- **Tell the user how many assets you will generate** (for example "10 assets:
  1 hero robot, 3 tools, 2 charts, ...") and confirm the count.
- Write an **`ASSET-PROMPT.md`** file (not a chat dump), one `## <id>` block per
  asset with a copy-paste prompt that includes an explicit **size** and ends with
  the mandatory transparent-background clause. State the save path and rules once
  in the header; you set the config `file` path so the user never renames.
- The user pastes each prompt into GPT image, saves the PNG at the path you chose,
  and confirms. Then check size/alpha, bind by `id`, and build.

### 4. Build from the config

Copy `assets/starter-opener.html`, inline the config as `window.CONFIG`, and let
the renderer build the timeline. Apply palette, fonts, ratio, and duration from
`meta`/`brief`. Build scenes with the helpers (text doors, camera rig, motion
blur, transitions) per `references/techniques.md`. Recipes are tools, not a
shopping list: use only what the concept demands.

### 5. Verify visually, not just "it runs"

You cannot watch a video; you can only see FRAMES. Screenshot 6–20 key seconds
(scene starts, text reveals, transitions) with `scripts/snap.mjs`, assemble a
contact sheet, and judge like a director: text clipped? overlapping? text
appearing before the camera settles? still feels like slides? Fix, screenshot
again. Do **not** render every frame to check. Without Node: `?debug=1`, scrub,
screenshot.

### 6. Ship one double-clickable `index.html`

Output must not need a server or Node: CSS and JS inline (local module `src`
is blocked by CORS under `file://`; inline modules are not), libraries from CDN,
assets relative in the same folder, config inlined as `window.CONFIG`. No
on-screen player (autoplay + loop; `?debug=1` to scrub). **Export MP4 only when
asked**: `scripts/export-frames.mjs` renders every frame (60 fps) to PNG, then
ffmpeg joins them.

### 7. Explainer only — deliver the VO script

An explainer's closing message must include the full VO script and ask the user
to record/generate it and send the audio back for syncing. Save it as
`vo-script.md` in the project folder.

## Type table

| Type | Typical duration | Signature | Reference |
|---|---|---|---|
| Opener / product promo | 25–40 s | one concept from the menu, one special moment, brand close | `references/styles.md` + `references/techniques.md` |
| Bumper / ident / logo sting | 3–8 s | logo build-on, one signature move, done before the viewer notices | `references/techniques.md` |
| Intro / outro | 5–12 s | channel name + the same signature move every episode | workflow above |
| Kinetic typography / lyrics | 15–60 s | text is the subject; split per word/letter; rhythm follows audio | `references/techniques.md` |
| Title / lower third | 2–6 s | small element over footage, clean in/out, transparent background | `references/techniques.md` |
| Explainer / explanation video | 30–90 s | sourced facts, entities shown, viewpoint changes | `references/styles.md` (explainer styles) |

## The laws

### Law #1 — This is a video, not slides

The most common failure: scenes composed like slides (title + subtitle + body +
badges). It reads as "PowerPoint" and gets rejected. Read
`references/anti-ppt.md` before designing any scene. Hard rules:

- **Opener: one short sentence + at most one main object per scene.** No kicker
  ("01 — FEATURE"), no subtitle, no body paragraph, no feature chips, no
  technical metadata. Product UI chips/buttons in a live UI are exempt.
- **New information = a new visual response**, not automatically three tiles.
- **Scenes change because the world/camera moves**, not because a `<section>` is
  faded in and out.
- **At most two text tiers** per scene: one big line + one label.
- **Motion every second** comes from the background motion language (§7c of
  techniques), not only Ken Burns.

### Law #2 — Deterministic or dead

Not one line reads the system clock. Every visual is a pure function of
`tl.time()` (the GSAP timeline time): spectra, running numbers, particles,
camera shake (high-frequency sine, never `Math.random()`), flowing objects
(tween a DISTANCE, not per-frame accumulation). Consequence: scrubbing is
accurate like an After Effects timeline, and frame-by-frame MP4 render is
identical every time.

### Law #3 — Style is born from the theme, not from the starter, not from the reference

A common failure: an opener for product B ships with the EXACT skin of product A
(dark, blue accent, glow, nebula, same font) because the model took its style
from the starter. Even with great animation it fails: an opener is a product's
face, and two products must not share one face.

1. **Style brief first, code later.** Before touching the starter, fill the
   `brief` block of the config (theme + three feeling adjectives; concept +
   structure fingerprint; palette from the BRAND with hex and source; a display
   font with character, not Poppins/Inter/Roboto/Montserrat; text emphasis;
   background motion language; background surface; object render style;
   transitions; one special moment). Show it with the rundown.
2. **The starter is architecture, not style.** Its gray colors, system font,
   and WebGL background are PLACEHOLDERS. If any survives in the result, the
   style was not derived.
3. **Reference = rhythm, not skin.** From a reference video take shot durations,
   transition types, attention hierarchy, energy, motion language. Never take
   palette, fonts, textures, layout, ornament shapes, sentences, or scene
   order. Copying a reference's skin is a violation even when the user supplied
   it — say so in one sentence, then offer a version born from the theme.
4. **Different from the previous project — skin AND skeleton.** Two different
   products must differ in at least three of four: palette, font, background
   language, signature motion; and in concept or structure fingerprint.
5. **Backgrounds are not dark by default.** The background follows the theme:
   bright gradient, soft colors, color blocks, paper, photo, or dark. And the
   background is never static — there is always background motion (§7c).

Full style-direction menu and per-style rigs: `references/styles.md`.

**The snappy loop style** (bouncy, dense, fast, loops like a GIF) is documented
with its helpers, rhythm rules, colour-field act breaks and the loop recipe in
`references/snappy-loop.md`. `samples/promo-loop` is the reference build: read
its `ASSET-PROMPT.md` → `project.config.json` → `index.html` → `output/` to see
the whole pipeline end to end.

### Law #4 — Text lives, background submits

- Sentence case, weight 500–600. All-caps bold only for one emphasis scene.
- Titles and short phrases DEFAULT WITHOUT a period. Punctuation only when it
  changes meaning or rhythm.
- Word emphasis (pill, underline, marker, box, color, strike) is OPTIONAL and
  decided in the style brief. Without it, emphasis still comes from word-by-word
  reveal, size, pause, or an object beside the word.
- Two consecutive scenes never match in size, entry direction, and position.
- In the TEXT POCKET (not the whole frame), the background is DARK (≤ 25%
  luminance) or BRIGHT (≥ 80%), never "busy medium". Outside the pocket the
  background is rich: gradient, light, texture (§7d). Flat single color is
  rejected.

Recipes with code: `references/techniques.md`.

## Structural bans — mechanically checkable PPT tests

Before shipping, check the CODE, not your feelings:

1. **Faded sections.** Three or more `<section>` scenes toggled by
   `autoAlpha`/opacity = a slide deck. Scenes must change because the
   world/camera moves.
2. **Visual through-line.** One subject (continuous action) or one collage/paper
   world the camera travels. Full-bleed photos swapping with no shared world =
   PPT.
3. **Text tiers.** Eyebrow + title + body = three tiers = PPT. Max two.
4. **Ken Burns only.** Scale 1.0→1.05 on a photo as the only motion = PPT.
   Motion every second must come from the background motion language (§7c).
5. **One transition everywhere.** Fade + scale bump + light leak on every cut =
   a template. Vary transitions; at least one with depth.
6. **Miniatures.** Camera zoom < 1.08 so the subject is thumb-sized = PPT even
   if everything moves.

Fail one point → rework before showing the user.

## Before you ship — checklist

- [ ] `project.config.json` is complete (meta, brief, scenes, assets) and the
      brief was approved before code
- [ ] Config is inlined into the deliverable as `window.CONFIG`; `index.html`
      opens by double-click (`file://`), CSS/JS inline, no local module `src`
- [ ] No starter placeholder left (gray, system font, nebula when the direction
      is different) and no reference skin copied
- [ ] Different from the previous project in at least three of: palette, font,
      background language, signature motion
- [ ] Text lives (Law #4): sentence case 500–600, clear emphasis, no automatic
      periods, size/direction/position alternate between scenes
- [ ] Background submits (Law #4): under text luminance ≤ 25% or ≥ 80%; grayscale
      test shows no background as bright as the letters
- [ ] Passes the six structural bans
- [ ] Assets: count confirmed with the user, GPT prompts emitted with the
      mandatory transparent-background clause, each PNG bound to a manifest slot
- [ ] Directional motion blur on all text in/out
- [ ] No `Date.now()` / `Math.random()` in the render path
- [ ] Screenshotted at key seconds (snap.mjs / ?debug=1) and looked at — not a
      full render; MP4 only if asked
- [ ] No on-screen player; autoplay; loop; `?debug=1` to scrub
- [ ] Explainer: closing message includes the full VO script; `vo-script.md`
      saved

## Package contents

| File | When to read |
|---|---|
| `references/config-schema.md` | THE config contract: project.config.json shape, every field, how it inlines into the deliverable |
| `references/asset-generation.md` | GPT image pipeline: how many assets, ready-to-paste prompts, mandatory transparent background, binding to slots |
| `references/intake.md` | The single upfront question when the config is incomplete |
| `references/anti-ppt.md` | Before designing any scene: real violations and their fixes |
| `references/motion-engine.md` | Architecture, determinism, camera rig, stage — the "why" behind the engine |
| `references/techniques.md` | Building scenes and effects: text doors, motion blur, camera, transitions, backgrounds, UI |
| `references/styles.md` | Style-direction menu, explainer styles, opener concept menu, per-style rigs |
| `references/snappy-loop.md` | The bouncy, dense, fast style: lockIn + click + tap helpers, rhythm rules, colour-field act breaks, the seamless-loop recipe |
| `samples/promo-loop/` | Reference build of the snappy loop: `ASSET-PROMPT.md` (GPT prompts) → `assets/gen/` (the PNGs) → `project.config.json` → `index.html` → `output/promo.mp4` + `promo.gif` |
| `assets/project.config.json` | The config template to copy and fill |
| `assets/starter-opener.html` | The engine: stage 1920×1080, camera rig, state-driven Three.js, text doors, reads `window.CONFIG` |
| `scripts/serve.py` | No-cache dev server (optional, needs Python) |
| `scripts/snap.mjs` | Visual verification: screenshot key seconds (optional, needs Node + puppeteer) |
| `scripts/export-frames.mjs` | Export every frame → MP4, only when asked (optional, needs Node + puppeteer + ffmpeg) |

## Credit

MotionForge is a config-first English rewrite of the **bang-motion** skill by
Bang Tutorial (MIT). The anti-PPT laws, the deterministic engine, the camera
rig, and the technique recipes originate there. This version adds the config
layer, the intake gate, and the GPT image asset pipeline.
