# AI Human Footage And Lip-Sync QC

Use this workflow for generated presenters, reference-to-video shots, avatars, lip-sync replacements, and any synthetic close-up used in an ad.

## Acceptance Principle

Judge picture and audio separately. A generated clip can contain usable speech but unusable facial motion. Do not keep every paid second merely because the transcript is correct.

Accept a visible speaking interval only when all sampled frames preserve:

- stable identity, head shape, jaw, teeth, eyes, ears, neck, and hands;
- plausible mouth opening and closure for the spoken energy;
- consistent lighting, skin texture, clothing, and background geometry;
- no sudden age, expression, focal-length, or body-proportion drift;
- no frame-to-frame flicker that becomes obvious during playback.

## Dense Review

An overall contact sheet is insufficient for a close-up. Sample the entire visible speaking interval at 4-8 fps and inspect it directly:

```powershell
python scripts/qc_render.py render.mov --output-dir work/qc `
  --sample-times 1,8.5,12,20,29 `
  --dense-range 8.5:11.5:8
```

Use 8-12 fps for very short phonemes, fast facial motion, or a suspected transition failure. Keep each dense range narrow enough that individual faces remain readable.

If `qc_report.json` marks a dense sheet as `insufficient-density`, split the range and run it again. Do not approve a speaking close-up from a sheet whose requested density was reduced by `--dense-max-frames`.

Also:

1. Transcribe the generated audio.
2. Detect initial silence and phrase pauses.
3. Map first phoneme, pauses, and phrase endings to timeline frames.
4. Compare those events with visible mouth movement before approving lip sync.

## Editorial Fallback Ladder

Use the least invasive option that removes every bad frame:

1. Keep the full generated shot only when dense QC passes.
2. Keep a shorter natural phrase or lead-in and cut before identity or mouth drift begins.
3. Continue the native generated audio over relevant product B-roll with a J-cut or L-cut.
4. Use the generated close-up as a silent reaction, ending exactly before the first phoneme, then let the voice enter on the product cut.
5. Regenerate only after recording the exact failure, accepted reference frame, desired expression, framing, dialogue, and maximum duration.

Never freeze a face while its speech continues. Never time-stretch generated picture and native audio independently while the mouth is visible.

## Product B-Roll Cutaways

Cut away to footage that proves the words rather than generic decoration:

- product input while the voice describes the starting point;
- generated variants while compatibility or automation is explained;
- real controls during workflow claims;
- results, review, publish, and shop screens during the payoff.

Prefer a clean cut on a phoneme onset, musical transient, gesture, or visual match. Preserve the native dialogue continuously underneath.

## Captions And UI

- Keep captions exact, short, and timed to intelligible phrases.
- Use a face-safe region only while the presenter is visible.
- Remove captions when they cover product controls, prices, generated images, or built-in page copy.
- Do not compensate for unclear speech with oversized subtitles. Fix or replace the audio.

## Resolve Timeline Pattern

Keep the revision editable:

- V1: original story, accepted generated-human segment, and product B-roll;
- V2: captions used only where they do not obscure proof;
- A1: music stem, disabled for render parity;
- A2: generated plus original dialogue stem, disabled;
- A3: CTA voice stem, disabled;
- A4: sound-design stem, disabled;
- A5: approved final mix, enabled.

Duplicate the approved timeline, clear only replaced tracks, name the new revision, add editorial markers, render from Resolve, and export a `.drp` backup.

## Cost-Controlled Regeneration

- Start with one reference and one 720p generation when platform requirements allow.
- Inspect the result before requesting another paid generation.
- Report the actual provider, model, duration, resolution, job ID, and cost.
- If the requested model name is unavailable, state the exact model used instead of implying equivalence.
