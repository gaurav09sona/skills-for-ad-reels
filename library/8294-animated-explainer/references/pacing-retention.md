# Pacing, retention, and collision audits

Run after the animation exists and before the mix. These audits catch what contact sheets cannot:
dead stretches, words on words, and payoffs that land before the narration earns them.

## Round 1 — structure

Check the whole film at a glance.

- First visual beat within 0.5 s.
- Hook opens a loop; the peak closes it. If the opening image is not reused at the peak, rewrite one.
- Every scene has a reason to exist. Remove any scene whose narration could play over the previous
  one without loss.
- No scene announces its own duration or summarizes itself.
- The ending holds at least 1.0 s after the last word.

## Round 2 — beat coverage

Build a timeline of visual beats from `EV` and the shot plan. Compare it to scene windows.

| Check | Pass | Fail action |
| --- | --- | --- |
| beat coverage | every scene has a beat after its 60% mark | add a turn, reveal, or reaction |
| dead zones | none longer than 4 s (target 2.5 s) | add a micro-beat or trim the hold |
| enumeration sync | item N enters within ±1.0 s of its name | move the entrance |
| payoff sync | verdict after the reasoning completes | delay the stamp/reveal |
| scene exits | occupants leave before a zone is reused | animate a real exit |
| transition density | varied, 2–4 types | replace repeats |

Run the bundled checker:

```bash
node scripts/audit_timeline.mjs film.config.json script/shotplan.json script/timings.json
```

It reports tiling errors, dead zones, scenes with no late beat, missing sync words, and word-budget
drift. Exit code 1 means a failure.

## Round 3 — collision audit

Nothing overlaps anything unless the overlap is the lesson: no text on text, no character head on a
title, no arrow through a label, no ambient character in a text band.

The composition exposes `window.auditBoxes(t)`. The auditor samples every 0.5 s:

```js
window.__overlapAudit(0.5)
```

Checks:

- text vs text: always a defect
- character vs text: defect unless the beat intends the interaction
- character vs character: allowed for contact, flag deep head overlap
- focal object vs text: defect
- boxes outside the safe area: warn, then fix

Deliberate overlaps are whitelisted per pair in the shot plan (`audit_allow: [["guide","title"]]`),
never disabled globally. 1 s sampling is too coarse: fast flights cross a headline between samples.

`scripts/overlap_audit.js` is injected into the page and returns violations with times, ids, and
penetration depth. Re-run after every fix; a fix can create the inverse collision.

## VO sync classification

Walk the narration sentence by sentence and tag every content phrase:

- `SYNCED` — the matching visual beat lands within ±1.0 s.
- `MISTIMED` — the visual exists but lands early or late.
- `WRONG-OBJECT` — a different object animates on the name.
- `DEAD` — no visual response at all.

Fix `MISTIMED` by moving the beat, not by retiming the VO. Fix `WRONG-OBJECT` by changing the
target. Fix `DEAD` by adding the smallest possible reaction, not a new scene.

## Freeze-frame review

For each scene, freeze at start + 0.2 s, midpoint, and the biggest beat. Check:

- text fits inside its surface with 8 px padding
- no clipped character, no prop cut by the frame edge
- the focal point is unambiguous
- the palette matches the plan
- nothing important sits under the player chrome

Use `?t=` on the preview or call `seek(t)` directly. Review stills and a 5 s moving clip; stills hide
timing bugs.

## Fix order

1. Structural dead zones.
2. Wrong-object sync.
3. Collisions.
4. Timing nudges under 0.5 s.
5. Cosmetic spacing.

Never "fix" a collision by dimming the text or shrinking it below readability. Move the prop or the
camera.

## Pass criteria

Ship only when all are true:

- zero non-whitelisted collisions at 0.5 s sampling
- no dead zone over 4 s
- every scene has a late beat
- every content phrase classified, with no `DEAD` or `WRONG-OBJECT`
- first beat within 0.5 s
- final hold at least 1.0 s after speech ends
