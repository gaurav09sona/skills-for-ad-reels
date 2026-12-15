---
name: animation-vfx-direction
description: Art-direct and produce stylized 2D anime and Vocaloid MV effects. Use for drawn FX, image-generated alpha assets, sprite sequences, manga marks, impact frames, ribbons, glints, glitter, kawaii accents, emotional light, and shader or procedural effects around drawn performances and music cues.
---

# Animation VFX Direction

Give the effect a dramatic job. It can make weight or direction readable, show the character's feeling, suggest a material, or make a musical event visible. Select the gesture, contact point, or lyric that should remain legible. Match the effect to the visual language of the shot.

## Design the cue

1. Review the cut at its intended speed with the available audio. Mark the action or musical anchor, view size, motion vector, drawing holds, protected landmarks, and next cut. Translate the request into one observable change, such as a hand leaving a bright path or a floor contact releasing a little ink shape.
2. Choose a silhouette, a value hierarchy, and an anchor before adding detail. A clipped manga wedge, held painted ripple, coarse particle silhouette, shaped light band, and expanding mask describe different events. Choose from the shot's emotion, scale, and material. Decide what leads, reads at the peak, and follows.
3. Assign an editable pass to each meaningful responsibility. Record time in the project's clock and the render sample rate. Name the target, coordinate space, matte or depth relationship, blend, cue, envelope, and exposure cadence. Keep character, matte, light, and optical treatment separately accessible when their timing or placement needs revision.
4. Block with the actual cel, environment, and a low-cost proxy. Select a medium for each pass. Draw or generate irregular silhouettes, texture or exposure keys as separate alpha assets. Use procedural controls for repeatable motion and reserve shader work for a specific pixel-level behavior. Inspect asset edges, registration, and transparency on both light and dark plates before animation.
5. Render with the effect muted, blocked, and refined around the same performance. Compare the cue at playback speed and the target display size. Check the face, hands, foot contact or lyrics at the peak, and check how detail survives encoding. Rework the shape, anchor, opacity, or timing of the weakest layer and render again.

## Choose references by the effect

| Use case | Read |
|---|---|
| Impact poses, rushes, manga marks, drawn energy, ghosts, trails, and acting accents | [Drawn and graphic effects](references/drawn-graphic-effects.md) |
| Flat MV art direction, illustration and generated alpha assets, sparkles, ribbons, iridescence, sunlight, and visual critique | [VFX art direction](references/art-direction.md) |
| Particles, masks, light, distortion, rhythm, and shot combinations | [Timing and compositing](references/timing-and-compositing.md) |
| Choosing a stack, integrating JIZURA, reusing primitives, and license checks | [Implementation routes](references/implementation.md) |
| Anime effects, sakuga, manga, and MV craft sources | [Production research](references/research.md) |

The paired scene studies show how a code sketch and an authored raster, sprite, and shader treatment can share one layout and cue plan. [Repository examples](https://github.com/asa9874/limited-animation-mv-skills/blob/main/examples/animation-vfx-direction/studio/README.md)

## Coordinate with the other skills

| Skill | Owns | VFX needs from it |
|---|---|---|
| `limited-animation` | Character and acting drawings, protected registration, alpha, drawing exposure | Cel IDs, source-space landmarks, intended travel, and any approved replacement drawing |
| `pose-transition-direction` | Movement and pose-change cues, contact, recoil, and transition structure | Swap time, contact point, movement direction, duration of any required coverage |
| `camera-direction` | Shot framing and movement, lens and edit continuity | Shared view at each sample, camera motion, crop margin, screen direction and cut boundaries |
| `multiplane-animation` | World depth, coordinate transforms, surfaces, and scene occlusion | World anchors, masked receivers, visibility/depth passes, and light context |
| `typography-direction` | Lyric and subtitle reading, expressive lettering, and clean type or glyph mattes | Reading holds, approved copy, glyph alpha, and projected protection for captions |
| `animation-vfx-direction` | Effect appearance, timing, optical treatment, graphics, and VFX layers | Shape keys, emission and falloff, compositing passes, readable cue and QA |

When a smear replaces the character silhouette, request or direct that drawing with the acting pass. When an effect trails a point in space, attach it to the actor or world and project the shared path. A screen-space transition has its own matte and must cover both sides of the actual pose swap if it is meant to conceal it.

Deliver the requested preview or layered assets, timing decisions, and reproduction instructions for any runnable work. Review thin strokes, edge halos, flash and red-flash cadence, accidental opacity, and loop or cut seams after encoding. Use a larger master or lossless effects pass when the GIF palette drops essential detail.
