# Remotion-first — how to make good videos fast

**Taste over effects.** Not slideshows. Not AI slop.

Load `references/anti-slop.md` with this file.

## The rule

```txt
One beat = one subject (full-bleed video OR typographic moment — not a UI mockup collage)
Background = flat #000 or brand solid
Motion = interpolate() with intention — springs sparingly
Cuts = Series
```

## Do

- **Full bleed video** — edge-to-edge, no browser chrome wrapper
- **Editorial type** — serif display left-aligned, huge negative space
- **Restraint** — <12 words visible per beat
- **2–3 motions per beat** — then hold
- **Real Remotion** — OffthreadVideo, Img, staticFile, Series

## Don't (slop + ship blockers)

- Mesh gradients, glass morphism, glow card grids
- Spring-pop on every element
- Flythrough tall worlds (crop)
- TransitionSeries opacity fades
- Fake "Remotion Studio" chrome for decoration
- 18-step pipelines before first render

## Caliber

Linear · Motion.so · Stripe — not Dribbble AI launch templates.

## Fast workflow

1. One sentence brief
2. 3–4 beats sketched
3. Code Series components
4. Render

```bash
npx remotion render LaunchTrailer out.mp4
```
