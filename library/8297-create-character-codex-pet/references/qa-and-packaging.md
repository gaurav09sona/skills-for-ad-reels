# QA and Packaging Guide

## Review Order

Review from the user's experience outward:

1. Default-size readability.
2. Character identity and expression.
3. Apparent scale against the approved standing sprite.
4. Baseline stability.
5. Motion meaning and cuteness.
6. Cursor-direction semantics.
7. Extraction cleanliness.
8. File format and package integrity.

Do not let a structurally valid atlas override an obvious visual defect.

## Required Visual Artifacts

Create:

- A contact sheet containing every used frame.
- A GIF or equivalent preview for every animated state.
- A labeled 16-direction sheet.
- A comparison of the approved standing sprite with the first frame of every state.
- A 100% and 50% size-check view.

Inspect them visually. Metrics cannot detect a wrong expression, flipped eyepatch, unclear foot gesture, or a pose that is technically stable but unattractive.

Generate animated previews from the final despilled spritesheet or final accepted frames, not from an earlier extraction intermediate.

## Metrics

Run:

```bash
python3 scripts/inspect_sprite_frames.py /path/to/frames --json-out /path/to/frame-metrics.json
```

The script requires Pillow. If the default Python lacks Pillow, use the bundled workspace Python runtime rather than installing a project dependency solely for this check.

The frames root should contain one directory per state and numbered PNG files inside each directory.

The script reports:

- Dimensions.
- Visible alpha bounding box.
- Strong-alpha bounding box and pixel area.
- Foot baseline.
- Transparent pixels with nonzero RGB residue.
- Per-state baseline and apparent-area variation.
- Approximate comparison with `idle/00.png`.

Interpretation:

- Any wrong cell dimensions are an error.
- Any RGB residue under alpha=0 should be cleaned before packaging.
- Planted-state baseline variation above one pixel is a warning that requires visual review.
- A strong-alpha scale estimate noticeably below the idle reference supports a shrinking diagnosis.
- Raw area changes can be caused by moving arms, hair, or coat tails. Confirm using head and torso landmarks.

## State-Specific Acceptance

### Expressions

- The default expression is neutral or gently cheerful unless the requested character concept requires another baseline.
- The expression set varies meaningfully across states, using appropriate changes such as blinking, smiling, surprise, concern, or thoughtfulness.
- The Pet is not locked to one irritated, sad, or tired expression throughout unrelated states.
- Expression changes support the motion and do not become random frame-to-frame flicker.

### Idle

- No whole-body vertical bob.
- No scale pulsing.
- A blink or subtle face change is enough.

### Hover

- Same head and torso scale as idle.
- Same planted foot baseline as idle.
- Both feet and the torso remain planted unless the user explicitly requests another behavior.
- The response uses a clear hand, face, eyelid, or small head gesture.
- No stepping, foot sliding, alternating foot length, jumping, whole-character scaling, or whole-body vertical bobbing.
- The motion reads immediately as a cute acknowledgement of the cursor.

### Wave, Wait, and Review

- Same head and torso scale as idle.
- Same planted foot baseline.
- Motion has an obvious readable intent.
- No mysterious foot sliding, alternating foot length, or disconnected gesture.

### Jump

- Same anatomical scale as idle.
- Smooth vertical trajectory.
- Smaller visible height only when knees are physically tucked.
- No frame-to-frame scale pulsing.
- Exact return to the standing baseline.

### Locomotion

- Direction is immediately understandable.
- Limb motion does not cause the whole body to pulse in size.
- Vertical body movement is deliberate and minimal.
- Side-specific identity cues remain correct.

### Failure or Crouch

- Shorter silhouette comes from posture.
- Head and outline scale remain consistent.
- The expression is readable at small size.

### Cursor Look

- Degree order and cardinal semantics are correct.
- All views remain front-facing or slightly three-quarter.
- No unexplained rear view.
- The character remains the same size and at the same baseline.

## Repair Strategy

- Repair the smallest affected unit: one cell or one row.
- Regenerate a row when source poses touch or identity drifts.
- Re-extract when chroma residue or neighboring fragments are the problem.
- Apply a uniform row-level scale correction only when the entire row is consistently wrong.
- Preserve the row's internal translation trajectory when applying a uniform correction.
- Never correct a small jump row by stretching individual frames independently.
- Rebuild previews and rerun metrics after every repair.
- Rebuild GIF previews from the final despilled spritesheet when an earlier source introduces chroma-colored edge pixels.
- Confirm that unaffected cells did not change.

## Format Checks

For the reference v2 format, verify:

- 8 columns × 11 rows.
- 192×208 pixels per cell.
- 1536×2288 pixels for the atlas.
- 16 look directions in rows 9 and 10.
- `spriteVersionNumber` is 2.

Treat these numbers as reference values. Prefer current local helpers and validators if the format has changed.

Also verify:

- Expected frame counts.
- Valid metadata and sprite path.
- No validation warnings or errors.
- Fully transparent pixel RGB is zero.
- WebP/PNG conversion has not introduced fringes.

## GIF Preview Checks

- Generate GIF previews from the final despilled spritesheet or final accepted frames.
- GIF transparency is binary. Resolve semi-transparent edge pixels to transparent or opaque before palette quantization so a chroma-key matte does not become visible noise.
- Do not use green, cyan, or another key color as a visible edge matte.
- Inspect every animated frame on both a light neutral background and a dark neutral background at the intended display size.
- Reject unexpected green or cyan opaque pixels around the silhouette, including isolated one-pixel specks.
- Preserve the intended dimensions, frame count, frame durations, loop behavior, and transparent index when rebuilding a preview.
- If a fringe remains, rebuild from the final despilled source and adjust edge thresholding or palette conversion. Do not repaint the character to hide the artifact.

## Optional Packaging and Installation

- Create a distribution archive only when the user requests packaging or the requested delivery target requires one.
- Do not create a per-Pet README, package directory, or repository packaging layout unless the user requests it or the delivery target requires it.
- When an archive is required, include the required metadata and spritesheet. Add a short README only when requested or required by the delivery target.
- Test archive listing and extraction before delivery when an archive is created.
- Compare the delivered file hash with the installed file hash when installation is requested.
- Do not install before the default standing sprite is approved.
- Do not install unless the user requested installation.

For third-party characters:

- Label the Pet as unofficial fan-made work.
- Record the references and generation/editing provenance.
- Do not bundle official source images.
- Avoid presenting the package as official or endorsed.
- Check the current rights holder's derivative-work and distribution terms before public release.
- Distinguish personal use from redistribution; a successful local install does not imply redistribution permission.
