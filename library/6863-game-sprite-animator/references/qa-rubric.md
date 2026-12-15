# Sprite QA Rubric

Blocking failures:

- Atlas dimensions do not match `sprite_request.json`.
- Used cells are empty or nearly opaque with an unremoved background.
- Unused cells contain non-transparent pixels.
- A row has fewer frames than requested.
- A row copies visible layout guide marks, labels, boxes, frame numbers, or guide colors.
- Asset identity changes across rows: different proportions, face/design, palette, markings, equipment, props, or silhouette.
- Poses overlap neighboring slots, are clipped, or contain detached fragments.
- Chroma-key-adjacent pixels remain in non-transparent sprite areas.

Warnings requiring visual review:

- Equal-slot extraction was used instead of component extraction.
- A frame has unusually small/large non-transparent area compared with the row median.
- Non-transparent pixels touch the cell edge.
- Mirrored rows may invert asymmetric marks, handed equipment, readable logos, lighting, or gameplay semantics.

Acceptance requires both deterministic JSON checks and human visual inspection of `qa/contact-sheet.png` and `qa/videos/`.
