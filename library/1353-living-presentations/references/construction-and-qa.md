# Constructing and Certifying a Living Presentation

Read before producing or inspecting the actual file. Follow any active presentation authoring skill's supported destination and tool restrictions.

## Preflight the target and toolchain

Determine whether authoring and playback support: editable text, native shapes, SmartArt, native data charts, speaker notes, picture crops/fills, foreground cutouts, text-image masks, all five Merge Shapes operations, shape gradient/effect formatting, Morph, line-drawing reveals, entrance/emphasis/exit animations, trigger and timing behavior, motion paths, embedded media, 3D Models, Zoom/hyperlinks, font embedding and PPTX export. Distinguish:

- **Supported and testable:** implement using available tools, inspect results.
- **Visual equivalent:** create layered editable/static artwork with the same expressive intent and disclose differences.
- **Unsupported:** create a correct static fallback and an exact manual PowerPoint handoff, or seek another authorized authoring route.

Never write an animation into a storyboard and then claim the delivered PPTX actually animates. Do not use unverified raw PPTX package hacks.

## Implementation patterns

| Intent | Preferred construction approach | Verify |
| --- | --- | --- |
| Image in giant word | Picture-filled shape or word mask/intersect where supported, with native word retained if feasible | Sharp edges, readable meaning, text editability |
| Subject crossing title | Background media, text behind, separate clean cutout on top | Z-order, no halos, adequate contrast |
| Segmented landscape windows | Consistent picture crops in meaningful shaped masks | Geometry continuity, no distortion |
| Oversized spatial world | Master scene asset and coordinated per-slide crops | Camera logic, high-resolution seam |
| Spotlight inspection | Layered darkened background, shaped reveal, optional supported motion | Meaningful revealed content |
| Diagram emerging from scene | Persistent object anchors and verified native schematic | Accurate links, labels, assumptions |
| Dramatic data | Native chart/stat, accurate scale/units, optional controlled reveal | Quantitative truth and accessible annotations |

Use quality imagery for visual atmosphere; keep essential text, charts, tables and technical evidence native/editable. Preserve logos and user-supplied images without distortion. Rasterize artistic effects selectively rather than flattening entire slides. Where tool constraints forbid decorative native vector drawings, use image assets for decoration and reserve native objects for semantic text/data/diagrams.

## Editorial and stage constraints

- Respect exact slide count and requested contents, including cover count. Do not fabricate extra claims to fill slide real estate.
- Write slide text in direct language; one primary claim per slide. Put deep explanation in speaker notes when the audience should focus on a visual.
- Use readable fonts and contrast at presentation distance, not just at 100% desktop zoom. Avoid tiny white text on detailed images.
- Do not encode critical distinctions through colour alone. Allow high-contrast or reduced-motion viewing.
- For an academic/technical deck, preserve equations, units, citations, reference figures, numerical precision and declared assumptions. Mark conceptual images where they could be mistaken for evidence.
- Give external facts and images traceable attribution in slide notes or visible text where required.

## Four validation passes

**0. Visual proof:** inspect concept prototypes before construction, then compare representative final slide renders against the selected art direction. Record specific design discrepancies and corrections. Do not accept self-congratulatory prose as substitute for visible comparisons. Follow [Visual Proof](visual-proof.md).

**1. Still frames:** render every slide at final aspect ratio. Check crop, text fit, kerning, image fidelity, edge masks, foreground/background contrast, overlaps, unintended clipping, accurate chart axes and citation integrity. Inspect dense content at full resolution.

**2. Contact strip:** view all thumbnails together. Verify narrative arc, visual identity, varied pace, meaningful repeated motifs and consistent object IDs. Detect serially repeated templates and random aesthetic shifts. Inspect each intended panoramic seam.

**3. Playback:** in the actual intended viewer where available, verify triggers, build order, transition timing, Morph matching, object continuity, video/audio, hyperlinks, fonts and speaker notes. A static renderer cannot certify motion. State what playback environment was used, or clearly mark animations **not live-tested**.

For complex effects, verify the **outcome-first specification**: the viewer's intended perception, the chosen PowerPoint mechanism, whether it actually works, whether the static fallback reads clearly, and whether a simpler implementation would have been stronger. No penalty for deliberately omitting SmartArt, spotlight, Morph or other optional features.

Perform structural PPTX validation too: openability, embedded images, shape/text editability, missing font substitutions, accidental off-canvas data, chart labels, notes, sources, links and file size. Test static PDF/export when needed without mistaking it for the full animated experience.

## Scoring rubric — 100 points

Evaluate on observable evidence, not a claim that the design 'looks professional'.

| Dimension | Weight | Evidence of excellence |
| --- | ---: | --- |
| Narrative clarity + factual accuracy | 20 | Valid sources and a clear per-slide claim |
| Subject-specific originality | 15 | Distinct art direction not transferable by title swap |
| Composition, type and visual integration | 15 | Focused eye path, readable layered imagery |
| Deck identity and rhythm | 10 | Cohesive world, changing pace and density |
| Cross-slide narrative/spatial continuity | 15 | Deliberate persistent objects, camera logic or cuts |
| Motion purpose and tested execution | 10 | Motion clarifies and actually works |
| Technical delivery/editability | 10 | Opens correctly; essential objects remain editable |
| Accessibility/presenter fit | 5 | Readable, deliverable, usable without motion |

For a truly static presentation, motion points reward *deliberate effective stillness*. For a single-slide deliverable, redistribute cross-slide points to composition and narrative; don't invent extra slides.

### Non-negotiable failure gates

Any of these means **revise before delivery** regardless of rubric score: fabricated claims or citations; incorrect scientific meaning or numbers; unreadable critical text; corrupt output; wrong number of slides; missing required source data; whole-slide flattening when editability is required; unannounced use of concept art as evidence; labeling unimplemented or untested motion as verified; claiming an uninspected concept or render passed visual proof. Where visual inspection cannot be performed, explicitly state the limitation.

## Forward-test portfolio

When improving this skill, test with independent deck requests, inspecting files and playback rather than judging prompt compliance:

1. **Nile ASV defense, ~10 minutes:** environmentally grounded opening and an accurate progression from scene to technical swarm diagram.
2. **Birds/wildlife, five slides:** monumental image/type intersection, stable subject cutout and ecosystem continuity.
3. **Factory quality control, three to four slides:** measurement precision, authentic inspection, clear defect logic, no generic dashboard cards.
4. **Landscape/travel narrative, six slides:** one master panorama across several crops, camera continuity and editorial typography.
5. **Single research finding:** compelling evidence-first composition without forced continuity or gimmicky animations.

For each test, compare the requested content, storyboard, still images, actual editable file and supported playback. Record specific failures, repair generalizable workflow gaps and rerun the relevant test.
