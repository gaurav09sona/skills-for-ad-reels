---
name: "vox-video"
description: "Build Vox-style editorial motion graphics with Remotion and hand them off to Selects as B-roll. Use when creating Vox/documentary-style explainer scenes, paper/newsprint image stylization, maps, charts, archival treatments, marker annotations, or when placing rendered graphics back into a Selects draft."
---

# Vox Video — Remotion implementation of the Vox style contract

This skill implements `references/VOX-STYLE-CHARACTERISTICS.md` (the style contract,
sourced from 22 transcribed Vox shorts + build findings) as a Remotion component
system. **The contract is law. This skill is the compiler.**

No external generative AI is used for visuals. Everything is deterministic code:
maps from free geo data, charts from data, halftone/paper treatment from canvas math.
The only non-code inputs are photo/document assets (archival, stock, screenshots)
and optionally a locally generated voiceover.

## How to run a job

Follow this in order. **Step 3 is a hard stop, and so is step 6.**

If the skill isn't installed in this project yet, do Setup below first — the
render check there tells you the install is sound before you spend a job
finding out it isn't.

### 1 · Gather the inputs — ask, don't guess

**Ask all of this in ONE message, before doing anything else.** Drip-feeding
questions across a session is worse than a single round: the user answers three
things once, and you plan with the whole picture instead of re-planning each
time a new constraint arrives.

- **Which Selects project and draft?** `selects.listProjects()` and
  `draft.meta()` if they don't know the ids. Skip if the piece isn't going into
  Selects.
- **What material is there, and where?** A folder path — then ask what's IN it:
  source documents, screenshots, footage, photographs of people, data tables.
  This is the substantive question of the three. §0's second law is *evidence
  looks physical — show receipts, don't assert*, and the receipts have to come
  from somewhere. A piece assembled from nothing but drawn charts is a
  presentation, not journalism.
  If there is genuinely no material, say so and plan around it: maps, data and
  physicalised scale are all authored from numbers — see `references/craft.md`.
- **Is there a texture pack?** A folder of paper scans, or "no — use
  procedural". Don't assume.

### 2 · Read before you plan

- `draft.meta()` → **fps**. Set the composition to it exactly; never round
  29.97 to 30. A mismatch is what makes a placed graphic drift against the VO.
- `draft.words()` → utterances, their frame ranges, and the gaps between them.
  Every timing you author traces back to a word. Nothing is eyeballed.
- **Actually look at every asset.** Read the images. You cannot design a beat
  around a screenshot you have not seen — a benchmark table you did not open is
  a table whose best argument you will miss.
- If a texture pack was supplied: register `TextureSwatches` with each candidate
  as `scanSrc`, render the still, **show it to the user and let them pick**. One
  stock for the whole piece (§0).

### 3 · Storyboard — then STOP

Write `docs/STORYBOARD-<name>.md`. Per beat:

| | |
|---|---|
| VO | the line, verbatim, with its frame range from `words()` |
| argues | the one idea. If you can't state it, the beat isn't real |
| source | the document, and **what the visual adds it can't say** — context, consequence, scale, place. Never the same claim redrawn |
| arrivals | what enters, on which word, in what order (evidence → gesture → voice) |
| exits | what demotes, what leaves |

Then structure: merge beats separated by under ~10 frames of camera (§11),
and state the coverage — roughly half to two-thirds, with the pivot and the
punchline left on camera.

**Present it and wait for agreement. Do not write scene code first.**

This gate is not politeness. Structural mistakes are invisible in a parameter
and obvious in a sentence: "six scenes joined by five transitions" reads as
wrong on the page, but in code it looks like a tuning problem, and you will
spend a dozen renders easing the joints instead of removing them. If you find
yourself adjusting travel durations, go back to step 3.

### 4 · Build

One page: `<VoxFrame>` + `<Staged>` arrivals. `<VoxDesk>` only if the piece is
long enough that camera travel earns its place. Markup goes on **last**.

### 5 · Verify — not optional

Render, sweep **every** frame for blanks, then extract and look at 4–6 including
one at each arrival. See "Verify before you ship".

### 6 · Show it, then place it

**Send the render to the user before you touch their draft.** Placing a graphic
is a mutation of their edit, and "it verified clean" is not the same as "it is
what they wanted" — verification catches blank frames, not a beat that argues
the wrong thing. Show the video, say what changed, and let them look.

Then `overlayResource` onto the draft span (see the Selects handoff section).
`revertCommit` the previous version first if you are replacing one, or the two
clips stack.

When something is wrong afterwards, change the storyboard and rebuild — not the
easing.

## Setup — installs and verifies with no assets at all

**Scope this claim correctly.** *Installing* the skill needs no files: maps come
from an npm package, charts from arrays, the paper stock is procedural, fonts
are fetched by the loader, and the foley is synthesised. That is deliberate —
the install check must be able to fail for one reason only.

*Making a piece* is different. Evidence is the point (§0 law 2), and a good one
is built mostly from documents, footage and photographs you had to go and find.
The procedural fallbacks exist so a fresh clone renders and so you are never
blocked; they are not a house style.

```bash
npx create-video@latest                       # if you don't have a project
npx skills add remotion-dev/skills            # /remotion-docs for API questions

npm i remotion @remotion/cli @remotion/google-fonts d3-geo topojson-client world-atlas
npm i -D @types/d3-geo @types/topojson-client @napi-rs/canvas
```

Then:

1. Copy `remotion/` into the project as `src/vox/`, and `import './vox/fonts'`
   once at the composition root — side-effect import, before any scene renders.
2. `bash scripts/make-foley.sh` — writes the five §9 hits that
   `components/Foley.tsx` expects into `public/vox-assets/foley/`. Skip it and
   the audio components point at files that don't exist.
3. `node scripts/make-placeholder-assets.mjs` — only if you want a stand-in
   cutout and document for `PaperizedImage` / `DocumentCard` before you have
   real material. Delete them once you do.
4. Add one line to your Root — that registers both the install check and the
   stock picker, with the right dimensions already filled in:

   ```tsx
   import { VoxCompositions } from './vox/register';
   // inside the root component:
   <VoxCompositions />
   ```

   Then `npx remotion render StarterScene out/check.mp4`. **If that renders, the
   install is correct** — it uses zero assets, and `StarterScene.tsx` is also
   the template for the default assembly: one page, no camera moves, `<Staged>`
   arrivals.

   Pass `<VoxCompositions scanSrc={staticFile('vox-assets/textures/yours.jpg')} />`
   to put your own paper scan in the swatch sheet alongside the procedural six.

**Never hand-type a font family.** `vox-theme.ts` builds `FONTS` from the names
`fonts.ts` reads back off the loader. `Source Serif 4` registers as **`Source
Serif Four`**, and a wrong family name does not throw — it silently falls back
to a system face, and "heavy sans" quietly becomes Helvetica in every frame.

Assets, when you have them, live in `public/vox-assets/`.

## Operating loop (per narration beat) — from contract §0c

For each beat, build ONE scene component. Never a static comp:

1. **One focal object** at 50–70% of frame. Demote everything else.
2. Place on the grid (`vox-theme.ts` GRID). Evidence may tilt ≤3°; **type never tilts**.
3. **Evidence enters first** — `<Evidence>` (physical slide + hard shadow + settle).
4. **Gesture draws as VO names the detail** — `<MarkerCircle>` / `<HighlighterSwipe>`.
5. **Voice lands last** — `<Voice>` (set type, pop over 12–20 frames, ease-OUT).
6. **Declutter** — current idea + at most one prior element stays.

Enter order = reading order = narration order.

## Traps — earned the hard way, do not rediscover these

**A curve cut must never land on a build.** The cut IS the entrance: both sides
are moving at peak velocity and the incoming scene has to arrive already formed.
If its elements also animate up from nothing at local frame 0, the seam lands on
an empty page — the one thing §5b and §12 forbid outright, and it is invisible in
a scrub because it lasts a few frames. Use `Evidence instant` and
`VoxBarChart chromeInstant` (the labels are the axes; axes cannot fade in).

**Halftone on white is multiply, not Overlay.** §2 says Overlay, and that is
right over midtones — but Overlay is screen-on-light, so over a white screenshot
it does *nothing*, and a news page is mostly white. Multiply lays ink down at
both ends.

**Gate weave is not boil.** §1's 12fps cadence governs hand-drawn marks. Run the
CAMERA on it and at 29.97 it re-seeds every ~2.5 frames and buzzes. A projector
gate drifts: `weavePeriod` 10–15 frames, `weaveAmp` under half a pixel,
`flickerAmp` around 0.004. Grain keeps its own 12fps clock underneath.

**`box-shadow` is the bounding box.** On a transparent cutout or a torn-edge card
it draws a hard rectangle in mid-air around the silhouette you just cut out. Pass
`shadow={false}` to `<Evidence>` and let the child draw its own from its alpha
(`PaperizedImage`, `DocumentCard` both do).

**Type that pops in accent must have room to settle.** `accentPop` fades yellow →
charcoal starting ~20 frames after it lands. If the beat ends before that, the
line stays accent for its whole life and you have two accented things in frame,
against §7d. Either give it the room or drop the pop.

## Verify before you ship (mandatory)

1. `npx remotion render <Comp> out/check.mp4` (or `--frames` for a still range).
2. **Sweep every frame for blanks**, don't sample — a cut landing on an empty
   page hides between your sampled frames:
   ```
   ffprobe -v error -f lavfi -i "movie=out/check.mp4,signalstats" \
     -show_entries frame_tags=lavfi.signalstats.YMIN -of csv=p=0 \
     | awk -F, '{if($1>150) print "blank-ish frame "NR-1" YMIN="$1}'
   ```
   Any hit is a frame with nothing dark on it. On a warm page, real content puts
   YMIN near 0; an empty page sits around 200.
3. Extract 4–6 frames with ffmpeg, INSPECT them (read the images), check against
   contract §12 checklist: texture on every surface, no flat solids, type on grid,
   one accent in frame, grain on top, no frozen frames. Include a frame at each
   internal cut.
4. Fix, re-render. Never deliver a first render blind.

## Selects handoff — render contract (from §13, verified in production)

- **fps must equal the Selects sequence fps** — read `DraftMeta.fps` first, set the
  Remotion composition fps to match. Don't trust labels.
- **SAR 1:1** — Remotion outputs square pixels by default; do not post-process with
  ffmpeg filters that drift SAR (if you must, end with `setsar=1`).
- **Clip length ≥ target span** or the overlay hard-errors. Overlay duration = the
  span's duration, not the clip's. Render a little long; trim in Selects.
- Alpha overlays (title cards, lower thirds): render ProRes 4444 with alpha
  (`--codec prores --prores-profile 4444 --pixel-format yuva444p10le`).
- In Selects MCP: `add_files_to_project` must be its own call — it fails alongside
  an uncommitted new draft. It also needs a `libraryId`, which nothing in the
  run_script SDK returns; recover it with `read_app_log` filtered on
  `libraryId`.
- **Place with `draft.overlayResource({resource, over: span})`, not
  `add_clips_to_timeline`.** Graphics are cut to the DRAFT's word timings, i.e.
  the edit timeline, and `add_clips_to_timeline` is SOURCE-timed. Every seam in
  the draft makes the two diverge — a single removed word puts everything after
  it out by that many frames, and every marker and highlighter past that point
  drifts. `overlayResource` takes an edit-timeline Span, so the mapping never
  comes up. Stage first: an overlay should report `deltaFrames: 0`.
- **The clip's frame 0 lands on the span's `startFrame`.** So author the
  composition in SPAN-RELATIVE frames, not absolute draft frames. When the
  graphic covers the head of the draft the two coincide and the rule is
  invisible — overlay onto a span starting at f900 with a composition authored
  against absolute draft frames and every beat is 900 frames out. Either author
  relative to the span start, or offset into the clip with `sourceStartSeconds`.
- **`deltaFrames: 0` is not an alignment check.** It only proves you made an
  overlay rather than an insert. A graphic placed a whole beat late reports
  `deltaFrames: 0` too. After committing, verify against the words:

  ```ts
  const live = (await d.words()).filter((w) => !w.cut);
  const at = (f: number) => live.find((w) => f >= w.startFrame && f < w.endFrame)?.text;
  display(await d.captureFrames({ frames: [/* frames your storyboard names */] }));
  ```

  Pick the frames the storyboard says something specific happens on — the word a
  marker draws on, the word a punch lands on — and confirm the graphic is doing
  that thing on that frame. This is the only check that catches a graphic that
  is placed correctly but authored to the wrong timings.
- Undo a placement with `draft.revertCommit(commitId)` before overlaying a new
  version, or the two clips stack.
- `expand()` on a span is semantic (snaps to word/utterance boundaries). For an
  exact duration walk `words()` and build with `through()`.

## References (read on demand, do not bulk-load)

- `references/VOX-STYLE-CHARACTERISTICS.md` — the style contract. Read the § for
  whatever you're building (index at the top of the file).
- `references/components.md` — **the component map**, surface stocks, image
  stylization. Look here for "which component does X".
- `references/craft.md` — authoring visuals rather than sourcing them, how
  scenes connect, scene assembly rules.
- `references/design-tokens.md` — token values and rationale. PROPOSED values are
  marked; confirm before treating as final.
- `references/remotion-mapping.md` — AE technique → Remotion implementation.
