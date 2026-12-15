# Style Guide
## Visual thesis
Pair the exact photograph uploaded by the user with a newly generated flat-design editorial illustration of its distilled visual evidence. The lower panel must deconstruct and reinterpret relationships from the upper image through simplified geometric shapes, flat color blocks, and clean silhouettes. It must read as an editorial illustration — recognizable but simplified — not as a style-converted photograph or a purely abstract composition. Selected bundled lower panels determine only the reconstruction's visual grammar.
## Layout
- Always use an upper/lower composition for every source orientation.
- Preserve the photograph at its exact native pixel width, height, orientation, and RGB values. Do not resample it.
- Give the lower illustrative field 1.10–1.60 times the photograph's height.
- Use illustrative-only output only when explicitly requested.
- Keep divisions straight and unornamented.
- Build one coherent flat-design illustration rather than a miniature scene or a scattered set of marks. Use measured displacement, compression, separation, overlap, and rescaling to clarify source relationships, with generous poetic negative space around the illustration.
- Make the complete illustration fill approximately 45–75% of the lower panel's width and 30–50% of its height, leaving 35–55% visually empty. Scale it as one group without altering internal relationships.
- Use the selected references to choose illustration scale, position, and distribution. Keep generous poetic negative space, but do not reduce the illustration to a tiny centered diagram.
- Avoid borders, shadows, cards, frames, collage effects, and decorative corner filling.
## Source-to-reconstruction mapping
- Deconstruct the photograph's dominant masses, axes, boundaries, counts, intervals, gaps, directions, overlaps, depth, color roles, asymmetry, and meaningful voids before selecting shapes.
- Preserve relational invariants rather than exact coordinates: dominance, directional flow, left/right and above/below order, count groups, clustering, intervals, overlap, and depth hierarchy.
- Abstract and distill each retained fact into simplified geometric shapes, flat color blocks, or clean silhouettes.
- Reconstruct those shapes into a new flat-design illustration. Permit deliberate displacement or scale change when it improves clarity, but never rearrange arbitrarily.
- Mass or field -> one flat color block or quiet plane.
- Compact object -> dot, circle, simplified silhouette, or small geometric shape.
- Horizon or boundary -> one thin line or flat color band.
- Direction or motion -> taper, streak, aligned bars, or directional sequence.
- Repeated objects -> repeated modules with source spacing and scale hierarchy.
- Radial structure -> partial arc plus selected spokes and nodes.
- Enclosure or occlusion -> nested or overlapping shapes without completing hidden content.
- Reflection or shadow -> shortened, lighter echo aligned to its source.
- Architecture -> rectangles, blocks, or simplified geometric forms.
- Trees or foliage -> rounded organic masses in flat color.
- Figures -> simplified silhouettes in flat color.
- Close portrait -> reduced field-and-feature topology that preserves source-relative placement and asymmetry without reconstructing identity-sensitive detail.
- Framing architecture or landscape -> simplified edge masses that remain in their source-relative positions and preserve left-right weight.
Use one primary illustration family and at most two supporting families. Preserve source asymmetry and irregular spacing.
Do not redraw, miniaturize, vectorize, filter, or style-convert the photographed scene as a photorealistic copy. A valid panel is a new flat-design illustration whose source can be explained through retained relationships, not through copied object outlines or scene geometry. The result must remain recognizable as a stylized version of the source scene.
## Reference style transfer boundary
- Lock the current user-uploaded photograph path before selecting references.
- Pass that user upload and 3–4 selected references together to the image tool.
- Label the user upload as content evidence only and bundled references as lower-panel style evidence only.
- Borrow the references' flat-design illustration vocabulary, flat mark character, scale variation, editorial balance, muted palette behavior, and atmospheric emptiness.
- Never borrow their photographed subjects, exact arrangements, or photo grading.
- Never use a bundled reference, earlier upload, previous composite, screenshot, or generated image as the upper photograph.
- Never style, redraw, or regenerate the current user-uploaded photograph.
## Surface mode
Use **CLEAN only**.
- Preserve `USER_PHOTO` exposure, white balance, saturation, black level, highlight brightness, local contrast, sharpness, detail, and noise profile.
- Add no film grain, paper grain, sensor noise, haze, bloom, vignette, faded blacks, color cast, softened highlights, or global grading.
- Use one perfectly uniform, uninterrupted warm neutral-ivory lower field near `#F5F0E8`. The center, edges, corners, and text area must share the same background color.
- Render clean matte flat fills with controlled but subtly organic contours when structurally appropriate. Each shape is a single solid color — no gradients within individual shapes.
- Generate the illustrative panel as a temporary local asset, then run `scripts/finalize_artwork.py` to compose and verify the only deliverable file. Never return or display the temporary panel.
## Color
- Extract 4–6 color roles from the photograph.
- Mute and warm-shift the palette: source greens become sage/olive; source blues become slate; source reds become terracotta; neutrals warm to cream.
- Preserve source saturation and luminance relationships in relative terms, but allow emotional reinterpretation of hue.
- Use 2–3 restrained accent roles when the source genuinely contains them; keep their approximate dominance subordinate to the primary structure.
- Allow a small saturated accent only when present in the source.
- Keep a monochrome or narrowly colored source correspondingly restrained; never add variety merely to make the illustration colorful.
- Use neutral ivory near `#F5F0E8`; do not warm it into aged paper.
## Mark-making
- Prefer clean matte flat fills, simplified geometric shapes, flat color blocks, and thin lines.
- Use flat silhouettes and simplified organic masses for figures, trees, and architecture.
- Use soft blur or translucent streaks only when the source itself contains blur, rain, glow, or defocus.
- Avoid thick paint, watercolor blooms, torn paper, tape, embossing, stains, 3D depth, gradients within shapes, and photorealistic shading.
- Each shape should read as a deliberate design choice, not as a degraded photograph.
## Photographic treatment
Never send the photographic panel through generative editing. Pass the locked current user-upload path as the first argument to `finalize_artwork.py` and preserve its exact native dimensions and pixels. Do not substitute, resize, crop, resample, or alter it.
## Typography
- Treat the title and subtitle as required parts of the completed lower-panel composition, not optional metadata.
- Place the **serif title** centered at the bottom of the lower panel, in an elegant serif typeface (Georgia or similar). Title Case, 2–6 words, poetic and evocative (e.g., "Cross at the Snowline", "Golden Peak Above the Town").
- Place the **italic serif subtitle** centered below the title, in the same typeface but italic. Lowercase, 2–5 comma-separated descriptive tags (e.g., "chapel opening to winter", "rooftops, snow mountain, morning light").
- Add both text items only through deterministic finalization. Add no camera data, coordinates, captions, place names, signatures, color swatches, `NO.`, dates, `FRAME`, `STUDY`, or extra metadata.
- The title and subtitle create tension between poetic title and clinical inventory — the subtitle's comma-separated descriptors function as both literal description and haiku-like compression of scene elements.
## Quality checklist
- Every major illustrative shape maps to an observable source fact.
- The complete reconstructed illustration occupies 45–75% of lower-panel width and 30–50% of its height; its internal scale hierarchy and relationships remain unchanged.
- Visual empty space occupies approximately 35–55% without scattering shapes merely to fill the panel.
- The illustration is recognizable as a stylized version of the source scene, not abstract marks or a photographic filter.
- The palette comes from the source and retains its relative luminance relationships, muted and warm-shifted.
- Distinct accent colors encode different source facts rather than decorating repeated versions of the same shape.
- Required serif title and italic subtitle are centered at the bottom, exact and peripheral in position but readable.
- Side-by-side comparison shows no new grain, speckling, darkening, warming, graying, desaturation, softness, highlight loss, or compression in the photographic panel.
- CLEAN output uses one flat warm neutral-ivory field without gradients, lighting falloff, glow, shadow, bands, patches, seams, paper noise, stains, or mottling. Any visible or measurable empty-area background variation is a rejection.
- Surface style never overrides source structure.
## Reference selection
Read `structural-reference-index.md` and inspect 3–4 relevant images from all 9. Use their lower panels as explicit style references while keeping locked `USER_PHOTO` as the sole content source and final upper panel.
