# Director's craft card (read in director, build and QA phases)

Short on purpose. Each rule here wins over older or longer wording elsewhere.

## 1. One idea flows through every cut
- Each scene ends on an object that becomes the next scene: a bar shrinks into a dash, then a logo, and a blob grows into the next background.
- Use a ring, circle or dither wipe as the cut, not a fade to nothing.
- Plan the hand-off object for every cut in the storyboard. A cut with no hand-off needs a reason.
- Seams at 30 fps: a scene change overlaps 4–8 frames, a transition runs 8–14 frames (`director/rhythm-cutting.md` §1.4).

## 2. Nothing sits still for more than 0.5 s
- Something small always moves: a blinking glyph, a glitch bar, a light flicker, a slow drift.
- This replaces any older 2 s or 3 s rule (`director/rhythm-cutting.md` §1.3 is the floor for new elements). The 2 s logo lockup hold keeps a slow light or background drift.
- On UI and text, a slow push counts as motion. Drift 2–3 % per hold. Big camera moves sit between lines, never during one.
- Check: run a per-frame diff map. If it shows a flat run over 0.5 s, the shot fails.
- The close counts too: the last 0.5 s keeps a slow drift or light move (11 of 15 clips ended frozen). `scripts/render-check.sh` warns on a flat close.
- Headline roll: the old line leaves before the new line enters, never both on screen in the same place (2 clips collided).
- Frame 0 teases the conflict and never shows the payoff state or the finished answer layout (`director/strategy.md` §1.6). `scripts/render-check.sh` fails a frame 0 that is a later picture.
- A label stays as long as the bar or object it names. Mark it `data-label-for="<object id>"` (`scripts/lint-frames.mjs` R13 fails a label that leaves first).
- The last headline stack is fully in 1.2 s or more before the end (R14).
- Text under 40 px at 1080 fails clip QA on a phone. Required labels and source chips carry `data-qa="label"`, stay at 24 px or more and keep 4.5:1 contrast (`scripts/lint-frames.mjs` R12 warns).
- Render again after any page edit. Pass the page to `scripts/render-check.sh <mp4> "" <page.html>` to warn on a stale mp4.

## 3. Text lands with the voice
- Snap whole words or VO chunks at their word times. Do not type grapheme by grapheme.
- The newest chunk takes the accent colour. Older words turn neutral when the next chunk lands.

## 4. Light is punctuation
- Short white flashes and light/dark frame swaps mark big cuts. They are allowed, but only on a beat.
- Set flash brightness from the reference or the beat's weight. Never use full white on every cut.

## 5. Camera: push, hold, cut
- Push in, hold the close-up for at least the read time in §6, then cut on the beat.
- When a reference exists, measure its ease and its scale curve. Do not guess them.

## 6. Numbers come from measurement
- Get headline size, positions, parallax speed per layer and timing from the reference. Measure 6–8 stills.
- If there is no reference, start from the table below and write each value in the spec before the build starts.
- A brief or taste profile value beats this table. Never leave a value as "feels right".

| Item | Start value | Check |
|---|---|---|
| Headline, 1080 wide | 84–120 px | `lint-text` box, eye |
| Caption, 1080 wide | 44–56 px, never under 40 px | Eye on a still |
| Other text, 1080 wide | Never under 40 px. Product UI marked `data-qa="ui"` is exempt | `scripts/lint-frames.mjs` R9 (Pro) |
| Number tag on a bar or point, 1080 wide | 40 px or more; 56 px or more when the voice says the number | `scripts/lint-frames.mjs` R9 (Pro) |
| Stacked Thai display lines | Row pitch ≥ 1.25x the type size (line-height 1.3 or more) | `scripts/lint-frames.mjs` R15 (Pro) |
| Loudness, full mix | −14 LUFS ±1, peak ≤ −1 dBTP; normalize the whole mix, a supplied voice included | `scripts/verify.sh`, `scripts/render-check.sh` |
| Caption lines | 2 at most, each ≤ 68 % of the width | Eye on a still |
| Thai read time | One caption line ≥ 1.2 s. One sentence card ≥ 1.7 s | Word map, `scripts/lint-frames.mjs` R10 (Pro) |
| English read time | words × 0.36 s + 0.5 s | Word map |
| Shot length, short film | 2–4 s. Over 5 s only for a planned beat | `motion-stats.sh` cuts (Pro) |
| Beat rhythm | Element lands, hold 15–20 frames, build on | Frame sheet |
| Entry move | 12–24 frames | Spec |
| Stagger | 3–6 frames in a group. Letters 0.03 s, lines 0.05 s, cards 0.1 s | Spec |
| Camera or object travel | 0.5 s + 1.6 ms per px, clamped to 0.9–3 s | Spec |
| Tour push-in | 8–15 % scale, one zoom per beat | Spec |
| Ease | Ease-in-out. Linear only for loops and tickers | `grep` the code |
| A part landing | Spring, damping 14, stiffness 120 for a large control | Spec |
| End logo | Hold ≥ 2 s | Frame sheet |

Worked beat, no reference, 9:16 Thai: a 3 s shot. The headline is 96 px. It enters over 18 frames with ease-in-out, 4 frames apart per line. It holds 18 frames. The caption is 48 px and stays 1.2 s or more.
- Change a size only when a measurement shows a gap over 10 %.

## 7. Restraint
- Use one light ground, one accent, black text and one type family.
- Count them. A second accent or second type family fails unless the brief names it.
- Add an effect only when it does a job (hand-off, punctuation, emphasis).

## 8. The world must make sense
- Every body rests on a support. No mesh passes through another mesh.
- Props stay in frame unless they are cropped on purpose.
- For 3D: build the set from a side view first, then place the camera.

## 9. QA asks two questions, separately
1. Does it match the reference or the spec?
2. Does it make physical and visual sense on its own? Answer yes or no per item: every body rests on a support, every move has a cause, no text is covered, and one element leads each frame.
- Video-model QA is good at timing and missing beats. Verify every pixel, size or colour claim on a still strip before you change code.

## 10. Who does what
- The director writes a numeric spec: what, where, when, how big, and which hand-off.
- A cheaper worker codes it and loops still-vs-reference checks, at most 3 rounds per item.
- The worker reports in numbers and words. The director opens one image only for a taste call.

## Rebuild or study of a reference
- Study at full frame rate: per-frame diff map, 8 consecutive frames where the map shows small changes, and agy on a 5× slowed clip.
- Do not study from 2 fps contact sheets alone.
