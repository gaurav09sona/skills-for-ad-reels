# Pen-line + watercolour picture book style (optional)

An optional render style for **animated picture books**: wobbly pen lines and layered watercolour washes on beige paper,
told in chapters. Each chapter opens with a printed chapter card. The first shot draws itself stroke by stroke, and the
chapter ends with a page curl. It is built on its own Vite + TypeScript canvas engine, not the `lib/` page contract.
Everything else in tastyvideo still applies: treatment, stills gate, sound, QA and the full render on a fast machine. Pick it for
bedtime stories, multi-chapter children's books, and gentle "storybook" narration with characters who talk.

Trigger words: picture book, storybook, pen and watercolour, ink and wash, watercolor, beige paper, bedtime story,
chapters, children's book, draw-on, hand-drawn reveal.

Starter (our own work, Oct 2026; the engine has made two books, including a 119.3 s night-story chapter):
- Self-contained starter: [../../scripts/picturebook/](../../scripts/picturebook/). It has the engine, an example
  three-shot chapter, example rigs, the TTS, music, stills, recorder and QA tools, and `pc-render.ps1`.

## Examples

Code stills rendered from the example chapter in `scripts/picturebook/` (no AI images).

![Doorstep close-up](examples/pen-watercolor-picturebook-01.jpg)
*Doorstep close-up: pen line over layered washes, a round door with a warm inner glow, starry night sky.*

![Valley wide](examples/pen-watercolor-picturebook-02.jpg)
*Valley wide: misty hills in depth layers, a tiny lit figure on the path, soft vignette edges.*

![Draw-on in progress](examples/pen-watercolor-picturebook-03.jpg)
*Draw-on in progress: the pen lines are down and the watercolour is still filling in.*

![Contact sheet](examples/pen-watercolor-picturebook-contact.jpg)
*Contact sheet: eight frames from the example chapter, from the draw-on to the wide walking shot.*

## 1. The spec (the original brief, still the bar)

- Pen line + watercolour on **beige paper**, an animated picture book, English text and voices on the video.
- **Storyboarded camera:** 4–7 shots per chapter (close / medium / wide / insert), each with its own framing and move.
  Never one uniform pan across a long painting.
- **Hook within 5 s:** who, plus what is wrong, both spoken and seen over the first shot while it draws itself on.
- No purple drift. No hard rectangles: vignettes, cards and patches have soft edges. No bare paper at the bottom of
  wide shots, in any framing (landscape and portrait).
- **Chapter transition:** page curl, then the next chapter card printed on the paper underneath (hold ≥ 1.5 s, locked
  when the curl starts covering), then the paper fades while the new chapter draws itself on.
- Wet-brush **dab wipes** between shots inside a chapter.
- Viewer controls only: start, pause/resume, sound, replay, chapter skip. Every magic beat plays itself; nothing is
  clicked or tapped to advance the story.
- One **TEMPO** knob scales gaps and speech rate for the whole chapter.
- Phone portrait works: camera base scale = `max(W/880, H/1320)`, plus per-shot `portrait: {dx, dy, zoom}`.
- **Stills first, in code.** When shown AI images, the user asked "these are generated images?" and then "build the
  engine first, render chapter 1 stills in code". AI stills are only ever a style or mood reference. The approval stills
  must come from the real renderer.

## 2. Architecture (`scripts/picturebook/src`)

The whole film is a pure function of `t`, so play, pause, seek, chapter skip and frame-stepped recording are all the
same call.

| Module | Role |
|---|---|
| `engine/rng, color, clock` | Seeded RNG (`rng(seed)`, `gauss`, `range`), colour mix/rgba, a pausable clock |
| `engine/ink` | `inkStroke(pts, {width, taper, wobble, alpha, seed})`: variable-width pen line with tapered ends |
| `engine/watercolor` | `wash` (deformed, layered translucent polygons with edge darkening), `blob`, `softEllipse`, `glow` (additive), `mistBand`, paper texture, paper `knockout`, `purpleFraction` |
| `engine/plate` | Depth layers `sky .12 / far .35 / back .62 / mid 1 / actors 1 / fore 1.38` (parallax factor), vertical parallax 0.12. `buildPlateCache` bakes each layer once per shot for that shot's camera range; items flagged `dynamic` redraw every frame |
| `engine/camera` | Camera keys, log-space zoom, shake, `baseScale(W,H)` |
| `engine/stage` | Paper, chapter card, page curl, gold flood, `drawWetWipe` |
| `engine/film` | Chapters on one timeline. `CARD_PRINT .9`, `CARD_HOLD 1.6`, `PAPER_FADE .7`, `CURL 1.4`, `FLOOD 2.5`; intro = 2.3 s |
| `engine/tracks` | Audio elements slaved to `t` (re-seek only past 0.2 s drift) |
| `engine/drawrec, drawon` | Stroke recording while baking, and the hand-drawn reveal (§3) |
| `story/scriptN.ts` | **Pure data:** `LINES`, `VOICES`, `TEMPO`, `CARD`, `EV` (named beats), `WIPE`, `DRAW_ON` windows, `SHOTS` (camera keys, actor tracks, portrait) |
| `story/scenesN.ts` | Plates (one function per scene, items per layer, each seeded) + the card vignette |
| `story/runtimeN.ts` | Binds the script, real voice timings and plates; hooks: `variants` (e.g. unlit/lit bakes), `plate`, `ground`, `light`, `state`, `actors`, `hand`, `opts` (overlay masks) |
| `story/shotkit.ts` | `resolveShots`, `trackAt` (keys, tweens, cycles, blink, lip-sync), `ShotFilm` |
| `story/actors.ts` | SVG part-based rigs (paper underlay + watercolour fill + wobbly ink) rasterised, paper knockout, light tint, cached by `JSON(params)` |
| `main.ts` | Start screen + controls; `?still=<shot\|card\|t:secs>` sets `window.__STILL={done,purple}`; `?record=1` exposes `window.__film.renderAt(t)` |

**Cues:** every time in the script is a `When`: either seconds, or `{line, frac | at:'end' | word, off}`. Shots, camera
keys, actor keys, events and music sections all anchor to voice lines. Re-voicing or changing TEMPO then moves
everything together. Before voicing, the runtime estimates line times from word counts, so stills already work.

**Caching numbers (1280×720):**
- About 325 MB of layer caches per chapter, baked in about 11 s.
- In-page render is about 120–270 ms per frame in the worst case.
- On a desktop PC: 2863 frames in about 89 s, about 110 s for the whole run.
- Caches are heavy on phones; keep the device-pixel ratio ≤ 1.5 and bake only the shots you need for stills
  (`buildAt`).

## 3. Hand-drawn draw-on that does not flash

The first version flashed ("the first couple of seconds look weird, flashing, not like natural drawing"). It had three
root causes:
1. **RNG inside a growing loop.** The reveal mask called the seeded RNG inside a loop whose length grew with progress,
   so every later random value shifted each frame and the bands blinked. **Draw a fixed count of random numbers
   up front, independent of progress.**
2. **Screen-fixed sweep masks on moving things.** Actors and dynamic items moved under a mask that stayed put.
   Reveal masks must be anchored to the thing being revealed.
3. **Big horizontal colour bands** made whole objects fade in instead of being painted.

The fix (`drawrec.ts` + `drawon.ts`):
- While baking, record each `inkStroke` path and each wash bbox.
- **Ink** grows along its own path, as a round-capped mask over the real baked ink, with a nib dot on long thin
  strokes. Order: long and heavy strokes first, sweeping left to right, details later.
- Layers are staggered `sky/far → back → mid → actors → fore`.
- **Washes** bleed outward from 1–6 wet spots, then a late grid fill, then a 0.3 s pin-hole close. At the end the
  reveal is pixel-identical to the cache, so the hand-over is invisible.
- **Actors** take their pen paths from the SVG (`getTotalLength / getPointAtLength / getCTM`). Blinks are suppressed
  while they are being drawn.
- Masks accumulate forward and reset on a backward seek, so it stays deterministic.
- `DRAW_ON` windows: ink from 0.35–2.45 s, colour done by 3.25 s. Only chapter-opening shots draw on.
- Result: the flicker metric went from 29 frames to 0 in the first book, and to 0 over the first 9 s in the second.

## 4. Watercolour colour discipline

- **Purple shift:** 8-bit rounding of many low-alpha layers drifts toward violet. Keep every wash layer alpha
  ≥ `MIN_ALPHA` 0.06, use fewer and stronger layers, and check `purpleFraction` on every still.
- **Night skies:** use a light paper knockout (0.12) so the wash does not speckle grey.
- **No hard edges:**
  - Card vignettes and patches are stacked `softEllipse`s, not polygons.
  - Path ends taper.
  - Mountain feet dissolve into mist; no stepped bases.
- **No flat bands:** hills undulate (2–3 sines) and carry crest trees. Ground layers extend far below the frame.
- **Canopies:** paint one scalloped union mass and ink only the exposed arcs. A ring of separate circles reads as
  "cabbage".
- **Glows:** additive glows have low core alphas, or they blow out to white.

## 5. Night palette (`night.ts` `NP`, all saturated ×1.15)

| Group | Colours |
|---|---|
| Sky | skyTop `#152e4e`, sky `#1d3d62`, skyMid `#24557a`, skyLow `#3a7598`, horizon `#5b93a8` |
| Land | hillFar `#2c5470`, hillMid `#2b5a5a`, hillNear `#335f4c`, meadow `#467254`, tree `#1f4a46`, treeDark `#173a3a`, treeRim `#4f8a86` |
| Light | warm `#ffcf6a`, warmCore (255,244,200), ember `#e0742e`, amber `#f0a040` |
| Other | mist `#9ec4cf`, path `#b89a6a` |

Rules:
- Mix blues toward **teal, never violet**.
- Warm lantern and window light is an additive glow over the cool scene.
- Actor night tint is `{#3d6f8c, .16}`; warm tint is `{#ffbf5a, .14}`.
- A teal rim light (`treeRim`) keeps silhouettes readable.
- Flicker is a pure function of `t` (two summed sines).
- A light that "grows with bravery" maps one 0–1 parameter to its look and radius:

| Bravery | Look | Radius |
|---|---|---|
| 0 | ember | — |
| 0.3 | amber flicker | 60 |
| 0.6 | steady honey | 160 |
| 1 | white-gold with star specks | 320+ |

The climax "flare" uses three things:
- A shock-ring.
- A radial mask that paints a baked **lit variant** of the plate outward from the light's screen position.
- An actor light crossfade from night to warm.

## 6. Characters and motion: smooth in-betweens

A character's poses **snapped** from key to key. The fix (`shotkit` `tweenParams`):
- Numbers and number arrays lerp; `expr` and `pose` recurse; a missing `look` counts as `[0,0]`.
- Discrete fields flip at the breakdown, `u = 0.5`.
- Every key has a `blend` (default 0.45 s), eased in-out and **quantised to 10 drawings**. Each drawing is one cached
  bitmap, so in-betweens stay cheap and still look hand-made.
- Prefer **continuous params over modes**:
  - Hold chest↔out becomes `holdK` 0..1, which lerps the arms and the prop.
  - The owl's `wingLift` 0..1 rotates the folded wing -118° and fans the primaries out.
  - Mode-only fields (tail and ear modes, brows, mouth shapes) still flip, so keep those changes small or hide them
    in a blink.
- An interrupted blend continues from the pose actually drawn; it does not jump back to the previous key.
- **Cycles** (walk, wing flap) swing continuously at about 6 levels, instead of 4-step pops; `bob` is in world units.
- Idle life: per-actor blinks with a stable period and offset from the id (never in sync); `sway`; lip-sync from the
  voice clip's RMS envelope (30 fps, three mouth openings).

## 7. Sound

- **Voices: edge-tts fallback** (`tools/tts/tts_book.py`; Doubao when `VOLC_TTS_APPID`/`TOKEN` are set):
  - US cast that worked: narrator `en-US-AvaNeural` −10 % / −1 Hz; child `en-US-AnaNeural` −6 % (Edge's real child
    voice, natural pitch; do not pitch an adult voice up); old owl `en-GB-SoniaNeural` −16 % / −5 Hz.
  - British cast that worked: narrator `en-GB-SoniaNeural`, child `en-GB-MaisieNeural`.
- **Truncation:** edge-tts sometimes ends the stream mid-sentence ("No audio was received", or a short clip). Retry up
  to 5× until the WordBoundary count is ≥ 90 % of the words. The cache key is `sha1([engine, text, voice, rate])`.
- **Placement:** `t = max(at·TEMPO, prevEnd + gap·TEMPO)`; TTS rate is divided by TEMPO. Write the **LRC from real
  durations**, never from estimates. Voice clips are cut per line with RMS envelopes for lip-sync. Everything is packed
  into generated `narrationpack.ts` / `voicepack.ts` (data URIs), so the page runs offline.
- **Music** (`tools/music.py`):
  - numpy pentatonic pads, plucks and bells with a comb reverb.
  - Sections are laid on the real line timings from `EV` anchors (calm → held breath → climax run + bells →
    walking resolve).
  - The track starts 2.3 s early under the card and runs 12.5 s past the end through the page turn. AAC 96k, gain 0.42
    under voice.
- **Level:** our first mix came out at a mean of −24.7 dB and a peak of −5.8 dB, not at −14 LUFS. The starter's
  `record-preview.mjs` now loudnorms the mix to `LUFS=-14` by default. Check it with
  `ffmpeg -af ebur128` ([qa-and-delivery](../qa/qa-and-delivery.md)).

## 8. Workflow that worked

1. Story and chapter beats → `STORY.md`. Set the shots per chapter and the hook.
2. Optional AI stills as **style reference only**. Say so when showing them.
3. Engine + code stills of every shot, the chapter card, and one portrait framing. Run `check-stills.py`. Use new
   file names per iteration, because image viewers and agent file readers can cache by path. Wait for approval.
4. Voice → real timings → music on the same anchors.
5. Animate. Verify with **short captures only** (a few seconds with `T1=9`) and run `flicker-check.py`.
6. **Full render on a fast machine (Windows example):**
   - Ship a small zip of the project (Python `zipfile`; skip `node_modules`, `stills-code`, `preview`, the tts
     cache; about 3.5 MB).
   - Run `pc-render.ps1` in one approved command (it runs `npm install` when `node_modules\vite` is missing, starts
     vite hidden, polls, records, and stops vite).
   - Send later fixes as tiny patch zips with `Expand-Archive -Force`.
   - Run Windows commands from a `.ps1` file (`powershell -NoProfile -ExecutionPolicy Bypass -File …`). Inline `$vars` get
     expanded or stripped by the calling shell.
7. Phone copy: `-vf scale=960:-2 -c:v libx264 -profile:v main -crf 26 -pix_fmt yuv420p -c:a aac -b:a 96k
   -movflags +faststart` (about 8 MB for 2 min), or `pc-render.ps1 -Phone`.

## 9. Lessons learned (weak spots to check every chapter)

| Weak spot | Fix |
|---|---|
| Flashing during the draw-on | §3: fixed RNG counts, object-anchored masks, path-grown ink, pixel-identical hand-over |
| Poses snap | §6: param tweens with `blend`, quantised drawings, continuous params |
| Camera push crops on-screen text (a carved tag, a sign) | Fade the text out before the push, or keep it inside the end framing |
| Ghosting: lower layers show through an opaque layer's paper knockout | Paper underlay under opaque shapes; keep knockout light (skies 0.12) or off on layers that must cover |
| Hard rectangle edges (card vignette, path caps, mountain feet) | Soft ellipses, tapered ends, mist at the base |
| Flat hill bands, "cabbage ring" canopies | Undulating crests + crest trees; one scalloped canopy mass |
| Blown-out glows | Lower the additive core alpha; scale the glow with actor size |
| Long static close-ups | Every shot gets a slow push or drift + a key change every 2–4 s |
| Characters tiny in wides | Scale ≥ 0.22 or cut to a medium; a light or rim makes them pop |
| Synthetic TTS | Pick voices per role (above); slower rates; real child voice |
| Narration contradicts the picture ("found" vs "given" the lantern) | Read the script against the storyboard before voicing |
| Caches heavy on phones | DPR ≤ 1.5, rebuild on resize, bake only what is visible |
| Flicker check flags the page curl | Known false positive (the moving curl edge); confirm by eye or region brightness |

## 10. Pipeline checklist

- [ ] 4–7 storyboarded shots per chapter; hook spoken and seen within 5 s.
- [ ] Code stills of every shot + card + one portrait. `check-stills.py`: purple < 0.5 %, no bottom paper on wides.
      Approved before animating.
- [ ] Voiced with real timings (truncation retry); LRC from real durations; lip-sync envelopes; music on `EV` anchors.
- [ ] Chapter-opening draw-on: `flicker-check.py` reports 0 frames over the first 9 s.
- [ ] Every key blends (no snaps); every shot moves; wet wipes between shots; page curl + card (≥ 1.5 s) between
      chapters.
- [ ] Viewer controls only; every magic beat plays itself.
- [ ] Full render on a fast machine (`pc-render.ps1`); mix at about -14 LUFS; phone copy; frames contact sheet reviewed.
