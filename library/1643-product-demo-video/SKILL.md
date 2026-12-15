---
name: product-demo-video
description: Make a polished, on-brand product demo video (MP4, 1080p60, with music and sound) of a web app from real Playwright footage. Two modes - normal (lean and cheap, archetype-driven, still on-brand) and maxx (art-directed and fully customised, either Apple-style minimal or fully expressive, using a planned toolkit: video-shotcraft shot recipes, librosa beat checks, LYGIA shaders, vhs-productions looks and Lots of Sounds effects). Use whenever the user wants a demo video, launch video, promo, walkthrough, sizzle reel or feature showcase of a web app or site they built, or something to post on X, LinkedIn or Product Hunt, even if they just say "record a demo" or "make a video of this".
---

# Product demo video

Turn a running web app into a 20–30 s film people watch to the end. Every frame is a pure function
of film time, so renders repeat exactly and re-recording a take re-syncs camera, captions and sound.

```
scan.mjs ─► brand + controls      storyboard.json ─► init.mjs ─► brand.js · capture.mjs · timeline.js
capture.mjs ─► frames/  ─► gen-clips.mjs ─► clips.js ─► demo.html + audio.html ─► stills.mjs ─► render.mjs ─► MP4
```

## Mode (ask first, every run)
Before anything else — before scanning, reading the product or copying scripts — ask the user once
which mode to run, unless their request already names one ("maxx", "max", "normal", "quick"):

> "Normal (quick, cheaper, still on-brand) or maxx (reference-led, art-directed, more tokens)?"

Use a multiple-choice question when the harness has one. Then:
- **maxx**: also ask the finish (`references/maxx.md` M0), in the same prompt when you can:
  > "Apple-style minimal (restraint, a quiet void, invisible cuts) or fully expressive (go nuts: loud
  > brand colour, bold transitions, full sound, every library in the toolkit)?"

  Minimal → `"finish": "premium"`; expressive → `"finish": "expressive"`. Skip it when the request
  already says ("Apple", "minimal" / "bold", "go nuts"). Then do everything below plus `maxx.md`,
  which plans the toolkit (`references/toolkit.md`) to that finish.
- **normal**: follow only this file. It costs far less, and the floor below keeps it good.

Don't skip the question because the request seems clear (a remake, a small film): the choice is
about cost and ambition, which only the user can set. Ask it once per film, not again on revisions.

## Token rules (both modes)
- Don't open the engine files. Their interfaces are documented here and in the comments at the top
  of `brand.js` and `timeline.js`. This covers demo.html, audio.html, capture-lib.mjs, direction.js,
  init.mjs, scan.mjs, stills.mjs, render.mjs and pw.mjs. (Maxx may grep one section of demo.html for a custom touch.)
- Maxx toolkit libraries are used only through `toolkit/toolkit.mjs` commands. Don't browse their
  repos in the cache, beyond what `toolkit.md` names.
- Learn the product from `scan.mjs`, not by exploring its source. Spot-read at most the 1–2 files
  the scan points to.
- Change generated files with small edits; don't rewrite them. Don't cat `scan.json` or `clips.js`;
  grep them.
- Images are the costliest input. Use `--quick` sheets and `--scene` re-checks, and open a single full
  frame only when a sheet cell looks wrong.

## Workflow

**1. Set up and scan.** Start the app (a preview build is smoother than dev), then:
```bash
SRC="<project>/DEMO/<name>-source"; mkdir -p "$SRC" && cp ~/.claude/skills/product-demo-video/scripts/* "$SRC/" && cd "$SRC"
node scan.mjs http://localhost:5173/ /other-route --src <project>
```
It prints tokens (CSS variables), measured colours and type, the logo, fonts, copy, routes, every
clickable control with a selector and position, and the source files worth a spot-read. Look at
`scan/home.jpg` once. Spot-read only the theme file it lists, to confirm accent and gradient.
Playwright not found → `npm i -D playwright-core`.

**2. Direction.** Write one line: personality, plus what the film must NOT feel like. Pick the
archetype; it sets music, hook style, framing, springs, zoom and pace. The **finish** is separate:
- `premium` (the default; storytelling.md §11): restraint after Apple's product films: a quiet void
  ground, colour only on the UI and one accent word, gliding cuts, almost no sound effects.
- `expressive` (maxx, when the user chose it; §12): go nuts, on a plan: a dark brand hook with glowing
  echoes, loud brand grounds on an energy curve that peaks on the differentiator, the archetype's wipes,
  full sound, and the whole toolkit.
- `lively` (normal mode): the archetype's ring wipes, brand gradients, highlighter and full Foley.
  Use it only for a playful consumer or community product, or when the user asks.

| `archetype` | Fits | Feels |
|---|---|---|
| `playful` | consumer, creative, community | bright major-7ths, springy (lively/expressive: circle wipes) |
| `precise` | fintech, dev tools, B2B, data | dorian, firm, left-aligned (lively/expressive: slide wipes) |
| `bold` | launches, sports, commerce | four-on-floor, fast, tilted window (lively/expressive: diagonal wipes) |
| `calm` | wellness, editorial, reading | slow lydian pads, blur-in, long holds (lively/expressive: drop wipes) |
| `noir` | AI, security, gaming, infra | phrygian, deep sub, swung hats, sharp |

**3. Storyboard → `storyboard.json`.** Hook → 3 scenes (maxx: 3–5) → end card. Pick the most visual,
most differentiating moments, and give the differentiator the longest scene.
```json
{ "product": "Ledgerly", "url": "http://localhost:5173/", "archetype": "precise", "mode": "normal", "finish": "premium",
  "seed": "localStorage.rows = JSON.stringify([...realistic records...])",
  "hook": { "lines": ["Close March", "in <mk>minutes</mk>."], "sub": "optional line" },
  "scenes": [
    { "id": "load", "path": "/", "load": true, "caption": "Your month, <mk>at a glance</mk>." },
    { "id": "export", "path": "/", "caption": "One click to <mk>export</mk>.", "cue": ["press", "ding"],
      "steps": [["tap", "#export"], ["look", "#toast"], ["wait", 1200]] } ],
  "end": { "tagline": "Books, <mk>closed</mk>.", "small": "ledgerly.app" } }
```
- **Steps** (film ms):
  - `["tap", sel]`: glide, press and mark `press`.
  - `["look", sel]`: after the result appears, the camera pans to it. Use it whenever the payoff shows up away from the click.
  - Also: `["to", sel]`, `["hover", sel, ms]`, `["type", text]`, `["press", key]`, `["scroll", px|"max", ms]`, `["wait", ms]`, `["mark", label]`, `["goto", path]`, `["js", code]`.
- **Scene options**: `focus` (the mark to push in on), `zoom`, `speed`, `len`, `off`, `bg` (premium:
  0 = the void, 1 = the one flash; expressive: 0 = deep, 1 = the loudest, for the differentiator), `wipe` (`glide|circle|slide|diag|drop`), `wipeD`, `glideDir`
  (`left|right|up|down`), `bgMotion` (`drift|still`), `frame` (`window|tilt|bleed`), `lift` (the differentiator).
- **Selectors**: copy them from the scan's control list.
- **Cue kinds**: `ticks`, `boing`, `run`, `ding`, `pop`, `whoosh`. Premium: ≤3 cues, only the hits that
  matter. Expressive: ≤6, the biggest on the differentiator.

**4. Generate, capture, review.**
```bash
node init.mjs                     # brand.js (from scan) · capture.mjs · timeline.js
APP_URL=http://localhost:5173/ node capture.mjs frames && node gen-clips.mjs
node stills.mjs stills --quick    # lint + checks; prints "clean" or exact fixes
```
- Confirm the `‹check›` lines in brand.js against the theme file and logo.
- Each take should show fps ≥60 in motion, no errors, and the expected marks.
- Apply the printed fixes (usually in timeline.js or a take's tail), then look at `stills/sheet.jpg`
  once. Re-check a fixed scene with `--scene <id>`.
- Re-capture one take with `node capture.mjs frames <take>`. Re-run `init.mjs` only on files still
  marked `@template`, or with `--only timeline`.

**5. Render and verify.** `node render.mjs "<project>/DEMO/<Product>-<name>.mp4"`. Confirm audio and
duration (`ffprobe` or `afinfo`). Keep the source folder.

**6. Hand over**: the path, a beat table, how to re-render, and for social, two brief post captions (X, LinkedIn).

## Quality floor (normal mode must still hit all of these)
- Realistic, plentiful seeded data. An empty app or "Test 1" sinks the film. Write `seed` first.
- The hook is in the product's own voice (use the scan's copy), ≤6 words, one `<mk>` word. Lead
  with a number if the product has one.
- Every scene is one cause → effect, and the payoff is on screen: add `look` when the result appears away
  from the click.
- Real logo and exact brand values (‹check› lines confirmed); captions say what happens, not feature names.
- Every crop and push-in is fitted to a **measured** subject (`a.frame` in capture.mjs → `frameOn` /
  tile `spot`), never to guessed fractions. No frame edge cuts through text, a control row or the
  moving payoff. If an edge would, widen the subject or reshape the tile (portrait for vertical motion).
- The score has an arrangement, not a loop: mark the differentiator scene `lift: true` so it gets the
  break → riser → impact → full groove; verses and fills vary around it.
- Colour and pace are separate dials (storytelling.md §10): a dark colour script (void hook, void
  middle with the colour on the UI, one bright flash on a card, paper end card) with a measured ~23 s
  edit, the differentiator as one continuous shot (time-remap long holds, don't split it). "More
  intense" changes colour, type and sound, not scene lengths.
- Premium restraint (§11): one idea per shot, the brand's own font everywhere, one loud thing per
  frame, invisible cuts, every cut on the beat, and sound effects only where they matter. Lint checks each one.
- Expressive (§12, maxx): loud on purpose. An energy curve that peaks on the differentiator, one star
  per beat, the UI never covered (post passes over clips at mix ≤0.5), titles ≥3:1, every hit on the
  beat, and everything in the brand's own colours, font and art. Lint checks contrast, cues and the beat.
- Lint clean, plus one look at the sheet, before rendering.

## Rules that matter most (why: references/storytelling.md, read in maxx)
- Product on screen by ~2.5 s, first interaction by ~7 s; 20–30 s total.
- Quiet captions under the window, ≤6 words, held ≥2.2 s. Push in 1.3–1.7× to read; one camera move
  per beat. No crossfades between UI scenes; take speed ≤1.25×; let payoffs land.
- Slow-motion capture (rate 0.5); never also patch rAF. Never invent UI.
- Screencast frames are capped at the viewport size (1440 px wide), so dpr alone won't sharpen a
  deep crop. For detail takes, scale the app itself inside the take (`.app-root{transform:scale(s)}`,
  origin solved so the subject lands centred), then `a.frame` the subject after the zoom.
- It must be recognisably this product's film: if a logo swap would make it fit another product,
  change the direction.
