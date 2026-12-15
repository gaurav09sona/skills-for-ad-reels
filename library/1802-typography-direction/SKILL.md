---
name: typography-direction
description: Direct typography, lyric animation, karaoke, subtitles, and animated lettering for Japanese animation and Vocaloid or cover-song MVs. Use when type must carry a phrase, interact with illustrated character and camera motion, or be delivered as a readable timed track. Use JIZURA for text motion and compositable type passes when available.
---

# Typography Direction

Decide what the audience should read, at which moment, and how the letters participate in the cut. Set a hierarchy among the performance, the active word, supporting graphics, and any translation or dialogue track. Carry the language, rhythm, and visual character of the shot into the letterforms.

## Design the passage

1. Read the approved lyric, translation, or transcript with the recording and cut. Separate required reading from expressive lettering. Mark vocal onsets and endings, phrase stress, musical beats, action contacts, and cuts. Use an authored cue grid for a silent prototype. For sung words, a beat is only a candidate alignment.
2. Block the whole composition at the intended aspect ratio. Decide reading direction, font families, weight, size, line length, tracking and leading. Reserve safe reading and facial areas through the actual camera and pose changes. Set Japanese lines and columns with the proper punctuation and verify the approved Korean or English content in its own reading order.
3. Decide where type lives. Keep a dialogue or translation track stable in screen space. Attach a sign, poster, or orbiting word to the world when its depth or visibility matters. Determine whether lettering passes behind the character, becomes a mask itself, or shares an effect with the action.
4. Use JIZURA's named layouts, movements, holds, exits, treatments, and split PNG passes where they fit. Fix the seed, pin the revision, and lock the approved cues. Author or extend a shot when it needs measured text timing, a scene-space transform, a custom aperture, or separate caption delivery. Use fewer moving channels during the time a word needs to read.
5. Review the plain text and the composed cut at speed with audio, then inspect the encoded preview at its actual display size. Check glyphs, breaks, timing, contrast, clipping and edge alpha. Preserve source text, timed cues, and independently adjustable art or FX passes when requested.

## Select guidance

| Decision | Reference |
|---|---|
| Font selection, Japanese vertical setting, Hangul, Latin, hierarchy and caption timing | [Type design and readability](references/design.md) |
| Motion, karaoke, masks, morphs, typography VFX, and combinations | [Technique playbook](references/techniques.md) |
| Verified JIZURA features, extension points, compositing, and licenses | [JIZURA implementation](references/jizura.md) |
| Anime, Vocaloid, cover MVs, typography and timed-text sources | [Production research](references/research.md) |

## Share the cut with other skills

| Skill | Owns | Share with typography |
|---|---|---|
| `limited-animation` | Pose drawings, exposure, character alpha and expressive landmarks | Held-cel IDs, face and gesture regions, registered cels |
| `pose-transition-direction` | Pose swaps, contacts, anticipation and recoil, transition timing | Cue frames, timing authority, position or wipe coverage |
| `camera-direction` | View, lens, framing and continuity | Per-frame projection, screen direction and safe crop |
| `multiplane-animation` | World cards, depth, surfaces and inter-layer visibility | Plane pose, shared camera, depth order and occlusion mattes |
| `animation-vfx-direction` | Effect look, masked light, trajectories and post passes | Blend/matte order, blur spread, effect envelope and readable areas |
| `typography-direction` | Text accuracy, shape, layout, lyric and reading cues, type-related motion, clean type and caption tracks | Verified copy, bounds, anchor, dwell and alpha outputs |

When an effect wraps type, share its matte and preserve a clean reading pass. When a transition uses a word as a wipe, confirm the cover window on both pose extremes. When an in-world word is intentionally hidden, preserve a separate reading path if the words carry required information.
