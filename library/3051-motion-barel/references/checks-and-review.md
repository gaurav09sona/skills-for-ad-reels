# Checks and review

Three levels, in order. No final render until level 1 shows zero errors.

## Level 1. HyperFrames technical checks (blocking)

1. `node <product-launch-video>/scripts/transitions.mjs verify --storyboard ./STORYBOARD.md --index ./index.html`: every transition verified.
2. `npx -y hyperframes@0.8.143 lint`: **0 errors**. The `id_requires_css_escape` and `composition_file_too_large` warnings are tolerated.
3. `npx -y hyperframes@0.8.143 check`: **0 errors**, WCAG AA contrast on every piece of text. Known failures and fixes:
   - `content_overlap` on double-sided cards or intentional watermarks: `data-layout-ignore` on the decorative element;
   - overlap between a photo label and a UI that slides in front of it: fade the label out first;
   - contrast measured halfway through a transition between a light and a dark background: turn that transition into a hard cut (`cut`).
4. `npx -y hyperframes@0.8.143 snapshot --at <timestamps> --describe false`: two frames per shot (at 30% and 75% of its length) and around every cut (-0.1 s, +0.2 s). Go through every contact sheet `snapshots/contact-sheet-*.jpg`: nothing spills over, text is readable, timelines and shared elements match from one shot to the next.
5. After the render: `python -I scripts/detecte_sauts.py renders/video.mp4 --fps 30` (single-frame jumps and flashes), and a loudness measurement.

## Level 2. Four-angle review (method proven in production)

The **image** and **pacing** angles are now covered by the built-in experts (`expert-review.md`); the **accuracy** and **language** angles stay here and are added on top of the expert review.

One reviewer per angle, each backing every finding with evidence (shot and timestamp, frame, measurement), a severity and a precise fix; each finding is then checked by a second agent that tries to disprove it (on a software launch video, two findings out of about twenty turned out to be wrong).

| Angle | Questions |
|---|---|
| Image | Readability at 360 px wide, double exposure at transitions (incoming content starts when the crossfade is almost done), containers left visible, clipped elements, continuity |
| Accuracy | Every sentence and every title checked against the source and against the frame at the same moment; claims broader than the product; unsourced countries, clients, figures |
| Language | Proofreading of all on-screen copy in the user's language: spelling, grammar, punctuation, consistent terminology; no on-screen repetition of what the voice says at the same moment; no em dash. For French copy: accents, typographic apostrophe, non-breaking space before ":", "sans que" without "ne" |
| Pacing | Hook in under 3 s, reading time (short label 0.8 s once settled, sentence 0.3 s per word), breathing room, variety of transitions (`scripts/variety_audit.py`), music and voice not masking each other |

Proofreading is done by agents; its findings are presented to the user at the next stop, with the proposed fixes. An unsourced fact is always escalated, even when the user has asked the skill to carry on.

## Level 3. Critique scored out of 10 (from claude-motion-design)

Score each criterion out of 10, with a one-sentence justification; fix any criterion under 7 before delivering. Detailed grid in `cinema-techniques.md`.

| Criterion | What we look at |
|---|---|
| Hook | The first 2 seconds make you want to keep watching |
| Clarity of message | The single message from the brief comes across, even with the sound off |
| Specificity | The video could not belong to anyone else (source rule) |
| Pacing | Build-up, breathing room, no shot that drags on |
| Motion quality | Springs, motion blur, no jumps, no "everything appears, then freezes" |
| Sound | Intelligible voice, music at the right level, subtle sound effects |
| Brand | Colors, fonts and logo match `BRAND.md` |
| Ending | Clear sign-off, call to action, last frame held |

## Afterwards

- Every fix is made shot by shot (by shot number); then rerun only assembly, checks and render.
- Write down what got stuck and how it was fixed (project notes or Claude Code memory).
