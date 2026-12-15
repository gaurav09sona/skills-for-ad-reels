# /polish

Use when: the user wants an existing video or UMD project made better **without changing its identity**. A finished video file with no UMD project is fine: use file-level evidence and the `edit` route.

## Steps (videos and UMD projects)
1. **Report first.** Run [/report-slop](report-slop.md) into `evidence/before`. Keep the original untouched. **A report with no findings is not a clean film:** without project records most checks cannot run, so open a 24-frame sheet and write your own ranked list (ground changes, repeated layouts, empty frames on a beat, cut-off text, smallest text as a share of frame height, how long the last line holds).
2. **Confirm what must not change:** the claim, brand, palette, type voice, music. If a fix needs a new direction, stop and ask. Using more of the brand's own sourced colours, and new joins or layouts for the same words, is inside the identity; say that you did it.
3. **Fix from the top**, by cause, severity 4 down. One cause per change; small scoped edits.
   - Tier 0 first (clipping, collisions, determinism, delivery contract).
   - Then the cheap-motion tells: linear or default curves, everything entering at once, dead air, identical transitions, cutting on every beat, banding, loudness.
   - Then composition and rhythm: a focal point per shot, a ground plan and dense/empty rhythm ([craft devices](../references/craft-devices.md)), varied shot length, a designed hold, a handoff between flat and 3D where depth would help ([editing](../references/editing.md), [composition](../references/composition.md)).
4. **Render to a new path** each time. Never overwrite the last good file or re-encode in place.
5. **Re-measure the delivered file:** `node tools/report.mjs <new file> --out evidence/after` plus `tools/deliver-check.mjs`. Compare before and after by finding id and frame.
6. **Cap repairs at two attempts per finding.** After two, report the finding and ask.
7. **Open the images and listen** where audio changed. Anything not verified is `unverified`.

## Footage-only polish (no project)
Trim heads and tails, even out levels and colour, reframe into the safe area, add captions if speech carries meaning, fix loudness, add one considered transition type instead of many, and keep the original pace unless it is the problem. Use [edit](../routes/edit.md).

## Non-video sources (PPTX, PDF, images, documents)
`node tools/ingest.mjs <file> --out ingest` turns the source into numbered images, text and notes (and a deck's theme). These steps **replace** the ones above, since the report reads only video:
1. **Audit the source** per slide or image: words per slide, one focal point, contrast of the deck's own colour pairs (`tools/contrast.mjs`), consistency of fonts and colours, off-brand colours against `brand.json` when one exists, rhythm from slide to slide. Open the rendered images; findings cite the item id.
2. **Produce the polished motion version**, faithful to the source: **same order, same wording, same identity**; raise craft only (type, depth, joins that carry something, timing from reading floors: `node tools/plan-time.mjs --from ingest/ingest.json --seconds <n>`, where an unstated length is the reading time plus the joins; say what you chose). It never edits or overwrites the source file, and it does not re-order or cut (that is [reanimate](reanimate.md)).
3. **An unstyled default template is not an identity.** If the deck is plain Office styling with no brand, keep its order, words and ground, choose type and spacing yourself, and say so. Placeholder text is kept as it is and reported.
4. Build and check the video with [create](create.md) steps 4 to 6.
5. Report: the ranked source findings, the evidence paths, and what you could not verify. If a deck did not render, ask for a PDF export.

## Final message
What changed (by finding), what did not and why, the before and after evidence paths, and what is still unverified. No rule ids.
