# Animation & Timing — the reasoning

This file explains *why* the template moves and paces the way it does, so you
can deviate deliberately instead of guessing. The guiding tension is unique to
ad videos: unlike an app UI (where motion should be fast and get out of the
way), here the viewer must **read** the screen, muted, on a phone, while
scrolling. Pace for comprehension first, polish second.

## Timing for readability

- **Reading budget: ~2.5–3 words/second** of hold time, plus ~0.3–0.5 s to enter
  and exit. Count the words in each block and size the scene to it.
  - Short hook (4–6 words) → ~3 s.
  - Product line (~9 words) → ~4–5 s.
  - Long benefit sentence (20–25 words) → ~8–10 s.
  - Price + disclaimer → ~4–4.5 s (the disclaimer is small; give it time).
- When a block genuinely doesn't fit, **lengthen the scene or enlarge the text** —
  never quietly cut the user's words.
- Bigger is safer than smaller on a phone. If unsure between two sizes, pick the
  larger one.

## Motion principles (distilled from Emil Kowalski's craft)

These make motion feel intentional rather than decorative:

- **Only animate `transform` and `opacity`.** They run on the GPU and skip
  layout/paint. Animating width/height/top/left causes jank and reflow.
- **Entrances = strong ease-out.** A critically-damped spring
  (`spring({ fps, frame, config: { damping: 200 } })`) starts fast and settles
  softly — it feels responsive. Avoid `ease-in` for entrances; it feels
  sluggish because it delays the first motion, the exact moment the eye is on it.
- **Never start from `scale(0)`.** Things don't materialize from a point. Begin
  at `scale(0.95)` + `opacity: 0`; even a barely-smaller start reads as natural.
- **Stagger reveals.** Offset sibling elements by a few frames (hook words by
  ~5, benefit chips by ~15) so they cascade. Keep the offsets small — long
  staggers make the ad feel slow.
- **Keep static shots alive.** A slow product zoom (scale 1.0 → ~1.06 across the
  scene, linear) prevents a still photo from feeling frozen.
- **Match motion to mood.** A calm wellness product wants gentle, slightly
  slower motion; an "energy" product can be a touch crisper. Consistency across
  scenes matters more than any single flourish.

## Why not reuse "UI animation" rules

Generic UI guidance (e.g. "all animations 150–300 ms") optimizes for actions the
user *performs hundreds of times* — there, speed is everything and text is
already known. An ad is the opposite: the viewer sees it once and must absorb
new words. So durations are longer and paced to reading, even though the
*easing and physics* of individual element entrances still follow good UI craft.
