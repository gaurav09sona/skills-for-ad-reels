---
name: motion-explainer
description: Make or edit narrated motion-graphics explainer videos with the motion kit (plain HTML + GSAP, ElevenLabs voice, music and sound effects, Playwright/ffmpeg render). Use when asked to create a new explainer, turn a topic or script into a video, revise a scene from feedback, or render/check a piece in projects/<name>/.
---

# Motion explainers

The work happens in this repo (`motion/`). `kit/` is shared, and each video is `projects/<name>/`. This file is enough to start and finish a piece. **README.md** is the human reference; open it for the full moves table, timeline keys and URL params. `projects/heat-pumps/` is the worked example of everything below (isometric art, labels, heat arrows, Vega chart, cards, sound).

## Mental model

```
story    story.md: audience, takeaway, tone, arc, full content per scene   stage 1 (prose, no visuals)
board    storyboard.md: "# scene" + VO (all its narration) + NOTES        stage 2 (source of truth)
film     index.html → Motion.film(["title", "how", "why", "end"], {badge})  2–3 min (synced)
scene    scenes/<s>.txt (generated) + scenes/<s>.js (visuals)               30–60s, ONE voice clip
word     word("forty-two") in build()                                       exact sync, no markup
```

- One paused GSAP master timeline is the clock. Each scene's `build(tl, ctx)` fills its own sub-timeline (which starts at 0), and the kit places it on the master timeline.
- The voice decides the timing. A scene lasts `lead + narration + hold`, or as long as its animations, whichever is longer. Change the words and every visual tied to a `word()` moves with them.
- **There are no tags or cues.** A scene is one block of narration, and every move is placed at a number of seconds, almost always from `word()`. The user rejected finer structure twice; don't bring it back.
- Master-timeline labels are just the scene names (`how`). Use `how+=12.5` for `?t=`, `--from`/`--to` and `still`.
- A film opens on a **title card** and closes on an **end card** (`kit/cards.js`), and a **series badge** sits top right on every frame in between.

## Starting a new project

1. **Pick a name** in kebab-case (`heat-pumps`). It becomes the folder and the default `<title>`. `kit/mo new` refuses if `projects/<name>` exists, so check `ls projects/` first and ask before reusing a name.
2. **`kit/mo new <name>`** copies `kit/template/` to `projects/<name>/`:

   ```
   projects/<name>/
     index.html      stage, fonts, script tags, Motion.film(["title", "main", "end"], { fps: 60, badge })
     voice.conf      voice id/model/speed/stability/similarity for every scene
     sounds.conf     music bed + sound effects for kit/mo sound (prompts, lengths)
     auditions.conf  voice/speed variants for kit/mo audition
     story.md        stage 1 skeleton
     storyboard.md   stage 2: per scene, VO + NOTES (pre-filled to match the template scenes)
     scenes/
       title.js      Motion.titleCard(...)   the opening freeze frame
       main.js       worked example of the common moves, timed with word(); read it once
       end.js        Motion.endCard(...)     the closing card
       main.txt      GENERATED from storyboard.md by kit/mo sync; never edit
     (out/ appears on the first sync/check)
   ```

3. **`storyboard.md` is the source of truth for narration and scene order.** `kit/mo sync` (which `open`, `voice`, `check` and `audition` run first) writes each scene's `VO:` to `scenes/<s>.txt` and the `# scene` order into `Motion.film([...])`. Never edit `scenes/*.txt` or that array by hand. Format:

   ```
   # how                      ← scene; must match scenes/how.js
   speed: 0.95                ← optional voice override, right under the header
   VO: All of the scene's narration, exactly as spoken. Numbers spelled as said,
   like forty-two. It can run over several lines.

   NOTES: How it looks and moves, as prose. What appears on which word ("the counter
   lands on 'forty-two'"), where things sit, and how the picture turns into the next.
   Blank lines make paragraphs.
   - Lines starting with "- " become a list (good for step-by-step sections).
   ```

   Only `VO` is read by the script. Any other `FIELD:` (VISUAL, ON-SCREEN, …) shows as a note. A scene with no `VO` is silent (the title and end cards). `<!-- comments -->` and anything above the first `# scene` are ignored; put the film-wide visual language (renderer, colour meanings, flow direction) in that header comment. Sync warns about a scene with no `.js` yet (the player shows a placeholder card for it; `render` still fails on it) and about any `word()` target that isn't in the narration.

   For each scene `<s>`, `scenes/<s>.js` calls `Motion.scene("<s>", …)` with the same name as the file, and its CSS is prefixed `.s-<s>`. Minimal scene file:

   ```js
   Motion.scene("how", {
     css: `.s-how .head { position: absolute; left: var(--pad); top: 110px; }`,
     html: `<h2 class="h1 head">How it works</h2>`,   // omit html to keep animating the previous layer
     build(tl, { q, word, sfx, music }) {
       tl.set(q(".s-how .head"), { autoAlpha: 0 }, 0);
       tl.add(M.title(q(".s-how .head")), word("works") - 0.2);
     },
   });
   ```

   Inside `build`, `tl` starts at 0 with labels `start`, `voice` (narration starts, `lead` later, default 0.4s) and `end` (narration ends). `ctx` has:
   - `word(w)`: the time the first `w` is spoken. `word(w, after)` is the first `w` after the word `after`, and `word(w, 2)` the second `w`. Matching ignores case and punctuation. Check which occurrence you get: "twenty" in "minus twenty … twenty two bar" needs `word("twenty", "squeeze")`.
   - `sfx(name, t, { vol, dur })`: plays a sound from `sounds.conf` at scene time `t`.
   - `music(level, t, ramp)`: shapes the music bed (see Sound).
   - `q` (whole stage), `el` (this layer), `voice`, `lead`, `style`, `params`, `M`.

   Scene options: `html`, `css`, `over`, `lead`, `hold` (default 0.6s), `fade`, `duration` (silent scenes), `card: true` (hides the badge), `setup` (async, awaited before build), `build`.

4. **Voice settings.** `voice.conf` defaults to George (`JBFqnCBsd6RMkjVDRZzb`). The API key can't list voices, so voice IDs come from the user. `ELEVENLABS_API_KEY` lives in `~/.zshrc`; voicing needs `text_to_speech`, music needs `music_generation`, effects need `sound_generation`.

Then continue with the workflow below.

## Workflow for a new piece

Stages, and **the user signs off on each before the next begins**. Prose is free. Voice, music and effects cost ElevenLabs credits. Animation costs the most time.

1. **Scaffold** as above. Read `projects/<name>/scenes/main.js` once as the worked example, then replace it.
2. **Story** (`story.md`). The full content of the video; the user reads it for substance, so headlines aren't enough. Audience, one-sentence takeaway, length, series (episode tag, series name, credit line), tone, running example, arc (hook, problem, turn, payoff), and 2–5 scenes. For each scene: its job, the content as full sentences in order (facts, numbers with units, steps and the reasoning that links them), what the viewer knows by the end, and what to leave out. End with "Facts to keep straight". No visuals, no narration lines. Show it (`kit/mo open <name> tab=story`) and iterate until approved.
3. **Storyboard** (`storyboard.md`). Keep `# title` and `# end`, and replace `# main` with one `# scene` per story scene. Write the `VO` for the ear (see **Taste: narration**) and the `NOTES` concretely enough to build without guessing. Budget the length now: at about 2.8 spoken words per second, 2–3 minutes is roughly 330–480 words in total. Sync prints the total; flag it whenever an edit pushes past the target. Present a 3–5 line summary in chat and point to `kit/mo open <name> tab=storyboard`; don't paste the file.
4. **Rough it out with visuals before voicing.** Write the scene `.js` files, timed by `word()`, and run `kit/mo check <name>`. Check never voices: unvoiced scenes use estimated timing from the word count, and their clips show dashed on the timeline. The Storyboard tab now shows real frames, which is the best surface for the user to review and give feedback on ("cycle: the labels overlap"). Iterate on text and visuals here, while it's free.
5. **Finalise the text, then trim to length, then voice.** Every later word change re-voices that scene. Pick the voice by ear first: `kit/mo audition <name>` voices one scene in each variant in `auditions.conf` (voices, speeds, settings) into `out/auditions/`; build a small HTML page with one `<audio>` per take so the user can compare. Put the chosen settings in `voice.conf`, ask before spending, then `kit/mo voice <name>`. Speed is a `voice.conf` setting (0.7–1.2); "10% faster" is `speed: 1.1`.
6. **Sound** (ask first; it costs credits): `kit/mo sound <name>` generates the music bed and effects from `sounds.conf`. Place effects with `sfx()` and shape the bed with `music()`. See **Sound**.
7. **Check, don't guess.** Run `kit/mo check <name>`, then **Read `out/check.png`**. It holds the same frames as the Storyboard tab: each scene's narration cut at sentence ends into stretches of at least 5 s (up to 6 per scene), each taken just before the next stretch starts. Look for:
   - overlaps and labels crossing their objects or each other
   - anything cut off by the frame edge, or outside the 120px safe margin
   - leftovers from the previous step still showing
   - empty frames, and two things competing for focus

   For a specific moment, `kit/mo still <name> how+=12.5` and Read the PNG, or script Playwright to seek to `word()` times and screenshot several moments at once. Check every visual change with stills before rendering.
8. **Render.** `kit/mo render <name> --fps 30` for drafts and finals alike (the user is happy with 30 fps; 60 fps takes twice as long), `--stems` for separate audio tracks, `--cc` for a captioned copy (render it to `--out out/video-cc.mp4`). A full film takes about 8 minutes at 30 fps, so run it in the background and **stop a running render as soon as anything changes**, restarting once the batch of edits is done. `--remux` rebuilds only the audio onto the existing video in seconds (use it for sound-only fixes). Confirm with `ffprobe` that the video and audio durations match.
9. Tell the user to run `kit/mo open <name>`. Tabs: **Story**, **Storyboard** (per scene: narration and notes on the left, a grid of live frames on the right; the playing stretch lights up, and clicking a frame jumps Motion there) and **Motion** (keys `1`/`2`/`3`, or `?tab=storyboard`). The timeline has scene, voice, music and sfx lanes, plus CC (`c`) and mute (`m`).

## Working from feedback

- Find the scene the feedback is about and touch only its storyboard block and `.js`. If the feedback changes the story itself, update `story.md` first.
- **Changed words:** edit the `VO:`, re-point any `word()` whose word is gone (sync warns), then `kit/mo voice <name>`. Only scenes whose text changed are re-voiced. Never pass `--force` unless the user wants a new take. Say what it cost and how the length moved.
- **Changed visuals:** edit the `.js`, update the scene's `NOTES` to match, take stills, then check.
- When a scene's length changes, later scenes shift automatically. Don't hand-adjust their timings.
- The user often sends several requests while you work. Batch them, keep a running list, and answer each one in the summary.
- When the user shares a screenshot, find the moment in the film (scene and word) before changing anything.

## Sound

`sounds.conf`, one sound per line:

```
music: 200 | Calm, curious instrumental underscore … no drums, no vocals.   ← the bed, ONE continuous prompt
pop: 0.6 | Soft gentle pop, small rounded object landing on a table          ← a sound effect (0.5–30 s)
riser: music 4 | …                                                            ← a short clip from the music model
```

- `kit/mo sound <name> [--only a,b] [--force a]` generates what's new or changed into `out/sound/` (cached by prompt and length) and writes `out/sound.js`. Rough cost: music about 900 credits per minute, effects 40 per second.
- **The bed is one continuous track** from a single prompt, at least as long as the film. Never stitch composition-plan sections (the joins are audible), never add musical stingers (they clash in key), and never cut the music to silence. The user found all three "very discontinuous… irritating".
- `music(level, t, ramp)` makes the bed react to the narration with gentle level changes: `0.5` dips, `1` is normal, `1.3` swells. Keep `ramp` at 1.5–2.5 s. Good spots: a soft dip on a rhetorical "Right?", a lift on the reveal, a swell into the ending. The bed also ducks under the voice automatically (player and render).
- Effects: few and quiet (`vol` 0.3–0.6). Fans, pops on landings, ticks on equation terms and pressure labels worked. Electric zaps and static sounded bad; leave electricity silent.
- `kit/mo render --stems` also writes `video-voice.wav`, `video-music.wav` and `video-sfx.wav` for remixing elsewhere.

## Cards and badge

- **Title card** (`scenes/title.js`): `Motion.titleCard("title", { head, sticker, ep, series, credit })`. The hook claim as a big headline: `<mark>` gets the acid highlighter and `<em>` the vermilion accent. A sticker ("WTF!?", "How?!") pops in at 0.55 s. Footer: episode tag and series left, credits right. A ~2.8 s freeze frame, no narration.
- **End card** (`scenes/end.js`): `Motion.endCard("end", { topic: "heat pumps", sticker: "Science!", ep, series, credit })`. Every episode signs off with the same line, "And that's how **<topic>** work." (`verb: "works"` for a singular topic), with the topic in the accent colour. Then a sticker and the same footer, ~4.5 s while the music fades out. Don't replace the line unless the user asks.
- Both use the **Volta** look from artifactbin (`../minusx/artifactbin/design-systems/specs/volta.json`): paper `#f3eee4`, Bricolage Grotesque display, JetBrains Mono for small text, acid `#d6f43a` highlighter, vermilion `#ff4d1a` accent, hard 2px edges and hard offset shadows. Pass `css` to adjust a card (e.g. `.s-title { --card-top: 96px; }`). Fonts load from Google Fonts (the template's `<link>`); that's fine, but renders need internet.
- **Badge:** `Motion.film(names, { badge: { ep: "EP 1", series: "How does that work?", topic: "Heat pumps" } })` puts the series tag top right on every scene except cards (`card: true`). Top right, because subtitles own the bottom.
- Big dramatic beats can borrow the same language: a full-frame vermilion "?" with a hard black shadow on the hook's open question worked well.

## Hard rules (break these and render ≠ preview)

The renderer seeks to every frame (`motion.seek(i/fps)`), so only state that lives on the timeline exists.

- Every animation goes on `tl`. No CSS `transition`/`@keyframes`, `requestAnimationFrame`, `setTimeout` or `gsap.to` outside `tl`.
- **Positions are numbers.** Use `word()` arithmetic or plain seconds. A string that isn't a label (an old tag name like `"intro+=0.3"`) is silently placed at the end of the timeline.
- Never place anything before a scene's 0 (a negative position). GSAP shifts the whole scene and leaves tweens half-played across the film. The player warns when it happens.
- Use `tl.set(..., time)`, never `gsap.set`, for state at a time. Initial hidden state is `tl.set(q(".x"), {autoAlpha: 0}, 0)`. With `fromTo` later in the film, pass `immediateRender: false`.
- `build` only adds to the timeline. Don't mutate the DOM there, because later scenes may reuse the same elements.
- Numbers go through `M.counter` (seek-safe `onUpdate`). Use no unseeded randomness at animation time; generate random layouts once, while building.
- Continuous motion (spinning, flowing dashes, jiggling molecules) is a finite tween with `ease: "none"` over a span whose `onUpdate` computes the state as a pure function of the tween's time.
- Query with `ctx.q` (the whole stage) or `ctx.el` (this scene's layer). Prefix CSS with `.s-<scene>`.
- Stage is 1920×1080 in px. Use the tokens in `kit/motion.css` (`--paper --ink --hot --cold`, `.hero/.h1/.h2/.body/.small/.label`, `--pad`).
- Storyboard frames are DOM clones of the stage, so `<canvas>` content shows blank in them. That's expected.
- Everything must work over `file://`: scripts via `<script src>`, no fetch/XHR, no build step.

## Taste: story and narration

**Story**
- Open on tension: a claim that sounds too good to be true ("What if I told you that you could put one joule in and get three out?"), a question, or a surprising number.
- The takeaway is one sentence a viewer could repeat. If it needs an "and", it's two videos.
- One concrete running example, returned to at the end. The payoff calls back to the hook, and the end card restates it.

**Narration: 3Blue1Brown style**
- A curious narrator talking to "you". Raise each question before answering it ("Which should bother you a little."), build each step on the last, allow a dry aside or a beat ("Right?"), and end on a line with some delight.
- Vary sentence length. The copy rules (plain words, no em dashes, no "not X but Y", no hype or filler) only exist to stop slop; they don't mean short choppy sentences, which make any voice sound robotic.
- One unit for one quantity, everywhere: "joules" for both electricity and heat, so nobody wonders whether they're comparable. Spell numbers and symbols as spoken ("twenty two bar", "C-O-P").
- Explain a mechanism as repeated steps with the same shape. For a loop: where we are, which side is warmer, which way the heat flows, what changes. "First… Next… Then… Finally…" helps.
- Don't fuzz a definition to sound simpler. "Boils at" and "condenses at" are the same temperature at a given pressure; say "boiling point" and explain both directions.
- Let the visual carry part of the meaning. VO that narrates the screen is wasted.

**Storyboard bar**
- Every scene's NOTES say what's on screen, where it sits, what lands on which word and how the picture becomes the next. If you can't picture it, rewrite it.
- Continuity pass: each picture transforms into the next, and the visual language stays the same across scenes.
- Every word named in NOTES as a hit is actually in that scene's VO.

## Taste: visuals

- **One focal point at a time.** If two things move at once, make one clearly secondary. Hide the hero object when the idea isn't about it (the heat pump stepped aside for the temperature section).
- **Pull out the concept, not the machine.** Abstract ideas get their own picture: three boxes of jiggling molecules for temperature (still at 0 K, slower at −10 °C, faster at 20 °C), a stacked bar for an energy balance (1 J yellow + 2 J orange = 3 J).
- **Colour carries one meaning each, all film long**, and the labels use it too: blue = cold / low pressure, orange = hot / high pressure / heat, yellow = electricity. Electricity and heat are small cubes of those colours.
- **Flow is arrows.** Show heat (or anything that moves) as thick orange curved arrows that draw on, pop their head, then keep white dashes flowing along them. Dots read as air or particles, not as heat.
- **Labels are prominent and never overlap.** White pills with a dark 2px border, bold uppercase 34px text, joined to the part by a leader line and dot, sitting off to the side so they don't cover it. Counter-scale them against camera zoom so they stay the same size on screen. Tone them with the colour meanings (blue/orange pills). Continuation pills (e.g. "Liquid → vapour" under "Refrigerant −20 °C") drop their leader.
- **Cards and equations** sit on torn paper: the kit's `.paper` class gives a white sheet with a thin grey torn edge. Only the edge; no shadow, tint, gradient or grain (those looked unnatural).
- **Be bold at the dramatic beats** (a full-frame "?", a sticker that slams in), and calm everywhere else.
- **Show, don't caption.** On-screen text is a label, a number or a ≤7-word headline, never the narration repeated. Subtitles exist for the words.
- **Land on the word, slightly early** (0.1–0.3 s). **Rest** after something lands: at least 1 s plus reading time. Something new every 2–4 s is plenty.
- **Transform, don't cut.** Build one picture up across several sentences; move or morph things into their next role.
- **Frame every step.** Move the camera so the parts, labels and arrows of each step all fit with margin; check the frame edges in stills.
- **Easing:** `power3.out` for entrances, ease-in for exits (about 60% as long), ease-in-out from A to B, `back.out` only for small things. Small elements 0.25–0.45 s, blocks 0.6–0.9 s, lines/paths/charts 1.2–2 s. Stagger 40–80 ms in reading order.
- **Charts:** label each line at its right end (offset names that would collide), round tick values, big axis text (30px), and keep the whole chart inside the frame.
- **Vertical/square** (`?format=vertical`): keep key content out of the bottom 20%.

## Kit toolbox

- **Moves:** `M.title`, `fadeUp`, `fadeOut`, `pop`, `counter`, `draw`, `callout`, `bars`, `follow`, `morph`, `wipe`, `swap`, `pulse` and `spin`, each placed with `tl.add(M.x(...), pos)`. GSAP SplitText, DrawSVG, MorphSVG and MotionPath are loaded. If you write the same tweens in two projects, promote them to `kit/moves.js`.
- **Cards:** `Motion.titleCard`, `Motion.endCard` (`kit/cards.js`). **Badge:** `Motion.film(..., { badge })`. **Paper:** the `.paper` class.
- **Patterns to copy from `projects/heat-pumps/lib/world.js`:** one shared world layer that every scene animates (`W.html()` on the first content scene, no `html` after); a camera (`W.cam`); constant-size labels with leader lines (`label(...)` + `W.fixLabels`, re-run every frame via `W.track(tl)` at the end of each build); curved heat arrows (`ARROWS` + `W.arrow(tl, name, from, until)`); exploded views (`W.explode`); focus/dim (`W.focus`); equation cards that crossfade and reveal terms (`W.card`, `W.reveal`).
- **Scene options:** `html` (new layer, crossfaded in), `over: true` (overlay; nothing fades), no `html` (keep animating the previous layer), `lead`, `hold`, `fade`, `duration` for silent scenes, `card: true`.
- **Async setup:** `async setup({ el, stage, params })` runs once the layer is in the DOM and is awaited before any build. Load models, data, map tiles and charts there.
- **Commands:** `new`, `open`, `sync`, `check` (never voices), `still`, `audition`, `voice`, `sound`, `render` (`--fps 30`, `--stems`, `--remux`, `--cc`, `--from/--to`, `--scene`, `--format`, `--scale`). `kit/mo` with no arguments prints them.
- **Subtitles:** built from the voice's word timings. In the player, `c` toggles them, and `--cc` burns them into a render. They highlight the word being spoken, karaoke style. They sit at the bottom, so keep the bottom ~150px clear of anything important.
- **Outputs:** all generated files go in `projects/<name>/out/`.
- **Python:** the shared venv `../stories/.venv/bin/python`, which `kit/mo` already uses. Install with `uv`, never pip.

## Picking a renderer

HTML/SVG plus GSAP is the default. Choose the renderer the subject needs, per project or per scene, and name it in the storyboard's header comment.

| Subject | Renderer | Notes |
|---|---|---|
| Machines, devices, systems, exploded views | Isometric SVG with the anatomy kit (`kit/vendor/anatomy/`, MIT) | Node build script `art/build.mjs` writes `art/art.js` (a window global) plus `art/<name>.css` with the theme tokens. Worked example: `projects/heat-pumps/`. Every part is a `<g>` that GSAP moves along `HP.vec([dx, dy, dz])`. |
| True 3D: orbits, rotation, lighting | three.js | UMD build by `<script src>` (`three@0.159.0/build/three.min.js`); ES modules don't load over `file://`. |
| Charts and plots | Vega-Lite / Vega, or D3 for custom marks | SVG renderer so frames show it. Inline the data. Vega writes its own `stroke-dasharray`, so draw solid lines with a manual `strokeDashoffset` tween and fade dashed ones in. Vega's autosize already makes room for end-of-line labels; don't add padding on top. |
| Maps | MapLibre GL (no token), or Mapbox GL | Tiles come from the network. See "per-frame async" below. |
| Equations | HTML cards (serif, italic symbols), or KaTeX | Reveal one term at a time on the word that names it. |
| Simple diagrams | Plain inline SVG | DrawSVG and MorphSVG are loaded. |

Rules for any engine (the hard rules still apply):

- **The timeline drives the engine.** Turn off its own loop and transitions. Tween a plain state object on `tl` and draw that state synchronously in `onUpdate`; each frame depends only on the state.
- **Async loading goes in `setup`.** Per-frame async work is not awaited, so anything lazy (map tiles, streamed textures) must be cached by the end of `setup`.
- **WebGL:** `preserveDrawingBuffer: true`, canvas sized to the stage at pixel ratio 1 in render mode.
- **Data is inline** (`file://` blocks fetch). **Pin versions** of every CDN script.

## Before you say it's done

- [ ] `kit/mo check` ran clean, and you looked at `out/check.png` (and stills of anything you changed), not just the exit code
- [ ] there are no page errors or `[motion]` warnings, and `kit/mo sync` prints no warnings
- [ ] `storyboard.md` NOTES still describe what the `.js` does, and `story.md` matches the narration
- [ ] the length is within the user's target (say it in minutes and seconds)
- [ ] if a video was asked for, it exists and ffprobe shows video and audio with matching durations
- [ ] tell the user exactly what changed, what it cost in credits, and what you didn't verify (you can't hear the mix)
