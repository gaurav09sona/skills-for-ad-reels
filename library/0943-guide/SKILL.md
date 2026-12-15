---
name: capcut-pro-text-and-mask-tricks
description: Pro CapCut compositing and motion recipes: Key Subject Flash Cutout, 4-Panel Filmstrip Location Stack, Dotted Route Sequence, Fly-Through Text, Reflective Water Text, and Underwater Music Filtering.
---

# CapCut Pro Text, Mask & Audio Tricks

## When to Use Each Trick
- **Key Subject Flash Cutout**: Use on beat drops or intro reveals when a person/player/subject should pop onto screen 3–5 frames BEFORE their background kicks in.
- **4-Panel Filmstrip Location Stack**: Use in travel intros, multi-scene recaps, or "here's what's coming up" hooks showing 3–4 clips stacked horizontally on beats.
- **Dotted Route Path**: Use right after a multi-location reveal or map/timeline graphic to visually connect points in sequence.
- **Fly-Through Text**: Use on forward-moving drone, car, or stadium walk-in shots to fly the camera through a wide letter (like `O`, `D`, `A`) into the next scene.
- **Reflective Water Text**: Use on titles sitting above water, glossy floors, or dark horizon lines for a rendered mirror look.
- **Underwater / Muffled Music Filter**: Use whenever a scene dives underwater, cuts to a flashback/memory, or enters an indoor/outside transition.

## Exact Tool Recipes
1. **Key Subject Flash Cutout**:
   - Place the incoming clip at the beat drop (`t`).
   - Call `capcut_duplicate_segment(segmentId, newTrack: true)` to put a copy directly above it.
   - Trim the TOP copy's start forward by `0.15s–0.20s` (`capcut_trim_segment`), and apply `capcut_set_matting(bottomSegmentId, enabled: true)` on the early cutout slice so the isolated subject appears first, then the full background slams in.
2. **4-Panel Filmstrip Stack + Dotted Route**:
   - Place 4 clips on Tracks `0..3` staggered on beats (`0s, 0.5s, 1.0s, 1.5s`).
   - Apply `capcut_add_mask(slug: "filmstrip", size: 0.26)` to each clip and position them vertically (`posY: 0.72, 0.24, -0.24, -0.72`).
   - Connect them with `capcut_add_shape(shape: "curved_line", dotted: true, color: "#FFFFFF", strokeWidth: 8, points: [[0.5,0.85],[0.45,0.6],[0.55,0.35],[0.5,0.15]])` + intro reveal animation.
3. **Fly-Through Text**:
   - Add bold title (`capcut_add_text`) aligned so a wide letter (`D`/`O`) sits near center.
   - Call `capcut_add_keyframes` with `easing: "cubic-in"` scaling from `1.0` at `0s` to `60.0` at `2.5s` while shifting `position_x`/`position_y` into the letter's hollow center so white text clears the frame cleanly.
4. **Reflective Water Text**:
   - Add title (`capcut_add_text`), duplicate it (`capcut_duplicate_segment`), call `capcut_set_props(copyId, flipV: true, posY: originalPosY - 0.14, blendMode: "overlay", opacity: 0.55)`, and soften its bottom with `capcut_add_mask(copyId, slug: "split", feather: 65)`.
5. **Underwater / Muffled Music**:
   - Call `capcut_audio_filter(draft, musicSegmentId, preset: "underwater", startSec: 12.0, endSec: 18.0)` (or `"radio"` / `"muffled"` / `"bass_boost"`).
