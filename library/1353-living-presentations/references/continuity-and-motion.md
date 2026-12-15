# Infinite Canvas, Spatial Continuity and Motion

Read before storyboarding any deck of two or more slides. The slide is a viewport; the scene is a persistent world; objects are actors; transitions move the camera or change object states.

## Five kinds of cross-slide continuity

1. **Spatial:** an oversized illustration, panoramic photograph, map, river, mechanism or word spans successive frame crops.
2. **Camera:** zoom, pullback, pan, pivot, match cut, close-up and reveal maintain location logic.
3. **Object:** one identified person, vessel, icon, diagram or element persists while its size, orientation, crop, position or function changes.
4. **Directional:** curves, gaze, trajectories, graphic lines or a compositional vector guide the eye across a boundary.
5. **Transformational:** an image, word, outline or component becomes the next conceptual state.

Add **semantic continuity**: a colour, object type, motif or visual metaphor consistently represents one concept. Do not force spatial continuity when a hard cut would emphasize a meaningful argument shift.

## Practical world model

Give every related slide a scene ID. Maintain a spatial reference image/coordinate system and persistent object IDs. For each object, track:

`id, semantic meaning, asset reference, scene, slide, x/y or crop, scale, rotation, opacity, depth/z-order, textual labels, enter/exit state`

For a linked image sequence, derive each slide crop from a single high-resolution master asset or consistent layered world. Regenerating each crop independently often yields a different-looking boat, city, mountain or person. For technical diagrams, maintain exact geometry or clearly label schematization.

Design neighboring frames **side by side** before rendering. Inspect seam alignment, directional flow, consistent object identity, relative scale, eye movement and chapter rhythm. A giant title may be revealed over several views, but never at the expense of comprehension.

PowerPoint normally clips elements outside the current slide during presentation. The infinite canvas is a *designed illusion* created through coordinated crops, off-canvas source placement and transitions—not literal simultaneous display of adjacent slides.

## Scene-beat matrix

| Field | Plan |
| --- | --- |
| Scene / slide | Group and temporal position |
| Audience belief | What should be understood now |
| World state | Elements that exist and persist |
| Camera/frame | Viewpoint, angle, crop, scale, focus |
| Foreground / middle / background | Spatial separation |
| Persistent objects | IDs and exact changing states |
| Entry/exit | Intentionally beyond-frame elements |
| Motion | What moves, how, when, under whose control |
| Reason | Explanation, orientation, tension, transformation |
| Speaker cue | Sentence or gesture synchronized to reveal |
| Static fallback | How the frame reads without motion |

## Match a motion technique to a narrative job

| Technique | Use when | Avoid when |
| --- | --- | --- |
| Morph | The same object changes state or camera scale | Asset identity or object matching fails |
| Motion path | Route, flow, assembly, physical action is the claim | Path falsely suggests measured dynamics |
| Progressive reveal | Presenter must teach a sequence step by step | Audience needs simultaneous comparison |
| Pan/zoom across master crop | One world is being inspected or explored | Text becomes too small or jittery |
| Mask/light reveal | Discovery or detection is the narrative beat | A decorative gimmick is all it adds |
| Parallax illusion | Depth communicates spatial layering | Motion distracts from evidence |
| Hard cut/dissolve/stillness | Contrast, punctuation, deliberate breathing room | A logical transformation would be clearer |
| Nonlinear Zoom/navigation | Exploration, appendix, optional deep dive | A linear defense needs deterministic pacing |

Specify entrance order, triggers, duration, speaker timing, and state at slide end. Aim for timing aligned to narration rather than compulsory motion. Keep important facts visible long enough to understand them. Avoid many objects moving at once, visual teleportation, direction changes without cause, and motion that changes quantitative comparisons.

## PowerPoint implementation logic

- Start Morph work by duplicating the prior slide/objects to preserve identities. Change second-state positions, scale, crop and layers; test in the actual version of PowerPoint. Use supported object-name matching only when available.
- Use persistent master images with different crops for camera moves; never randomly stretch or regenerate backgrounds between frames.
- Layer foreground, midground, background, type and overlays separately when technically viable. Do not claim native 3D if only using 2D scaling.
- Off-frame entrances work only if the chosen animation and renderer honor off-slide paths. Test before relying on them.
- If authoring APIs do not support Morph, produce visually coherent sequential states plus an honest manual implementation note or use an approved native GUI path.
- Treat still frames as first-class: accessibility, reduced motion, platform fallbacks and printed/PDF copies must retain the story.

## Illustrative ASV sequence (not actual test evidence)

1. **Establish** — aerial river; its waterline continues beyond the right crop.
2. **Investigate** — zoom to plastic and current; same recognizable river texture persists.
3. **Respond** — one vessel enters; if speculative, label the rendering as a concept.
4. **Coordinate** — pull back to a multi-vessel view; persistent boat models and geometry.
5. **Explain** — transition toward a valid coordination schematic, preserving vessel positions and introducing only documented communication or allocation links.

The story is connected across all five frames, yet every frame must communicate on its own if displayed without animation. Do not add unproven swarm functions, performance claims or physical behaviors for spectacle.

## Review the sequence

Watch the deck in order. Verify no unexpected pop-ins, inconsistent camera movement, missed crops, object identity changes, misaligned masks, scientifically misleading tweening or transitions that are longer than the argument. Also inspect a contact sheet with all animations removed. **No access to a slideshow runtime means motion is unverified.**
