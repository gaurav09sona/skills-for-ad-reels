# Image-to-Codex-Pet QA checklist

Do not accept the package until every section passes.

## Source fidelity

- Same species/body type as the primary reference.
- Same face, hairstyle/anatomy, silhouette, proportions, and dominant palette.
- Same outfit, markings, material treatment, and signature props.
- Same art style and line/rendering language.
- No unrequested identity changes between rows.

## Geometry

- Atlas is exactly `1536x1872`.
- Grid is 8 × 9, with `192x208` cells.
- Used cells contain visible sprite pixels.
- Unused trailing cells are fully transparent.
- No sprite crosses cell boundaries.
- No labels, borders, guide marks, gutters, or extra frames.

## Transparency and cleanliness

- Final background is transparent.
- No chroma fringe or colored halo.
- No white/black rectangle around frames.
- No detached speckles or fragments.
- No floor/contact/drop shadows, glow, blur, or translucent scenery.

## Motion semantics

- `idle` is subtle but visibly animated.
- `running-right` faces and travels right.
- `running-left` faces and travels left.
- `waving` clearly raises and returns a limb.
- `jumping` shows a complete vertical cycle.
- `failed` reads as failure or deflation without floating symbols.
- `waiting` reads as asking for input or approval.
- `running` reads as active work/focused processing, not jogging.
- `review` reads as inspection or consideration.

## Motion quality

- No unintended size popping or baseline jumping.
- No reversed frame order.
- Directional gait alternates rather than freezing.
- No cropped anatomy at movement extremes.
- Each loop returns cleanly to its starting state.

## Package

- `pet.json` exists and parses.
- `id`, `displayName`, `description`, and `spritesheetPath` are valid strings.
- `spritesheetPath` resolves to an existing file inside the package.
- Package folder name and `id` match.
- Official `$hatch-pet` validation passes.
- Official visual QA passes.
- `scripts/verify_pet_package.py` exits with code 0.
