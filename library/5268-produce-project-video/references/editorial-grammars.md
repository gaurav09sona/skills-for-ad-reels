# Editorial grammars

Per-grammar storyboard and pacing guidance. `story.style` picks the grammar;
this file says what each one costs, what it needs from the recording, and how
the pipeline builds it. Everything here is measured on this
project's own validation renders and its shipped promo, not borrowed from
editing lore.

Grammar is **proposed with a reason and chosen by the user** — never defaulted.

## recording-cut — the recording's own timeline owns the timebase

Straight cuts between moments of the recording, minimal designed frame.

- **Needs**: a recording whose moments already read at output scale; live
  interaction beats, not a completed-state tour (a hard lesson from a raw
  walkthrough recording: a finished-state tour produces a "museum tour" no
  cutting can fix).
- **Pacing**: set in/out points inside still holds or right as a render
  lands, never mid-scroll. The three-pass survey (1 frame/4–5 s → 1 fps
  → 2–4 fps) exists precisely to find those holds.
- **Freeze extensions** carry a short moment: `freeze_extension_s` becomes a
  physical held-last-frame tail at extraction, so a 0.8 s click can hold a
  3 s slot without a loop.
- **Cost**: cheapest grammar. `render-draft` produces exactly this shape.

## designed-scenes — a designed timeline owns the timebase

Footage appears inside composed frames: brand background, card, captions.

**No designed-scenes renderer exists yet**: `render-final` implements only
the hybrid grammar and *refuses* `story.style: designed-scenes` rather than
approximating it. The rules below are the contract that renderer must honour
when it lands — stated now because the hybrid renderer's footage cards
already follow them, and because they were paid for in validation lessons.

- **Needs**: brand tokens (colours, radii, and pinned typography) and copy
  that passes the claims rule.
- **Footage placement**: the card takes the *footage* aspect and is inset
  into the output frame. Never recrop a 16:9 recording into 4:5 — at feed
  scale the recrop throws away exactly the UI the story is about (a measured
  lesson, not a taste call). This is how the hybrid renderer computes its
  cards today.
- **Punch-ins are a grammar element, not decoration**: at ~400 px only
  caption pills and large gauges read. Per-beat region zooms are required
  for social outputs; the drift zoom the hybrid renderer applies is the
  floor, not the ceiling. **Not yet automated** — punch-ins are composed by
  hand; no script produces them, and claiming otherwise would be false.
- **Masks** are part of the design here: privacy regions ride inside the
  footage card in normalised coordinates, so they survive any output
  geometry (EDL `clips[].masks`).

## hybrid — narration owns the timebase, designed bookends wrap footage

What the shipped Route promo is, and the grammar `render-final` implements.

- **Order of operations**: script → narration audio → onsets → *then* clip
  slot durations. Footage is cut to fit the narration, not the other way
  round; expect the draft's in/out points to re-time once narration exists.
- **Bookends**: an opening card that states the promise and a closing card
  that repeats the product and its honest disclaimer. Route used 5 s and
  8 s against 57 s of footage. Durations and the closing line live in the
  EDL's `bookends` field — part of the reviewed edit plan, so the standard
  configuration renders with no flags; the closing line is chosen there
  (subject to the claims rule), never auto-picked by the renderer.
- **Drift zoom**: every footage card gets the fixed slow zoom — scale 1.0 →
  1.035 across the scene, power1.inOut — the standard hybrid treatment the
  shipped promos used to keep held frames alive. `render-final` applies it
  to the container footage and privacy masks share (so cover and content
  move together) and records it in `final-report.json` under
  `timeline.drift_zoom`.
- **Audio**: one music bed ducked around every narration segment. The duck
  shape that reproduced the shipped mix is lead-in 0.5 s, attack 0.2 s,
  release-lead 0.1 s, release 0.6 s, with an 0.8 s / 2.0 s edge fade — the
  defaults in `audio-plan.schema.json`.
- **Cost**: highest. It needs narration before the visual timeline can be
  finalised, so it pays the voice gate before the preview gate.

## Shared pacing facts (measured)

| Beat | Measured range | Source |
|---|---|---|
| Held "money shot" (dense UI, readable) | 4–6 s | both validation recordings |
| Rule-of-three montage beat | 3 s each | shipped Route promo |
| Longest earned hold (six-step audit trail) | 9.5 s + freeze | shipped Route promo |
| Short click/transition beat | 0.8–1.4 s + freeze to slot | shipped Route promo |
| Opening / closing card | 2.5 / 2.0 s draft, 5 / 8 s final | render-draft default, Route |

## Caption and narration language

A per-output manifest decision, always (a validation draft shipped English
captions over Chinese cards because the spec left language to UI inference). The EDL may carry per-language caption maps; the renderer
requires `--caption-lang` to choose and **errors rather than guessing**.
