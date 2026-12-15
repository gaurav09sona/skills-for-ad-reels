# Craft — what to build, and how scenes connect

The editorial decisions: authoring visuals instead of sourcing them, joining
scenes, and assembling a piece. Read alongside the style contract.

## Author the visual — don't source it

The default failure mode is assembling a piece out of screenshots of other
people's pages and treating them to look like paper. That is the *supporting*
move. The visual that explains the thing usually does not exist yet, so draw it
— and §0's second law is why: a news article *about* a benchmark is an
assertion, the benchmark is the receipt.

| Want | Build it with |
|---|---|
| geography, routes, "where this comes from" | `VoxMap` — d3-geo + world-atlas, no API key, no asset |
| "it isn't one result, it's the pattern" | `VoxSmallMultiples` — every panel, one accented series, rank per panel |
| a number nobody can feel | `Isotype` — one mark = N, marks land on the stagger so you count them |
| two quantities compared | `AreaCompare` — side = √value, so the eye compares AREA. Scaling the side by the value exaggerates by the square |
| tactile sound (§9) | `Foley` + `FOLEY` — synthesised set in `public/vox-assets/foley/` |

`VoxMap` notes: the ocean is the page, not a blue fill. Use `rotate` to put the
subject in the middle — a Pacific story on a 0°-centred map puts the two
countries at opposite edges and sends every route across the antimeridian, where
it splits in half and reads as a bug. Routes are sampled in geographic space and
handed to `geoPath` so d3 does the clipping; projecting the points yourself and
joining them draws straight through the seam.

§9 is called "the underrated one" for a reason — *"What makes Vox videos so
satisfying? It's the sound."* The foley set is synthesised with ffmpeg
(`scripts/`-style shaped noise and a low sine), so there is nothing to license
and nothing to redistribute. Land each hit on the frame the thing physically
happens; a cue three frames late reads as a worse edit.

## Connecting scenes (§5b, §8b, §0b)

How Vox gets from one scene to the next is half the style. The contract splits
the moves in two, and so does the code:

**Joints** — for the rarer case where you genuinely need a cut rather than an
arrival. Read "Assembling a piece" below first: most of the time you want
neither of these.

| Move | Use it when | Grammar |
|---|---|---|
| **curve cut** `curveCut.ts` | the default, always, unless something better is earned | HARD. One beat on screen at a time; both sides ride one heavy ease and the cut lands at peak velocity, where the eye can't catch it |
| **page turn** `transitions.ts` `pageTurn` | the thing on screen IS paper and turning it is what that object does | OVERLAPPING. The top sheet hinges and swings away; the next is already lying underneath |

**Continuity moves** — inside one graphic. §11 wants beats merged and the
transition happening *within* the merged graphic, so these carry most of the work.

| Move | What it does |
|---|---|
| **quote lift** `QuoteLift.tsx` | document → push to the passage → highlighter sweeps → the quote lifts off as serif type while the doc ghosts behind. A sanctioned layer crossing: evidence becomes voice in one move. Ration it |
| **chart morph** `VoxBarChart` `morphTo` | morph a chart into its next state (totals → per capita, bars reordering) instead of cutting to chart #2. Rows are matched by label so a row that changes rank travels there |
| **punch, hold, release** `motion.ts` `punchIn` | the camera version of markup. Land it on the word, target the region, and release to neutral BEFORE any cut |

### Assembling a piece — start here

**One page. Objects arrive, demote and leave. The camera does not move.**

That is the default and it is not a stylistic preference — §11 asks for one
continuous graphic with the transitions INSIDE it. A piece built as N scenes
joined by N−1 transitions is a slideshow with wipes, and no amount of easing
fixes it. The tell is that you find yourself tuning transition durations.

So the question "what transition goes here?" is usually the wrong question. The
right one is "what arrives, what demotes, what leaves?" — `<Staged>` is the
component for all three, and having EXITS is what makes a single page work: if
objects can only arrive, the only way to change subject is to move the camera
somewhere else.

Prior evidence **demotes and stays** (§0c: "the current idea plus at most one
prior element"). Small, grey, out of the way — not deleted, because deleting it
loses the thread, and not left at full value, because then it competes.

`<VoxDesk>` — camera travel across a large surface — is the exception. It earns
its place in a long piece whose beats are genuinely in different places. In a
short one it spends the runtime moving instead of arguing.

### Two rules that are easy to get wrong

- **A page turn needs congruent sheets.** The sheet underneath must sit INSIDE
  the top one's footprint and roughly centred on it. If it pokes out you are
  just watching two cards swap, and the move collapses into the slideshow it is
  supposed to avoid. A little counter-tilt is right — a real stack is never
  squared.
- **Release a punch before a joint.** Cuts have to happen at neutral zoom or the
  magnified jump breaks the shared curve (§5c).

A punch is the one camera move worth spending in a short piece, and §5c says
where: land it on the word, target the region, release before anything else
happens so nothing occurs at a magnified zoom.

## Scene assembly rules

- Every scene starts on the exact last frame of the previous scene (one continuous
  shot). Compose scenes in a master `<Series>`; transitions live INSIDE graphics
  (contract §11 — merge beats separated by <10 frames of camera).
- Default transition = curve cut (`curveCut.ts`). Literal page-turns only when the
  object on screen IS paper. Never cut to blank.
- Charts: build axes → data → annotation, bars stagger 2–4 frames, direct-label,
  accent = the series that matters, source line bottom-left. Chart must work muted.
- Maps: world-atlas + topojson-client + d3-geo (no plugins, no API keys).

