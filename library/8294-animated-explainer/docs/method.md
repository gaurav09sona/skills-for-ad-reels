# The method

A human-readable version of the pipeline in `SKILL.md`. Use it to review what the agent should do,
or to run the process yourself.

## Pipeline

```text
topic
  -> 1 research + angle
  -> 2 script + beat sheet
  -> 3 shot plan + character/world spec          [approval]
  -> 4 narration + word timings                  [narration locked]
  -> 5 style anchor + assets + rigs              [spend approval]
  -> 6 timeline + preview player
  -> 7 pace, overlap, and sync audits
  -> 8 music + SFX + mix
  -> 9 smoke test, render, QC
  -> 10 MP4 + HTML + report
```

## Phase 1 — research and angle

Pick a question with a surprising, true answer. Build a claim ledger with two sources per fact. The
angle is a promise: the film must answer the question it opens.

Output: `research/claims.md`, three candidate angles if the user has no topic.

## Phase 2 — script and beats

Write 150–180 words for 60 seconds, 260–310 for 100. One idea per sentence. Open on the surprise.
Close the loop at the peak. Read it aloud with a timer.

Output: `script/script.md` with the delivered narration, not a treatment.

## Phase 3 — shot plan and design spec

Every scene gets a start, end, visual, dominant color, layers, character action, camera, transition,
SFX, and sync words. Every scene tiles the duration exactly. The character sheet and style anchor are
specified but not generated.

This is the first hard gate. Present the package, list the risks, ask for changes. Do not generate
art.

## Phase 4 — narration lock

Generate the read. Measure it. Conform scenes to the read. Write word timings. If the read is wrong,
regenerate the affected audio before touching animation.

This is why the timeline does not drift: the audio is the clock, not an estimate.

## Phase 5 — art and assets

Generate one anchor frame, review it, then generate every plate, character, and prop against it.
Cut out sprites with the chroma tool, inspect each one, rig the joints. Approve the batch.

This is the spend gate. Quote the cost first.

## Phase 6 — animation

Build the timeline as a pure function of time. Use the motion library. Keep three depth layers,
rigged parts, seeded particles, and a camera with a reason to move.

You get a seekable HTML preview and a half-resolution animatic before the final render.

## Phase 7 — audits

Three passes:

1. Structure — hook, loop, scene necessity, ending.
2. Coverage — late beats, dead zones, enumeration sync, payoff timing.
3. Collisions — 0.5 s sweep of text vs character vs focal objects.

Fix structural problems first, then sync, then collisions, then small timing.

## Phase 8 — mix

Music bed, ducked under speech. SFX one per meaningful action. Stems exported. −14 LUFS integrated,
−1 dBTP true peak.

## Phase 9 — render and QC

Smoke test 3–6 seconds. Then full 1920×1080 at 60 fps, CRF 17, yuv420p, faststart. Contact sheets
across the whole film, three preview clips, frame-count check, seek-consistency check.

## Phase 10 — delivery

Ship the MP4 and the HTML master, plus the project, manifest, claim ledger, timings, prompts, costs,
audits, and a report that separates verified from assumed.

## Quality bar

A finished film should pass all of these:

- The first 4 seconds make you ask a question.
- Every scene changes what you know or feel.
- The characters act; the camera has intent.
- Nothing overlaps by accident.
- Every fact has a source.
- The ending pays off the opening.
- The export is technically clean.

## Time and cost

A 60-second film with 6–8 scenes is roughly:

| Stage | Working time | Paid calls |
| --- | --- | --- |
| research + script | 30–60 min | none |
| narration | 10–20 min | 1 TTS take |
| art | 1–2 h | 10–25 images |
| animation | 2–5 h | none |
| audits | 30–60 min | none |
| mix + render | 30–90 min | none |

The estimate is for planning, not a promise. Report the actual numbers in the delivery report.
